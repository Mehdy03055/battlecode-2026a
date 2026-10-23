#!/usr/bin/env python3
"""Pace of our bot on local games (E38): the numbers of the experts' pace tables, from scripts/gauntlet.py statistics.

  python3 scripts/sprint2/wolf_pace.py work/gauntlet/TAG [work/gauntlet/TAG2 ...] [--maps 00rows 00collision ...]

Per run and map (our bot = the side in the file name, all opponents pooled), medians over games:
first capture round, captures before 300 / 600, gems collected before 600, captures, deaths (camp / champions),
deposits (count, median size), gems collected; then: champions sharing a capture (mean), captures of another group
within 3 rounds of the previous one (split parties), interval between two captures of the same group, and the gems
collected per group type (W = wolves alone, W+G = wolves with gem clusters, K = elk groups, C = clusters alone,
M = monolith or golem). Compare with docs/sprint2/data/experts/<map>.txt (pace table).
"""
import argparse
import collections
import glob
import json
import os
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts' / 'sprint2'))
from experts import load_dump  # noqa: E402

KIND = {'wolf': 'W', 'wolf_gems': 'W+G', 'elk': 'K', 'clusters': 'C', 'golem': 'M', 'monolith': 'M'}


def gtype(kinds):
    if 'M' in kinds or 'L' in kinds:
        return 'M'
    if 'K' in kinds:
        return 'K'
    if 'W' in kinds:
        return 'W+G' if 'G' in kinds else 'W'
    return 'C'


def game(path, dumps):
    opp, mp, _, side = os.path.basename(path)[:-5].split('__')
    me = 'team' + side
    s = json.load(open(path))
    if mp not in dumps:
        dumps[mp] = load_dump(ROOT / 'docs' / 'maps' / 'v100' / f'{mp}.txt')
    d = dumps[mp]
    caps = collections.defaultdict(lambda: [0, 0])  # (round, group) -> champions, gems
    deps, deaths, cdeaths = [], 0, 0
    for e in s['events']:
        if e['owner'].get('team') != me:
            continue
        for x in e['entries']:
            rnd = x['timestamp']['round']
            if e['kind'] == 'gemCollection' and x['target'].get('kind') == 'campGroup':
                c = caps[(rnd, x['target']['id'])]
                c[0] += 1
                c[1] += int(x['value'])
            elif e['kind'] == 'gemSubmission':
                deps.append(int(x['value']))
            elif e['kind'] == 'death':
                deaths += 1
                cdeaths += x.get('context') == 'camp'
    ks = sorted(caps)
    gem = [(r, g, n, v) for (r, g), (n, v) in sorted(caps.items()) if v > 0]
    by_type = collections.Counter()
    for r, g, n, v in gem:
        by_type[gtype(d['groups'][g]['kinds']) if g in d['groups'] else 'C'] += v
    last, inter, split = {}, [], 0
    for (r1, g1, _, _), (r2, g2, _, _) in zip(gem, gem[1:]):
        split += g1 != g2 and r2 - r1 <= 3
    for r, g, _, _ in gem:
        if g in last:
            inter.append(r - last[g])
        last[g] = r
    return mp, dict(first=gem[0][0] if gem else 2000, c300=sum(r < 300 for r, *_ in gem), c600=sum(r < 600 for r, *_ in gem),
                    g600=sum(v for r, _, _, v in gem if r < 600), caps=len(gem), deaths=deaths, cdeaths=cdeaths,
                    deps=len(deps), depmed=st.median(deps) if deps else 0, gems=sum(v for *_, v in gem),
                    share=st.mean(n for _, _, n, _ in gem) if gem else 0, split=100 * split / max(1, len(gem) - 1),
                    inter=st.median(inter) if inter else 0, types=by_type)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('runs', nargs='+')
    ap.add_argument('--maps', nargs='*')
    a = ap.parse_args()
    dumps = {}
    cols = ['first', 'c300', 'c600', 'g600', 'caps', 'deaths', 'cdeaths', 'deps', 'depmed', 'gems', 'share', 'split', 'inter']
    print(f"{'run':28} {'map':14} {'n':>2} " + ' '.join(f'{c:>7}' for c in cols) + '   gems by type (W W+G K C M)')
    for run in a.runs:
        per = collections.defaultdict(list)
        for p in sorted(glob.glob(os.path.join(run, 'stats', '*.json'))):
            if a.maps and os.path.basename(p).split('__')[1] not in a.maps:
                continue
            try:
                mp, r = game(p, dumps)
            except (json.JSONDecodeError, KeyError, ValueError):
                continue
            per[mp].append(r)
        for mp in sorted(per):
            R = per[mp]
            vals = ' '.join(f"{st.median(x[c] for x in R):7.1f}" if c in ('share', 'split') else f"{st.median(x[c] for x in R):7.0f}" for c in cols)
            t = collections.Counter()
            for x in R:
                t.update(x['types'])
            ty = ' '.join(f"{t[k] / len(R):4.0f}" for k in ('W', 'W+G', 'K', 'C', 'M'))
            print(f"{os.path.basename(run.rstrip('/')):28} {mp:14} {len(R):2} {vals}   {ty}")


if __name__ == '__main__':
    main()
