#!/usr/bin/env python3
"""Economic pace: gems submitted + gems carried by round 100/200/300 for the
specialist of each map (top replays) — the benchmark our bot must match vs idle.

Usage: python3 scripts/topdb_pace.py [--local FILE --side 0 --map rows]
"""
import argparse, json, statistics, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from topdb_plans import SPECIALISTS

MARKS = (100, 200, 300)


def pace(d, side):
    out = []
    for m in MARKS:
        sub = sum(a for rnd, t, actor, a in d['deps'] if t == side and rnd <= m)
        out.append(sub)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--local', nargs='*')
    ap.add_argument('--side', type=int, default=0)
    ap.add_argument('--map')
    a = ap.parse_args()
    if a.local:
        rows = [pace(json.load(open(f)), a.side) for f in a.local]
        print(f"local {a.map}: " + ' '.join(f"r{m} {statistics.median(c):.0f}" for m, c in zip(MARKS, zip(*rows))) + f"  n={len(rows)}")
        return
    cat = {}
    for line in (ROOT / 'work/topdb/catalog.jsonl').read_text().splitlines():
        r = json.loads(line)
        cat[r['match']] = r
    per = {}
    for f in (ROOT / 'work/topdb/decoded').glob('*.json'):
        r = cat.get(f.stem)
        if not r or SPECIALISTS.get(r['map']) not in (r['teamA'], r['teamB']):
            continue
        side = 0 if r['teamA'] == SPECIALISTS[r['map']] else 1
        d = json.loads(f.read_text())
        per.setdefault(r['map'], []).append((pace(d, side), pace(d, 1 - side), d['final_round']))
    for mp, v in sorted(per.items()):
        me = list(zip(*[x[0] for x in v]))
        op = list(zip(*[x[1] for x in v]))
        print(f"{mp:10s} {SPECIALISTS[mp][:12]:12s} n={len(v):3d} spec " + ' '.join(f"r{m} {statistics.median(c):4.0f}" for m, c in zip(MARKS, me))
              + "  | opp " + ' '.join(f"r{m} {statistics.median(c):4.0f}" for m, c in zip(MARKS, op)) + f"  | end {statistics.median(x[2] for x in v)}")


if __name__ == '__main__':
    main()
