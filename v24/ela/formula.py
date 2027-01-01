"""Safe formula parser for v24 Step 5A (STEP5_CRITERIA.md section 3). Default OFF; app.py does not import it.

The text is parsed with the standard library's AST parser in expression mode, every node is checked against a
whitelist, and the tree is turned into nested closures over Python floats. Nothing is ever executed as code: there is
no eval, no exec, no compile of code objects and no dynamic import. Standard library only.
"""
import ast
import math
import re

MAX_CHARS = 10_000
MAX_NODES = 4_000
MAX_DEPTH = 200
MIN_DIM, MAX_DIM = 2, 50
MAX_LITERAL = 1e12

FUNCS = {'abs': abs, 'sqrt': math.sqrt, 'exp': math.exp, 'log': math.log,
         'sin': math.sin, 'cos': math.cos, 'tan': math.tan}
CONSTS = {'pi': math.pi, 'e': math.e}
_VAR = r'x([1-9][0-9]{0,2})'
_ALLOWED = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Call, ast.Name, ast.Constant, ast.Subscript, ast.Load,
            ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.UAdd, ast.USub)

UNSUPPORTED = ('Formula input supports one continuous, single-objective, unconstrained, noise-free formula in variables '
               'x1..xd (or x[1]..x[d]), with d from 2 to 50, using numbers, + - * / **, parentheses, abs, sqrt, exp, '
               'log, sin, cos, tan, pi and e. Combinatorial problems, constraints, noise, several objectives and text '
               'descriptions are not supported here; use the text search instead.')


class FormulaError(ValueError):
    """A rejected input: `code` is a short reason, `detail` says what was found."""

    def __init__(self, code, detail):
        super().__init__(f'{code}: {detail}')
        self.code, self.detail = code, detail


def _tree(text):
    if not isinstance(text, str):
        raise FormulaError('not_text', 'the formula must be a string')
    if any(not (32 <= ord(c) <= 126) for c in text):
        raise FormulaError('not_ascii', 'only printable ASCII characters are accepted')
    if len(text) > MAX_CHARS:
        raise FormulaError('too_long', f'more than {MAX_CHARS} characters')
    if not text.strip():
        raise FormulaError('empty', 'no formula given')
    try:
        tree = ast.parse(text.strip(), mode='eval')
    except (SyntaxError, ValueError, RecursionError, MemoryError, OverflowError) as ex:
        raise FormulaError('syntax', 'not a formula (text descriptions are not supported)') from ex
    nodes, depth, stack = 0, 0, [(tree, 1)]
    while stack:
        node, dd = stack.pop()
        nodes += 1
        depth = max(depth, dd)
        if nodes > MAX_NODES:
            raise FormulaError('too_many_nodes', f'more than {MAX_NODES} syntax nodes')
        if depth > MAX_DEPTH:
            raise FormulaError('too_deep', f'nested more than {MAX_DEPTH} levels')
        if isinstance(node, ast.Compare):
            raise FormulaError('constraint', 'a comparison is a constraint; constraints are not supported')
        if isinstance(node, ast.Tuple):
            raise FormulaError('several_objectives', 'several comma-separated expressions; one objective only')
        if isinstance(node, ast.BitXor):
            raise FormulaError('caret', '"^" is not a power here; use ** for powers')
        if not isinstance(node, _ALLOWED):
            raise FormulaError('disallowed_syntax', f'{type(node).__name__} is not allowed')
        stack.extend((c, dd + 1) for c in ast.iter_child_nodes(node))
    return tree


def _number(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise FormulaError('bad_number', 'only real number literals are allowed')
    if isinstance(v, float) and not math.isfinite(v):
        raise FormulaError('bad_number', 'a number literal is not finite')
    if abs(v) > MAX_LITERAL:
        raise FormulaError('bad_number', f'a number literal exceeds {MAX_LITERAL:g} in size')
    return float(v)


def _pow(a, b):
    return math.pow(a, b)


_BIN = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b,
        ast.Div: lambda a, b: a / b, ast.Pow: _pow}


def _build(node, used):
    if isinstance(node, ast.Expression):
        return _build(node.body, used)
    if isinstance(node, ast.Constant):
        c = _number(node.value)
        return lambda xs: c
    if isinstance(node, ast.Name):
        if node.id in CONSTS:
            c = CONSTS[node.id]
            return lambda xs: c
        m = re.fullmatch(_VAR, node.id)
        if m:
            k = int(m.group(1))
            used.add(k)
            return lambda xs: xs[k - 1]
        if node.id in FUNCS:
            raise FormulaError('bad_call', f'{node.id} must be called with one argument')
        raise FormulaError('unknown_name', f'unknown name "{node.id[:40]}" (noise and random terms are not supported)')
    if isinstance(node, ast.Subscript):
        sl = node.slice
        if not (isinstance(node.value, ast.Name) and node.value.id == 'x' and isinstance(sl, ast.Constant)
                and type(sl.value) is int and 1 <= sl.value <= 999):
            raise FormulaError('bad_variable', 'variables are x[1]..x[d] with a positive whole-number index')
        k = sl.value
        used.add(k)
        return lambda xs: xs[k - 1]
    if isinstance(node, ast.Call):
        if not (isinstance(node.func, ast.Name) and node.func.id in FUNCS):
            raise FormulaError('bad_call', 'only abs, sqrt, exp, log, sin, cos and tan can be called')
        if len(node.args) != 1 or node.keywords:
            raise FormulaError('bad_call', f'{node.func.id} takes exactly one argument')
        f, a = FUNCS[node.func.id], _build(node.args[0], used)
        return lambda xs: f(a(xs))
    if isinstance(node, ast.UnaryOp):
        a = _build(node.operand, used)
        return (lambda xs: -a(xs)) if isinstance(node.op, ast.USub) else a
    if isinstance(node, ast.BinOp):
        op, a, b = _BIN[type(node.op)], _build(node.left, used), _build(node.right, used)
        return lambda xs: op(a(xs), b(xs))
    raise FormulaError('disallowed_syntax', f'{type(node).__name__} is not allowed')


class Formula:
    """A parsed formula of dimension `dim`. value(xs) returns a finite float or None (undefined or overflowing)."""

    def __init__(self, text):
        used = set()
        self._fn = _build(_tree(text), used)
        d = max(used) if used else 0
        if not MIN_DIM <= d <= MAX_DIM:
            raise FormulaError('dimension', f'dimension {d}; it must be from {MIN_DIM} to {MAX_DIM}')
        missing = sorted(set(range(1, d + 1)) - used)
        if missing:
            raise FormulaError('dimension', f'variables x1..x{d} must all appear; missing x{missing[0]}')
        self.dim = d

    def value(self, xs):
        try:
            y = self._fn(xs)
        except (ArithmeticError, ValueError):
            return None
        return y if isinstance(y, float) and math.isfinite(y) else None
