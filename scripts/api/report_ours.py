"""Per-map statistics of our ranked matches (from our_matches.json), current engine patch only."""
import json, os, sys
from collections import Counter, defaultdict
import bcapi

PATCH = sys.argv[1] if len(sys.argv) > 1 else '0.0.3'
MINE = ['elkring', 'expanse', 'fragment', 'interlock']
rows = [r for r in json.load(open(os.path.join(bcapi.HERE, 'our_matches.json'), encoding='utf-8')) if r['patch'] == PATCH]


def name(d):
    return '+'.join(bcapi.CHAMPS[i] for i in sorted(d))


def stats(L):
    n = len(L)
    return dict(n=n, win=100 * sum(r['win'] for r in L) / n, gems=sum(r['gems'] for r in L) / n,
                opp=sum(r['opp_gems'] for r in L) / n, rounds=sum(r['rounds'] for r in L) / n,
                winA=100 * sum(r['win'] for r in L if r['side'] == 'a') / max(1, sum(r['side'] == 'a' for r in L)),
                winB=100 * sum(r['win'] for r in L if r['side'] == 'b') / max(1, sum(r['side'] == 'b' for r in L)),
                timeout=100 * sum(r['rounds'] >= 2000 for r in L) / n)


by = defaultdict(list)
for r in rows:
    by[r['map']].append(r)
summary = {mp: stats(L) for mp, L in by.items()}
print(f"patch {PATCH}: {len(rows)} matches, {rows and min(r['at'] for r in rows)[:16]} .. {rows and max(r['at'] for r in rows)[:16]}\n")
print(f"{'map':12} {'n':>3} {'win%':>5} {'gems':>5} {'opp':>5} {'rounds':>6} {'A%':>4} {'B%':>4} {'2000r%':>6}")
for mp in sorted(summary, key=lambda k: -summary[k]['win']):
    s = summary[mp]
    tag = ' <== Alex' if mp in MINE else ''
    print(f"{mp:12} {s['n']:3} {s['win']:4.0f}% {s['gems']:5.0f} {s['opp']:5.0f} {s['rounds']:6.0f} {s['winA']:4.0f} {s['winB']:4.0f} {s['timeout']:6.0f}{tag}")

out = {}
for mp in MINE + ['rows']:
    L = by.get(mp, [])
    if not L:
        continue
    print(f"\n=== {mp}")
    dc = Counter(name(r['draft']) for r in L)
    drafts = []
    for d, c in dc.most_common(4):
        S = [r for r in L if name(r['draft']) == d]
        drafts.append((d, c, 100 * sum(r['win'] for r in S) / c))
        print(f"  our draft {d:45} x{c:3}  win {drafts[-1][2]:3.0f}%")
    od = Counter(name(r['opp_draft']) for r in L if r['win'] is False)
    print('  drafts that beat us:', od.most_common(3))
    lost_to = Counter(r['opp'] for r in L if not r['win'])
    print('  lost most to:', lost_to.most_common(5))
    out[mp] = dict(summary[mp], drafts=drafts, beat_us=od.most_common(3), lost_to=lost_to.most_common(5))
json.dump(dict(summary=summary, mine=out), open(os.path.join(bcapi.HERE, 'our_summary.json'), 'w', encoding='utf-8'), indent=1)
