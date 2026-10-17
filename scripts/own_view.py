#!/usr/bin/env python3
"""Our side of decoded server games: captures, deposits, deaths (who killed us, where), against the opponent's.
Usage: python3 scripts/own_view.py MATCH_ID [MATCH_ID ...]   (decoded JSON in work/topdb2/decoded)"""
import json, sys, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
CH = ['ryth', 'vesper', 'vendetta', 'cassi', 'issac', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi']
US = ('ESILV - Hidden Wolves', 'Hidden Wolves ESILV')
for mid in sys.argv[1:]:
    f = ROOT / 'work/topdb2/decoded' / f'{mid}.json'
    if not f.exists():
        continue
    d = json.loads(f.read_text())
    # Our side: the team whose champion ids... use the drafts order: side given by env or guessed from meta
    side = int(d.get('_side', 0))
    for side in (0, 1):
        pass
    print('===', mid[:8], 'final', d['final_round'], 'submitted', d['submitted'])
    for side in (0, 1):
        champs = [c for c in d['champs'] if c['team'] == side]
        ids = {c['id'] for c in champs}
        caps = [c for c in d['caps'] if c[1] == side]
        deps = [x for x in d['deps'] if x[1] == side or x[1] in ids]
        deaths = [x for x in d['deaths'] if x[1] in ids]
        print(f'  side {side}', [CH[c['type']][:4] for c in champs])
        print(f'    caps {len(caps)} by100 {sum(c[0] <= 100 for c in caps)} by200 {sum(c[0] <= 200 for c in caps)}  deps {len(deps)} gems {sum(x[3] for x in deps)}  first deps {[(x[0], x[3]) for x in deps[:6]]}')
        print(f'    deaths {len(deaths)}: {[(x[0], CH[[c for c in champs if c["id"] == x[1]][0]["type"]][:4]) for x in deaths[:10]]}')
