# -*- coding: utf-8 -*-
"""بطولات ممنوع إعلان بطلها لحد قرار المالك.

الملف: data/no-champion-tournaments.txt (سطر لكل tournament_id؛ # للتعليق).
الحسين (١ يناير ٢٠٢٧، عبر Main): ممنوع إعلان بطل/ترتيب نهائي لبطولة إسكندرية ١٦ سنة ناشئات (8)
لحد ما يراجع درايف إسكندرية بنفسه.
"""
import os


def _repo_root():
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load(path=None):
    cands = []
    if path:
        cands.append(path)
    cands.append(os.path.join(_repo_root(), 'data', 'no-champion-tournaments.txt'))
    cands.append('/tmp/central/no-champion-tournaments.txt')
    for p in cands:
        try:
            ids = set()
            with open(p, encoding='utf-8') as f:
                for line in f:
                    line = line.split('#')[0].strip()
                    if line.isdigit():
                        ids.add(int(line))
            return ids
        except OSError:
            continue
    return set()


def blocked(tid, path=None):
    try:
        return int(tid) in load(path)
    except (TypeError, ValueError):
        return False
