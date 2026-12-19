# -*- coding: utf-8 -*-
"""Fail the build loudly when a helper module a generator needs is not in the repo.

Helpers used to live in /tmp, so a sandbox restart silently removed them and the nightly build
crashed generator by generator, half way through. This runs first in scripts/daily.sh: it imports
each helper from scripts/ and stops the build with one clear message naming what is missing.

Usage: check_helpers.py [--allow-empty]
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

REQUIRED = ['zdata', 'stages']


def main():
    missing = []
    for name in REQUIRED:
        if not os.path.exists(os.path.join(HERE, name + '.py')):
            missing.append('%s.py (file not in scripts/)' % name)
            continue
        try:
            importlib.import_module(name)
        except Exception as exc:                      # import-time failure counts as missing
            missing.append('%s.py (%s: %s)' % (name, type(exc).__name__, exc))
    if missing:
        print('BUILD STOPPED - helper modules missing from the repo:', file=sys.stderr)
        for m in missing:
            print('  - ' + m, file=sys.stderr)
        print('Restore them in scripts/ (see gen_zhelpers.py) and rerun the build.', file=sys.stderr)
        return 2
    print('helpers ok: ' + ', '.join(REQUIRED))
    return 0


if __name__ == '__main__':
    sys.exit(main())
