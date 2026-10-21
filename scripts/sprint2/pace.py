#!/usr/bin/env python3
"""Pace of a bot in local games, with the definitions of experts.py (docs/sprint2/data/experts/OVERVIEW.txt).

  python3 scripts/sprint2/pace.py work/gauntlet/TAG [work/gauntlet/TAG2 ...] [--maps 00corners ...] [--by-opp]

Reads the --statistics JSON of every game of the gauntlet directories (stats/<opp>__<map>__<pair>__<side>.json) and
prints, per map (and per opponent with --by-opp), the medians for the gauntlet's bot and for its opponents:
first gem capture round, gem captures before 300 and 600, gems captured before 600, gem captures, deaths, deposits,
median deposit size, gems tributed. A gem capture = one (round, camp group) where the team collects gems.
"""
import argparse
import json
import statistics as st
from collections import defaultdict
from pathlib import Path

KEYS = ['first_cap', 'caps300', 'caps600', 'gems600', 'caps', 'deaths', 'deposits', 'dep_median', 'gems']


def side_pace(s, team):
    caps = defaultdict(int)  # (round, group) -> gems
    deaths, deps = 0, []
    for e in s['events']:
        if e['owner'].get('team') != team:
            continue
        if e['kind'] == 'gemCollection':
            for x in e['entries']:
                caps[(x['timestamp']['round'], x['target'].get('id') if isinstance(x['target'], dict) else None)] += int(x['value'])
        elif e['kind'] == 'death':
            deaths += len(e['entries'])
        elif e['kind'] == 'gemSubmission':
            deps += [int(x['value']) for x in e['entries']]
    gem = sorted((r, g) for (r, g), v in caps.items() if v > 0)
    return dict(first_cap=gem[0][0] if gem else 2000, caps300=sum(1 for r, _ in gem if r < 300),
                caps600=sum(1 for r, _ in gem if r < 600), gems600=sum(v for (r, _), v in caps.items() if r < 600),
                caps=len(gem), deaths=deaths, deposits=len(deps), dep_median=int(st.median(deps)) if deps else 0,
                gems=next((int(t['submittedGems']) for t in s['teams'] if t['team'] == team), 0))


def games(d):
    """Yield (map, opp, side, our pace, their pace, result) for every game of a gauntlet directory."""
    d = Path(d)
    res = {}
    if (d / 'results.jsonl').exists():
        for line in open(d / 'results.jsonl', encoding='utf-8'):
            r = json.loads(line)
            res[(r['map'], r['opp'], r['side'])] = r.get('result')
    for f in sorted((d / 'stats').glob('*.json')):
        opp, mp, _, side = f.stem.split('__')
        try:
            s = json.load(open(f, encoding='utf-8'))
        except ValueError:
            continue
        me, them = ('teamA', 'teamB') if side == 'A' else ('teamB', 'teamA')
        yield mp, opp, side, side_pace(s, me), side_pace(s, them), res.get((mp, opp, side))


def med(rows, k):
    return int(st.median(r[k] for r in rows)) if rows else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('dirs', nargs='+')
    ap.add_argument('--maps', nargs='+')
    ap.add_argument('--by-opp', action='store_true')
    a = ap.parse_args()
    for d in a.dirs:
        by = defaultdict(lambda: ([], [], []))
        for mp, opp, side, us, them, result in games(d):
            if a.maps and mp not in a.maps:
                continue
            for key in [(mp, '')] + ([(mp, opp)] if a.by_opp else []):
                by[key][0].append(us)
                by[key][1].append(them)
                by[key][2].append(result)
        print(f"\n{d}")
        print(f"  {'map':22} {'opponent':26} {'who':5} {'n':>3} " + ' '.join(f'{k:>10}' for k in KEYS))
        for (mp, opp), (us, them, results) in sorted(by.items()):
            w = sum(r == 'win' for r in results)
            for who, rows in (('bot', us), ('opp', them)):
                print(f"  {mp:22} {(opp or f'all ({w}/{len(results)} won)'):26} {who:5} {len(rows):3} " +
                      ' '.join(f'{med(rows, k):>10}' for k in KEYS))


if __name__ == '__main__':
    main()
