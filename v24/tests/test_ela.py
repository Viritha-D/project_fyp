"""Tests for v24/ela (Step 5A): safety on the fixed adversarial list, parser rules, determinism, reference set."""
import builtins
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

ELA_DIR = Path(__file__).resolve().parents[1] / 'ela'
ROOT = ELA_DIR.parents[1]
sys.path.insert(0, str(ELA_DIR))
import ela  # noqa: E402
from formula import Formula, FormulaError  # noqa: E402
from functions import FAMILIES, plain  # noqa: E402

ADV = json.loads((ELA_DIR / 'adversarial_inputs.json').read_text(encoding='utf-8'))


def materialise(it):
    if 'input' in it:
        return it['input']
    g = it['generated']
    if 'join_variables' in g:
        return ' + '.join(f'x{i}' for i in range(1, g['join_variables'] + 1))
    if 'prefix_repeat' in g:
        return g['prefix_repeat'] * g['times'] + g['middle'] + g['suffix_repeat'] * g['times']
    return g['repeat'] * g['times'] + g['suffix']


def test_adversarial_list_is_the_committed_one():
    assert ADV['n_items'] == len(ADV['items']) == 64
    assert len({it['id'] for it in ADV['items']}) == 64


@pytest.mark.parametrize('item', ADV['items'], ids=[it['id'] for it in ADV['items']])
def test_adversarial_item_rejected_without_execution(item, monkeypatch):
    marker = Path(ADV['marker_file'])
    if marker.exists():
        marker.unlink()

    def forbidden(*a, **k):
        raise AssertionError('eval/exec must never be called')
    monkeypatch.setattr(builtins, 'eval', forbidden)
    monkeypatch.setattr(builtins, 'exec', forbidden)
    t = time.monotonic()
    out = ela.analyse(materialise(item))
    assert time.monotonic() - t < 5.0
    assert out['ok'] is False and out['reason'] and out['message'].startswith('Formula input supports')
    assert not marker.exists()


def test_module_source_has_no_dynamic_execution():
    for name in ('formula.py', 'ela.py', 'functions.py', 'build_reference.py', 'make_heldout.py', 'run_heldout.py'):
        src = (ELA_DIR / name).read_text(encoding='utf-8')
        for tok in ('eval(', 'exec(', '__import__', 'importlib', 'compile('):
            assert tok not in src, (name, tok)


@pytest.mark.parametrize('text,code', [
    ('x1 ^ x2', 'caret'), ('x1 + x2 <= 1', 'constraint'), ('x1 + x2, x1', 'several_objectives'),
    ('rand() + x1 + x2', 'bad_call'), ('noise + x1 + x2', 'unknown_name'), ('x1', 'dimension'),
    ('x1 + x3', 'dimension'), ('minimise tour length', 'syntax'), ('log(x1) + x2', 'non_finite'),
    ('0*x1 + 0*x2 + 1', 'constant'), ('x1 + x\u00e92', 'not_ascii'), ('', 'empty'),
])
def test_specific_reasons(text, code):
    out = ela.analyse(text)
    assert out['ok'] is False and out['reason'] == code


@pytest.mark.parametrize('lo,hi', [(1, 1), (2, 1), (float('inf'), 1), (-1e7, 0), (True, 2), ('a', 1)])
def test_bad_box_rejected(lo, hi):
    out = ela.analyse('x1**2 + x2**2', lo, hi)
    assert out['ok'] is False and out['reason'] == 'bad_bounds'


def test_whitelist_functions_and_constants_parse():
    f = Formula('abs(x1) + sqrt(x2**2 + 1) + exp(-x1**2) + log(1 + x2**2) + sin(x1) + cos(x2) + tan(x1/10) + pi*e')
    assert f.dim == 2 and f.value([0.0, 0.0]) is not None


def test_bracket_and_plain_variables_are_the_same():
    a, b = ela.analyse('x1**2 + 3*x2**2 + x3'), ela.analyse('x[1]**2 + 3*x[2]**2 + x[3]')
    assert a['ok'] and a == b


def test_point_values():
    f = Formula('x1**2 - 2*x2 + x3/4')
    assert f.value([3.0, 1.0, 2.0]) == 7.5
    assert Formula('1/x1 + x2').value([0.0, 1.0]) is None
    assert Formula('x1**x2').value([-8.0, 1 / 3]) is None


def test_determinism_same_process_and_fresh_processes():
    text = FAMILIES[2][2](5, plain)
    a = json.dumps(ela.analyse(text, -5.12, 5.12), sort_keys=True)
    assert a == json.dumps(ela.analyse(text, -5.12, 5.12), sort_keys=True)
    code = ('import sys, json; sys.path.insert(0, %r); import ela; '
            'print(json.dumps(ela.analyse(%r, -5.12, 5.12), sort_keys=True))') % (str(ELA_DIR), text)
    outs = set()
    for seed in ('0', '1'):
        env = dict(os.environ, PYTHONHASHSEED=seed)
        outs.add(subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, env=env,
                                check=True).stdout.strip())
    assert outs == {a}


def test_output_affine_transform_leaves_features_unchanged():
    base = ela.analyse('x1**2 + 10*x2**2 + sin(3*x3)')
    moved = ela.analyse('3*(x1**2 + 10*x2**2 + sin(3*x3)) + 100')
    for k in ela.FEATURES:
        assert math.isclose(base['features'][k], moved['features'][k], abs_tol=2e-6), k


def test_output_shape_and_wording():
    out = ela.analyse('x1**2 + x2**2')
    assert out['ok'] and len(out['closest']) == 3 and set(out['features']) == set(ela.FEATURES)
    assert out['evaluations'] == ela.max_evaluations(2) <= 1201
    assert 'not a recommendation' in out['text'] and 'recommended' not in out['text'].lower()


def test_evaluation_budget():
    assert ela.max_evaluations(50) == 1201 and ela.design_size(2) == 100


def test_reference_set():
    ref = ela.load_reference()
    assert len(ref['families']) == 17 and len(ref['entries']) == 68
    known = {f['family_id'] for f in json.loads((ROOT / 'families_v5.json').read_text(encoding='utf-8'))}
    assert {fid for fid, _ in ref['families']} <= known
    assert ref['seed'] == ela.SEED and ref['features'] == list(ela.FEATURES)


def test_reference_rebuild_is_identical():
    r = subprocess.run([sys.executable, str(ELA_DIR / 'build_reference.py'), '--check'], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_app_does_not_import_ela():
    src = (ROOT / 'app.py').read_text(encoding='utf-8')
    assert 'ela' not in {w.strip('.,()') for w in src.replace('import', ' ').split()}
    assert 'v24.ela' not in src and 'from ela' not in src
