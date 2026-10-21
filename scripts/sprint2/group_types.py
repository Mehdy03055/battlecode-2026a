#!/usr/bin/env python3
"""Where the gems come from, per map: share of the captured gems by group type (elk+, wolf+gem clusters, wolf, clusters
alone, golem, monolith), for the expert winners (docs/sprint2/data/experts/games.json.gz) and, when experts.json holds
them (experts.py run on our summaries since the g_<type> keys exist), for our games and our opponents.

  python3 scripts/sprint2/group_types.py [--maps 00corners ...] [--out docs/sprint2/data/experts/TYPES-compare.txt]

Types come from the camp letters of docs/maps/v100/<map>.txt (scripts/sprint2/experts.py, group_type). Columns: share of
all captured gems per type, gems per game from elk groups, elk captures per game, round of the first elk capture
(median), gems captured before round 600, deaths per game.
"""
import argparse
import gzip
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts' / 'sprint2'))
sys.path.insert(0, str(ROOT / 'scripts' / 'meta'))
from experts import TYPES, group_type, load_dump  # noqa: E402

SHORT = {'elk': 'elk+', 'wolf_gems': 'W+G', 'wolf': 'wolf', 'clusters': 'clust', 'golem': 'golem', 'monolith': 'mono',
         'other': 'other'}


def expert_rows(games, dump):
    rows = []
    for g in games:
        r = {f'g_{k}': 0 for k in TYPES} | {f'c_{k}': 0 for k in TYPES}
        first_elk, g600 = None, 0
        for rnd, gi, gems in g['caps']:
            if gems <= 0:
                continue
            k = group_type(dump['groups'][gi]['kinds']) if gi in dump['groups'] else 'other'
            r[f'g_{k}'] += gems
            r[f'c_{k}'] += 1
            if k == 'elk' and first_elk is None:
                first_elk = rnd
            if rnd < 600:
                g600 += gems
        r.update(first_elk=first_elk, gems600=g600, deaths=g['deaths'])
        rows.append(r)
    return rows


def line(label, rows):
    if not rows:
        return f'  {label:28}   0'
    tot = sum(sum(r[f'g_{k}'] for k in TYPES) for r in rows) or 1
    n = len(rows)
    fe = [r['first_elk'] for r in rows if r.get('first_elk') is not None]
    return (f'  {label:28} {n:3} ' + ' '.join(f"{100 * sum(r[f'g_{k}'] for r in rows) / tot:6.0f}%" for k in TYPES) +
            f"  {sum(r['g_elk'] for r in rows) / n:7.0f} {sum(r['c_elk'] for r in rows) / n:6.1f} "
            f"{(int(st.median(fe)) if fe else '-'):>6} {int(st.median(r['gems600'] for r in rows)):7} "
            f"{sum(r['deaths'] for r in rows) / n:6.1f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--maps', nargs='+')
    ap.add_argument('--out')
    a = ap.parse_args()
    games = json.load(gzip.open(ROOT / 'docs/sprint2/data/experts/games.json.gz'))
    experts = json.load(open(ROOT / 'docs/sprint2/data/experts/experts.json', encoding='utf-8'))
    out = ['# Gems by group type (share of all captured gems), elk gems and captures per game, first elk capture (median round),',
           '# gems captured before round 600 (median), deaths per game. Experts = winners rated >= 1850, patch 1.0.2.', '',
           f"  {'map / who':28} {'n':>3} " + ' '.join(f'{SHORT[k]:>7}' for k in TYPES) +
           f"  {'elk g/g':>7} {'elk c':>6} {'1st K':>6} {'gems600':>7} {'deaths':>6}"]
    tot = defaultdict(list)
    for mp in sorted(a.maps or games):
        dump = load_dump(ROOT / 'docs/maps/v100' / f'{mp}.txt')
        rows = expert_rows(games[mp], dump)
        tot['experts'] += rows
        out.append(mp)
        out.append(line('experts (winners)', rows))
        ours = experts.get(mp, {}).get('ours', [])
        if ours and 'g_elk' in ours[0]['us']:
            for lab in sorted({o['label'] for o in ours}):
                for who in ('us', 'them'):
                    rr = [dict(o[who], first_elk=None) for o in ours if o['label'] == lab]
                    out.append(line(f"{'us' if who == 'us' else 'opp of us'} {lab}", rr))
                    tot[f"{'us' if who == 'us' else 'opp of us'} {lab}"] += rr
    out += ['', 'ALL MAPS'] + [line(k, v) for k, v in tot.items()]
    text = '\n'.join(out) + '\n'
    print(text)
    if a.out:
        open(a.out, 'w', encoding='utf-8').write(text)


if __name__ == '__main__':
    main()
