#!/usr/bin/env python3
"""Server ground truth of the calibration: our unranked games against the 8 teams of the plan, per version.

  python3 scripts/sprint2/server_pairs.py docs/sprint2/data/server/unranked-v60.txt docs/sprint2/data/server/unranked-v62.txt

Each file is '|'-separated with a header line (column names: opponent, map, our_side, result, our_gems, their_gems...).
Games are paired on (opponent, map, our side). Prints per map: pairs, wins of each version, mean gem gap of each version,
and the per-map score difference used by the calibration (win + 0.5 x gem gap / 1000, gap capped at +-1000).
"""
import sys
from collections import defaultdict


def load(path):
    out, cols = {}, None
    for line in open(path, encoding='utf-8'):
        if line.startswith('#') or not line.strip():
            continue
        f = line.rstrip('\n').split('|')
        if cols is None:
            cols = f
            continue
        r = dict(zip(cols, f))
        out[(r['opponent'], r['map'], r['our_side'])] = (r['result'] == 'win', int(r['our_gems']) - int(r['their_gems']))
    return out


def score(win, gap):
    return (1.0 if win else 0.0) + 0.5 * max(-1000, min(1000, gap)) / 1000


def per_map(a, b):
    """map -> list of ((win, gap) of a, (win, gap) of b) over the paired games."""
    by = defaultdict(list)
    for k in sorted(set(a) & set(b)):
        by[k[1]].append((a[k], b[k]))
    return by


def main():
    a, b = load(sys.argv[1]), load(sys.argv[2])
    print(f'{len(a)} and {len(b)} games, {len(set(a) & set(b))} paired')
    print(f"{'map':16} {'n':>2} {'wins':>8} {'mean gap':>16} {'score diff':>10}")
    for m, L in sorted(per_map(a, b).items()):
        d = sum(score(*y) - score(*x) for x, y in L) / len(L)
        print(f"{m:16} {len(L):2} {sum(x[0] for x, _ in L):3} -> {sum(y[0] for _, y in L):<2} "
              f"{sum(x[1] for x, _ in L) / len(L):+7.0f} -> {sum(y[1] for _, y in L) / len(L):+6.0f} {d:+10.3f}")


if __name__ == '__main__':
    main()
