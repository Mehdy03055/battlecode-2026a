#!/usr/bin/env python3
"""How an expert team plays one map, from decoded replays (work/topdb2/decoded).
Usage: python3 scripts/expert_view.py MAP TEAM [--games 3]
Per game: draft, captures (round, group, gems), deposits, deaths, and where each champion is every 25 rounds."""
import json, glob, sys, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
CH = ['ryth', 'vesper', 'vendetta', 'cassi', 'issac', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi']
mp, team = sys.argv[1], sys.argv[2]
ng = int(sys.argv[sys.argv.index('--games') + 1]) if '--games' in sys.argv else 3
newname = {'collision2': 'collision', 'corners2': 'corners', 'expanse2': 'expanse', 'lanes2': 'lanes', 'interlock2': 'interlock', 'packs2': 'packs', 'rushbait_v2': 'rushbait-v2'}
groups = []
for l in (ROOT / 'docs/maps/new' / f"{newname.get(mp, mp)}.txt").read_text().splitlines():
    if l.startswith('group'):
        p = l.split(':'); m = p[0].split()
        groups.append((int(m[2].split('=')[1]), int(m[3].split('=')[1]), p[1].strip()[:30]))
cat = {json.loads(l)['match']: json.loads(l) for l in open(ROOT / 'work/topdb2/catalog.jsonl')}
games = []
for f in glob.glob(str(ROOT / 'work/topdb2/decoded/*.json')):
    r = cat.get(Path(f).stem)
    if r and r['map'] == mp and team in (r['teamA'], r['teamB']):
        games.append((r['round'], f, r))
games.sort()
for rnd, f, r in games[:ng]:
    d = json.load(open(f)); side = 0 if r['teamA'] == team else 1
    opp = r['teamB'] if side == 0 else r['teamA']
    mine = [c for c in d['champs'] if c['team'] == side]
    ids = {c['id'] for c in mine}
    print(f"=== {team} vs {opp} side {side} winner {r['winner']} round {rnd} gems {r['gemsA']}:{r['gemsB']}")
    print('  team', [CH[c['type']] for c in mine])
    print('  caps', [(c[0], c[2], groups[c[2]][0]) for c in d['caps'] if c[1] == side])
    print('  opp caps', [(c[0], c[2]) for c in d['caps'] if c[1] != side][:25])
    print('  deps', [(x[0], x[3]) for x in d['deps'] if x[1] in ids or x[1] == side][:25])
    dm = collections.Counter(x[1] in ids for x in d['deaths'])
    print('  deaths us/them', dm[True], dm[False], 'first', [(x[0], CH[[c for c in d['champs'] if c['id'] == x[1]][0]['type']]) for x in d['deaths'][:8]])
    fr = {x[0]: x[1] for x in d['frames']}
    for t in range(25, min(rnd, 400), 25):
        if t in fr:
            print('  r', t, [(CH[c['type']][:4], tuple(fr[t][i][:2]) if fr[t][i] else None) for i, c in enumerate(d['champs']) if c['team'] == side])
