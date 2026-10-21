#!/usr/bin/env python3
"""First look at the ranked matches of one engine patch (default 1.0.0, the balance change of 20/10).

  python scripts/meta/meta.py catalog --hours 14      (or work/balance/matin.ps1, step 4)
  python work/balance/post_patch.py [--patch 1.0.0] [--min-rating 1700] [--maps 00ambush,01fracture]

Reads work/meta/meta.sqlite read-only (catalog data only: no summary needed). Prints
  1. our games per map: wins, wins expected from the ratings, "vs exp", rounds, scores;
  2. every team: how games end per map (by gems or at round 2000), rounds, the winner's score;
  3. per map, the champions of teams rated >= --min-rating: pick rate and wins vs expected;
  4. per map, the compositions played at least 3 times, by wins vs expected.
Standard library only.
"""
import argparse
import json
import math
import sqlite3
import statistics as st
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAMES = ['Ryth', 'Vesper', 'Vendetta', 'C&I', 'Stellar', 'Prism', 'Marcella', 'Willow', 'Ren', 'Varg', 'Tavi', 'NEW11', 'NEW12', 'NEW13']


def expected(r, ro):
    return 1 / (1 + 10 ** ((ro - r) / 400))


def vs(L):
    """L: list of (win, expected). Returns n, wins, expected, vs exp per 100 games, sd."""
    n = len(L)
    w = sum(x for x, _ in L)
    e = sum(y for _, y in L)
    sd = 100 * math.sqrt(sum(y * (1 - y) for _, y in L)) / n if n else 0
    return n, w, e, (100 * (w - e) / n if n else 0), sd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--patch', default='1.0.0')
    ap.add_argument('--team', default='Hidden Wolves')
    ap.add_argument('--min-rating', type=float, default=1700)
    ap.add_argument('--maps', help='comma-separated maps (default all)')
    a = ap.parse_args()
    db = sqlite3.connect((ROOT / 'work' / 'meta' / 'meta.sqlite').resolve().as_uri() + '?mode=ro', uri=True)
    rows = db.execute("select created, map, rounds, end_reason, a_name, a_rating, a_result, a_score, a_draft, "
                      "b_name, b_rating, b_result, b_score, b_draft from matches where kind = 'ranked' and patch = ? "
                      "order by created", (a.patch,)).fetchall()
    only = set(a.maps.split(',')) if a.maps else None
    if only:
        rows = [r for r in rows if r[1] in only]
    if not rows:
        print(f'no ranked match of patch {a.patch} in the base: run "python scripts/meta/meta.py catalog --hours 14" first')
        return
    print(f'patch {a.patch}: {len(rows)} ranked matches, {rows[0][0][:16]} .. {rows[-1][0][:16]} UTC\n')
    ours = defaultdict(list)
    allg = defaultdict(list)
    champ = defaultdict(lambda: defaultdict(list))
    comps = defaultdict(lambda: defaultdict(list))
    sides = defaultdict(int)
    for created, mp, rounds, end, an, ar, ares, asc, ad, bn, br, bres, bsc, bd in rows:
        allg[mp].append((rounds, end, max(asc or 0, bsc or 0), min(asc or 0, bsc or 0)))
        for name, r, res, sc, dr, oname, ro, osc in ((an, ar, ares, asc, ad, bn, br, bsc), (bn, br, bres, bsc, bd, an, ar, asc)):
            if r is None or ro is None:
                continue
            e = expected(r, ro)
            win = 1 if res == 'win' else 0
            draft = tuple(sorted(json.loads(dr or '[]')))
            if a.team in (name or ''):
                ours[mp].append(dict(win=win, e=e, rounds=rounds, end=end, me=sc or 0, them=osc or 0, opp=oname, draft=draft))
            if r >= a.min_rating:
                sides[mp] += 1
                for c in draft:
                    champ[mp][c].append((win, e))
                comps[mp][draft].append((win, e))
    maps = sorted(allg)

    print('1. Our games' + ' ' * 18 + '   n wins expect  vs exp       rounds (med)  gems us-them (med)  ended at 2000')
    tot = []
    for mp in maps:
        G = ours.get(mp, [])
        if not G:
            continue
        tot += G
        n, w, e, v, sd = vs([(g['win'], g['e']) for g in G])
        late = sum(1 for g in G if g['rounds'] and g['rounds'] >= 2000)
        print(f"  {mp:26} {n:3} {w:4} {e:6.1f} {v:+5.0f} +/-{sd:2.0f}   {st.median(g['rounds'] or 0 for g in G):6.0f}"
              f"        {st.median(g['me'] for g in G):5.0f} - {st.median(g['them'] for g in G):5.0f}      {late}/{n}")
    if tot:
        n, w, e, v, sd = vs([(g['win'], g['e']) for g in tot])
        print(f"  {'ALL':26} {n:3} {w:4} {e:6.1f} {v:+5.0f} +/-{sd:2.0f}")
    print('\n2. All teams' + ' ' * 18 + '   n  at 2000  rounds (med)  winner gems (med)  loser gems (med)')
    for mp in maps:
        G = allg[mp]
        late = sum(1 for g in G if (g[0] or 0) >= 2000)
        print(f"  {mp:26} {len(G):4} {100 * late / len(G):6.0f}%  {st.median(g[0] or 0 for g in G):8.0f}  {st.median(g[2] for g in G):12.0f}"
              f"  {st.median(g[3] for g in G):15.0f}")
    print(f'\n3. Champions per map, teams rated >= {a.min_rating:.0f} (pick rate, wins vs expected per 100 games, n)')
    for mp in maps:
        if not sides[mp]:
            continue
        parts = []
        for c, L in sorted(champ[mp].items(), key=lambda kv: -len(kv[1])):
            n, w, e, v, sd = vs(L)
            parts.append(f"{NAMES[c] if c < len(NAMES) else c} {100 * n / sides[mp]:.0f}% {v:+.0f} (n={n})")
        our = {g['draft'] for g in ours.get(mp, [])}
        print(f"  {mp} ({sides[mp]} drafts): " + ', '.join(parts))
        if our:
            print(f"      our drafts: " + ' | '.join(', '.join(NAMES[c] for c in d) for d in our))
    print('\n4. Compositions played at least 3 times (wins vs expected per 100 games)')
    for mp in maps:
        L = [(d, vs(v)) for d, v in comps[mp].items() if len(v) >= 3]
        L.sort(key=lambda x: -x[1][3])
        if L:
            print(f'  {mp}: ' + ' | '.join(f"{', '.join(NAMES[c] for c in d)} n={s[0]} {s[3]:+.0f}" for d, s in L[:4]))


if __name__ == '__main__':
    main()
