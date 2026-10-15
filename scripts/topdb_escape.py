#!/usr/bin/env python3
"""Low-health episodes (a champion drops under 30%): how often it dies within
12 rounds, for us and for the opponent, by number of enemies within 5 tiles.

Usage: python3 scripts/topdb_escape.py VERSION [VERSION ...]
"""
import collections, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from server_eval import matches, US


def main():
    for ver in sys.argv[1:]:
        res = {'us': collections.Counter(), 'op': collections.Counter()}
        for m in matches(ver):
            f = ROOT / 'work/topdb/decoded' / f"{m['match']}.json"
            if not f.exists():
                continue
            d = json.loads(f.read_text())
            side = 0 if m['teamA'] == US else 1
            champs = {x['id']: x for x in d['champs']}
            idx = {x['id']: i for i, x in enumerate(d['champs'])}
            frames = sorted(d['frames'])
            deaths = collections.defaultdict(list)
            for r, cid, l, k, kind in d['deaths']:
                deaths[cid].append(r)
            for cid, c in champs.items():
                if c['type'] == 3:
                    continue
                k = 'us' if c['team'] == side else 'op'
                i = idx[cid]
                low = False
                for rnd, fr in frames:
                    s = fr[i]
                    if not s or not s[4]:
                        low = False
                        continue
                    frac = s[2] / s[3]
                    if not low and frac < 0.3:
                        low = True
                        died = any(rnd < r <= rnd + 12 for r in deaths[cid])
                        en = sum(1 for c2, j in idx.items() if champs[c2]['team'] != c['team'] and fr[j] and fr[j][4]
                                 and max(abs(fr[j][0] - s[0]), abs(fr[j][1] - s[1])) <= 5)
                        e = min(en, 3)
                        res[k]['n'] += 1
                        res[k]['died'] += died
                        res[k][f'n{e}'] += 1
                        res[k][f'd{e}'] += died
                    if low and frac > 0.6:
                        low = False
        for k, r in res.items():
            print(f"{ver} {k}: low episodes {r['n']} died {r['died'] * 100 // max(1, r['n'])}%  " +
                  ' '.join(f"en{e}: {r[f'n{e}']} died {r[f'd{e}'] * 100 // max(1, r[f'n{e}'])}%" for e in range(4)))


if __name__ == '__main__':
    main()
