"""Step 3: which top-N teams win on our maps (patch 0.0.3, ranked), and download a few of their replays.
Usage: python experts.py [TOP=20] [GROUPS_PER_TEAM=80] [REPLAYS_PER_TEAM=3] [MAPS=elkring,expanse,fragment,interlock]
Replays need a signed-in browser: writes work/api/download_experts.js (paste in the console), then run place_replays.py."""
import json, os, sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import bcapi

TOP = int(sys.argv[1]) if len(sys.argv) > 1 else 20
PER_TEAM = int(sys.argv[2]) if len(sys.argv) > 2 else 80
REPLAYS = int(sys.argv[3]) if len(sys.argv) > 3 else 3
MINE = sys.argv[4].split(',') if len(sys.argv) > 4 else ['elkring', 'expanse', 'fragment', 'interlock']
ROOT = bcapi.ROOT

top = sorted(bcapi.ladder(), key=lambda t: t['rank'])[:TOP]
since = bcapi.parse('2026-10-16T22:00:00Z')  # engine 0.0.3 (current map versions)
with ThreadPoolExecutor(8) as ex:
    lists = list(ex.map(lambda t: bcapi.groups_since(t['teamId'], since, PER_TEAM, kind='ranked')[:PER_TEAM], top))
gids = sorted({g['id'] for L in lists for g in L})
print(f'top {TOP}: {len(gids)} distinct ranked groups', file=sys.stderr)
dets = {d['group']['id']: d for d in bcapi.details(gids)}

# per (team, map): matches played by that team on that map
rec = defaultdict(list)
for t, L in zip(top, lists):
    for g in L:
        for m in dets[g['id']]['matches']:
            if m['map'] not in MINE or (m.get('patchId') or '').split(':')[0] != '0.0.3' or m.get('status') != 'finished':
                continue
            s = next((s for s in m['sides'] if s['teamId'] == t['teamId']), None)
            o = next((s for s in m['sides'] if s['teamId'] != t['teamId']), None)
            if s and o:
                rec[(t['teamId'], m['map'])].append(dict(id=m['id'], win=s['result'] == 'win', gems=s['score'], opp_gems=o['score'],
                                                          rounds=m['rounds'], side=s['side'], draft=[int(x) for x in s['draft']],
                                                          opp=o['teamName'], opp_id=o['teamId']))
rank = {t['teamId']: t for t in top}
result = {}
for mp in MINE:
    rows = []
    for t in top:
        L = rec.get((t['teamId'], mp), [])
        if L:
            w = sum(r['win'] for r in L)
            rows.append(dict(rank=t['rank'], team=t['name'], teamId=t['teamId'], rating=round(t['rating']), n=len(L), wins=w,
                             gems=sum(r['gems'] or 0 for r in L) / len(L), opp=sum(r['opp_gems'] or 0 for r in L) / len(L),
                             rounds=sum(r['rounds'] for r in L) / len(L),
                             drafts=sorted({'+'.join(bcapi.CHAMPS[i] for i in sorted(r['draft'])) for r in L})))
    # experts: at least 4 games, best win rate then most games
    rows.sort(key=lambda r: (-(r['wins'] + 1) / (r['n'] + 2), -r['n']))
    result[mp] = rows
    print(f'\n=== {mp}')
    for r in rows[:8]:
        print(f"  #{r['rank']:2} {r['team'][:28]:28} {r['wins']:2}/{r['n']:2}  gems {r['gems']:4.0f} vs {r['opp']:4.0f}  rounds {r['rounds']:4.0f}  {r['drafts'][:2]}")
json.dump(result, open(os.path.join(bcapi.HERE, 'experts-' + '-'.join(MINE)[:60] + '.json'), 'w', encoding='utf-8'), indent=1)

# replays: 3 best teams per map (min 3 games), their wins preferred, REPLAYS each
jobs = []
for mp in MINE:
    for r in [r for r in result[mp] if r['n'] >= 3][:3]:
        L = sorted(rec[(r['teamId'], mp)], key=lambda x: (not x['win'], -(x['gems'] or 0)))[:REPLAYS]
        for x in L:
            safe = ''.join(c if c.isalnum() else '_' for c in r['team'])[:30]
            jobs.append((mp, x['id'], os.path.join(ROOT, 'replays', 'experts', mp, f"{safe}_{'W' if x['win'] else 'L'}_{x['side']}_{x['id'][:8]}.repl26a")))


ids = {mid: dict(map=mp, file=os.path.relpath(path, ROOT).replace(os.sep, '/')) for mp, mid, path in jobs}
json.dump(ids, open(os.path.join(bcapi.HERE, 'replay_ids.json'), 'w', encoding='utf-8'), indent=1)
js = bcapi.download_js(ids, 'experts.bin')
open(os.path.join(bcapi.HERE, 'download_experts.js'), 'w', encoding='utf-8').write(js)
print(f'\n{len(ids)} replays selected: paste work/api/download_experts.js in the console (signed in), then run place_replays.py', file=sys.stderr)
