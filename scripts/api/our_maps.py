"""Step 1-2: our ranked matches of the last N days, statistics per map. Writes work/api/our_matches.json."""
import json, os, sys
from collections import Counter, defaultdict
import bcapi

days = float(sys.argv[1]) if len(sys.argv) > 1 else 3
gs = [g for g in bcapi.groups_since(bcapi.OUR_ID, bcapi.days_ago(days)) if g['kind'] == 'ranked']
print(f'{len(gs)} ranked groups in the last {days} days', file=sys.stderr)
rows = []
for d in bcapi.details([g['id'] for g in gs]):
    for m in d['matches']:
        if m.get('status') != 'finished' or len(m['sides']) != 2:
            continue
        us = next((s for s in m['sides'] if s['teamId'] == bcapi.OUR_ID), None)
        if not us:
            continue
        them = next(s for s in m['sides'] if s is not us)
        rows.append(dict(id=m['id'], map=m['map'], rounds=m['rounds'], end=m['endReason'], side=us['side'],
                         win=us['result'] == 'win', gems=us['score'], opp_gems=them['score'], opp=them['teamName'],
                         opp_id=them['teamId'], draft=[int(x) for x in us['draft']], opp_draft=[int(x) for x in them['draft']],
                         at=m['createdAt'], patch=(m.get('patchId') or '').split(':')[0]))
with open(os.path.join(bcapi.HERE, 'our_matches.json'), 'w', encoding='utf-8') as fh:
    json.dump(rows, fh, indent=0)

by = defaultdict(list)
for r in rows:
    by[r['map']].append(r)
print(f"{'map':14} {'n':>4} {'win%':>5} {'gems':>5} {'opp':>5} {'rounds':>6}  A-win% B-win%  ends")
for mp in sorted(by, key=lambda k: -sum(r['win'] for r in by[k]) / len(by[k])):
    L = by[mp]; n = len(L)
    def wr(side):
        S = [r for r in L if r['side'] == side]
        return f"{100 * sum(r['win'] for r in S) / len(S):5.0f}%" if S else '    -'
    ends = Counter(r['end'] for r in L).most_common(2)
    G = [r for r in L if r['gems'] is not None and r['opp_gems'] is not None] or [dict(gems=0, opp_gems=0)]
    print(f"{mp:14} {n:4} {100 * sum(r['win'] for r in L) / n:4.0f}% {sum(r['gems'] for r in G) / len(G):5.0f} "
          f"{sum(r['opp_gems'] for r in G) / len(G):5.0f} {sum(r['rounds'] for r in L) / n:6.0f}  {wr('a')} {wr('b')}  {ends}")
