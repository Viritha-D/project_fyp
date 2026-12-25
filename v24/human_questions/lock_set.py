"""
Lock a file: compute its SHA-256 and write a dated note. Refuses to overwrite an existing note, so a lock cannot be
silently replaced. Standard library only.

Usage: python v24/human_questions/lock_set.py labelled_set.json [--note labelled_set.json.lock.json]
"""

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def default_note(path):
    return Path(f'{path}.lock.json')


def lock(path, note=None):
    path = Path(path)
    note = Path(note) if note else default_note(path)
    if note.exists():
        raise FileExistsError(f'lock note already exists, refusing to overwrite: {note}')
    data = path.read_bytes()
    n_items = None
    try:
        obj = json.loads(data)
        n_items = len(obj) if isinstance(obj, list) else None
    except (json.JSONDecodeError, UnicodeDecodeError):
        pass
    rec = {'file': path.name, 'sha256': sha256_file(path), 'bytes': len(data), 'items': n_items,
           'locked_utc': datetime.now(timezone.utc).isoformat(timespec='seconds')}
    with open(note, 'x', encoding='utf-8') as fh:                  # 'x': fails if the note appeared meanwhile
        fh.write(json.dumps(rec, indent=1) + '\n')
    return note, rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('file')
    ap.add_argument('--note')
    a = ap.parse_args()
    try:
        note, rec = lock(a.file, a.note)
    except FileExistsError as e:
        print(f'REFUSED: {e}')
        return 2
    print(f'locked {rec["file"]}: sha256 {rec["sha256"]} -> {note}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
