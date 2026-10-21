#!/usr/bin/env python3
"""Server check of the candidates' drafts: on each map whose draft a candidate changes, how do the teams rated >= 1700
fare with Vesper Vale + Vendetta, with Vendetta + Willow + Vesper Vale, and with the candidate's exact composition,
against the other drafts of the same map (patch 1.0.2, ranked games of the public catalog).

  python3 scripts/sprint2/comp_check.py work/sprint2/catalog.json [--patch 1.0.2] [--min-rating 1700]

vs expected = (wins - wins expected from the two Elo ratings) per 100 games, +/- one standard deviation (binomial, from
the expected probabilities). The five games of a group share both teams, so the real uncertainty is a bit larger, and a
handful of teams can make up a whole category: the number of distinct teams is shown. "diff" = category minus the
other drafts of the map, with its standard deviation. A map is flagged when the candidate's category is below the
expectation with n >= 20.
"""
import argparse
import math
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catalog_report import load, expected, agg, cname  # noqa: E402

RYTH, VESPER, VENDETTA, CI, STELLAR, PRISM, MARCELLA, WILLOW, REN, VARG, TAVI, HOR = map(str, range(12))
VVM = [VESPER, VENDETTA, MARCELLA, RYTH, VARG]
VDW = [VENDETTA, WILLOW, VESPER, RYTH, VARG]
MONO = [REN, VARG, VENDETTA, RYTH, CI]
# Maps whose draft the candidates change, with team size and the order drafted (docs/sprint2/JOURNAL.md, E10 and E12).
CHANGES = [
    ('00ambush', 5, VVM, 1), ('00corners', 5, VVM, 1), ('00elkring', 5, VDW, 1), ('00monolith', 5, MONO, 1),
    ('00rushbait_v2', 4, VVM, 1), ('01big_world', 5, VVM, 1), ('01corridors', 5, VVM, 1), ('01fracture', 5, VVM, 1),
    ('01gold_rush', 3, VVM, 1), ('01shortcut', 4, VVM, 1),
    ('00collision', 3, VVM, 2), ('00lanes', 5, VVM, 2), ('00packs', 3, VVM, 2), ('00quadrants', 5, VVM, 2),
    ('00reverse_spiral', 4, VVM, 2), ('00split', 5, VVM, 2), ('01broken_curve', 3, VVM, 2),
    ('01concentrated_wealth', 5, VVM, 2), ('01hooks', 4, VVM, 2), ('01islands', 5, VVM, 2), ('01starfish', 5, VVM, 2),
]


def fmt(L, teams):
    if not L:
        return f"{'n=0':>8} {'':>14} {'':>8}"
    n, w, e, v, sd = agg(L)
    return f"{'n=' + str(n):>8} {v:+6.0f} +/-{sd:3.0f} {len(teams):3} teams"


def diff(A, B):
    if not A or not B:
        return '', None
    a, b = agg(A), agg(B)
    d = a[3] - b[3]
    s = math.hypot(a[4], b[4])
    return f'{d:+5.0f} +/-{s:3.0f}', d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('catalog')
    ap.add_argument('--patch', default='1.0.2')
    ap.add_argument('--min-rating', type=float, default=1700)
    a = ap.parse_args()
    games = [g for g in load(a.catalog) if g['patch'] == a.patch]
    sides = defaultdict(list)  # map -> (draft set, (win, expected), team)
    for g in games:
        for me, them in (('a', 'b'), ('b', 'a')):
            if g[me]['r'] >= a.min_rating:
                sides[g['map']].append((set(g[me]['draft']), (g[me]['win'], expected(g[me]['r'], g[them]['r'])), g[me]['team']))
    print(f'Patch {a.patch}, drafts of teams rated >= {a.min_rating:.0f}; vs expected per 100 games +/- 1 sd; '
          f'diff = category minus the other drafts of the map')
    flags = []
    for mp, size, order, cand in CHANGES:
        S = sides.get(mp, [])
        exact = set(order[:size])
        cats = [
            ('Vesper + Vendetta', lambda d: {VESPER, VENDETTA} <= d),
            ('Vendetta + Willow + Vesper', lambda d: {VESPER, VENDETTA, WILLOW} <= d),
            ('candidate: ' + ', '.join(cname(c) for c in order[:size]), lambda d: d == exact),
        ]
        print(f"\n{mp} (candidate {cand}, {size} champions): {len(S)} drafts, all {fmt([x[1] for x in S], {x[2] for x in S})}")
        for name, test in cats:
            In = [x for x in S if test(x[0])]
            Out = [x for x in S if not test(x[0])]
            dtxt, d = diff([x[1] for x in In], [x[1] for x in Out])
            print(f"  {name:44} {fmt([x[1] for x in In], {x[2] for x in In})}   others {fmt([x[1] for x in Out], {x[2] for x in Out})}   diff {dtxt}")
        # The category the candidate actually drafts: Vendetta + Willow + Vesper on elkring, the exact composition on
        # monolith (no Vesper), Vesper + Vendetta elsewhere.
        main_test = cats[1][1] if order is VDW else (cats[2][1] if order is MONO else cats[0][1])
        In = [x[1] for x in S if main_test(x[0])]
        if len(In) >= 20 and agg(In)[3] < 0:
            flags.append((mp, cand, agg(In)))
    print('\nContradicted maps (candidate category below expectation, n >= 20):')
    for mp, cand, (n, w, e, v, sd) in flags:
        print(f'  {mp} (candidate {cand}): n={n} vs expected {v:+.0f} +/- {sd:.0f}')
    if not flags:
        print('  none')


if __name__ == '__main__':
    main()
