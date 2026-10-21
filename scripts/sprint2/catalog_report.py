#!/usr/bin/env python3
"""Meta and our results from a compact catalog export (catalog-*.json, written by the browser export of 21/10).

  python3 scripts/sprint2/catalog_report.py CATALOG.json [--patch 1.0.2] [--min-rating 1700] [--out DIR]

The export holds, for every finished ranked group since 20/10 02:00 UTC where both teams were rated >= 1450 (and all of
ours): the group (both ratings before and after) and its five matches (map, patch id, rounds, end reason, both teams,
results, scores and drafts in pick order). Prints and writes to DIR:
  patches.txt   matches per patch id, first and last game;
  ours.txt      our games per map and patch: wins, wins expected from the ratings, vs expected, scores, rounds;
  weak.txt      our maps ranked by vs expected (all patches since 1.0.0 pooled, then 1.0.2 alone);
  meta.txt      per map, champions of teams rated >= --min-rating in the given patch: pick rate, wins vs expected,
                and the compositions played at least 5 times.
Standard library only.
"""
import argparse
import json
import math
import os
import statistics as st
from collections import defaultdict

US = '0de32b86-5bad-4f5a-be64-a729408f1f35'
NAMES = ['Ryth', 'Vesper', 'Vendetta', 'C&I', 'Stellar', 'Prism', 'Marcella', 'Willow', 'Ren', 'Varg', 'Tavi', 'HoR']


def expected(r, ro):
    return 1 / (1 + 10 ** ((ro - r) / 400))


def agg(L):
    n = len(L)
    w = sum(x for x, _ in L)
    e = sum(y for _, y in L)
    sd = 100 * math.sqrt(sum(y * (1 - y) for _, y in L)) / n if n else 0
    return n, w, e, (100 * (w - e) / n if n else 0.0), sd


def cname(c):
    c = int(c)
    return NAMES[c] if 0 <= c < len(NAMES) else f'#{c}'


def load(path):
    d = json.load(open(path, encoding='utf-8'))
    games = []
    for m in d['matches']:
        gi, mid, mp, pt, rounds, end, created, summ, status, ta, ra, sa, da, tb, rb, sb, db = m
        g = d['groups'][gi]
        gid, gcreated, gta, gra, grb_after_a, gtb, grb, grb_after_b = g[0], g[1], g[2], g[3], g[4], g[5], g[6], g[7]
        rating = {d['teams'][gta]: gra, d['teams'][gtb]: grb}
        A, B = d['teams'][ta], d['teams'][tb]
        if status != 'finished' or rating.get(A) is None or rating.get(B) is None:
            continue
        games.append(dict(id=mid, group=gid, created=created, map=d['maps'][mp], patch=d['patches'][pt].split(':')[0],
                          patch_full=d['patches'][pt], rounds=rounds or 0, end=d['ends'][end], summary=summ,
                          a=dict(team=A, name=d['teamNames'][ta], r=rating[A], win=ra == 'win', score=sa or 0, draft=[x for x in da.split(',') if x]),
                          b=dict(team=B, name=d['teamNames'][tb], r=rating[B], win=rb == 'win', score=sb or 0, draft=[x for x in db.split(',') if x])))
    return games


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('catalog')
    ap.add_argument('--patch', default='1.0.2')
    ap.add_argument('--min-rating', type=float, default=1700)
    ap.add_argument('--out', default='work/sprint2')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    games = load(a.catalog)
    out = {}

    # 1. patches
    by = defaultdict(list)
    for g in games:
        by[g['patch_full']].append(g['created'])
    lines = [f'{len(games)} finished ranked matches in the export']
    for p, L in sorted(by.items(), key=lambda kv: min(kv[1])):
        lines.append(f'  {p[:60]:60} {len(L):6} matches  {min(L)[:16]} .. {max(L)[:16]}')
    out['patches.txt'] = lines

    # 2. our games per map and patch
    ours = defaultdict(lambda: defaultdict(list))
    for g in games:
        for me, them in (('a', 'b'), ('b', 'a')):
            if g[me]['team'] == US:
                ours[g['map']][g['patch']].append(dict(win=g[me]['win'], e=expected(g[me]['r'], g[them]['r']), me=g[me]['score'],
                                                        them=g[them]['score'], rounds=g['rounds'], draft=tuple(g[me]['draft']),
                                                        opp=g[them]['name'], end=g['end'], id=g['id'], side=me))
    patches = sorted({p for m in ours.values() for p in m})
    lines = [f'Our ranked games per map (n wins expected vs-exp +/- sd | median gems us-them | median rounds), patches {patches}']
    rank = []
    for mp in sorted(ours):
        row = f'  {mp:24}'
        allg = []
        for p in patches:
            G = ours[mp].get(p, [])
            allg += G
            if G:
                n, w, e, v, sd = agg([(x['win'], x['e']) for x in G])
                row += f' | {p}: {n:3} {w:3} {e:5.1f} {v:+4.0f}+/-{sd:2.0f} {st.median(x["me"] for x in G):5.0f}-{st.median(x["them"] for x in G):<5.0f} {st.median(x["rounds"] for x in G):5.0f}'
            else:
                row += f' | {p}: {"-":>40}'
        lines.append(row)
        n, w, e, v, sd = agg([(x['win'], x['e']) for x in allg])
        G2 = ours[mp].get(a.patch, [])
        n2, w2, e2, v2, sd2 = agg([(x['win'], x['e']) for x in G2]) if G2 else (0, 0, 0, 0.0, 0)
        drafts = defaultdict(int)
        for x in allg:
            drafts[x['draft']] += 1
        top = max(drafts, key=drafts.get) if drafts else ()
        rank.append((v, mp, n, w, e, sd, n2, v2, sd2, ', '.join(cname(c) for c in top),
                     st.median(x['me'] - x['them'] for x in allg)))
    out['ours.txt'] = lines
    rank.sort()
    lines = ['Our maps from the weakest, all patches since 1.0.0 pooled (vs expected per 100 games), then ' + a.patch + ' alone',
             f"  {'map':24} {'n':>4} {'wins':>4} {'exp':>5} {'vs exp':>11} | {a.patch + ' n':>8} {'vs exp':>11} | median gem gap | our usual draft"]
    for v, mp, n, w, e, sd, n2, v2, sd2, dr, gap in rank:
        lines.append(f'  {mp:24} {n:4} {w:4} {e:5.1f} {v:+5.0f} +/-{sd:2.0f} | {n2:8} {v2:+5.0f} +/-{sd2:2.0f} | {gap:+8.0f}       | {dr}')
    tot = [(x['win'], x['e']) for m in ours.values() for L in m.values() for x in L]
    n, w, e, v, sd = agg(tot)
    lines.append(f'  ALL {n} games, {w} wins, {e:.1f} expected, {v:+.1f} +/- {sd:.1f}')
    out['weak.txt'] = lines

    # 3. meta of the patch
    champ = defaultdict(lambda: defaultdict(list))
    comp = defaultdict(lambda: defaultdict(list))
    seen = defaultdict(int)
    overall = defaultdict(list)
    ends = defaultdict(list)
    for g in games:
        if g['patch'] != a.patch:
            continue
        ends[g['map']].append(g)
        for me, them in (('a', 'b'), ('b', 'a')):
            if g[me]['r'] < a.min_rating:
                continue
            e = expected(g[me]['r'], g[them]['r'])
            seen[g['map']] += 1
            for c in set(g[me]['draft']):
                champ[g['map']][c].append((g[me]['win'], e))
                overall[c].append((g[me]['win'], e))
            comp[g['map']][tuple(sorted(g[me]['draft'], key=int))].append((g[me]['win'], e))
    nside = sum(seen.values())
    lines = [f'Meta of patch {a.patch}, teams rated >= {a.min_rating:.0f}: {nside} drafts',
             '  overall: ' + ', '.join(f'{cname(c)} {100 * len(L) / max(1, nside):.0f}% {agg(L)[3]:+.0f}' for c, L in sorted(overall.items(), key=lambda kv: -len(kv[1])))]
    for mp in sorted(ends):
        E = ends[mp]
        late = sum(1 for g in E if g['rounds'] >= 2000)
        lines.append(f'\n  {mp}: {len(E)} games, {100 * late / len(E):.0f}% at round 2000, median {st.median(g["rounds"] for g in E):.0f} rounds, '
                     f'winner {st.median(max(g["a"]["score"], g["b"]["score"]) for g in E):.0f} / loser {st.median(min(g["a"]["score"], g["b"]["score"]) for g in E):.0f} gems')
        if seen[mp]:
            lines.append('    champions: ' + ', '.join(f'{cname(c)} {100 * len(L) / seen[mp]:.0f}% {agg(L)[3]:+.0f} (n={len(L)})'
                                                     for c, L in sorted(champ[mp].items(), key=lambda kv: -len(kv[1]))))
            C = sorted(((agg(L), d) for d, L in comp[mp].items() if len(L) >= 5), key=lambda x: -x[0][3])
            if C:
                lines.append('    comps n>=5: ' + ' | '.join(f"{', '.join(cname(c) for c in d)} n={s[0]} {s[3]:+.0f}" for s, d in C[:5]))
    out['meta.txt'] = lines
    for k, L in out.items():
        open(os.path.join(a.out, k), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
        print(f'##### {k}')
        print('\n'.join(L if k != 'meta.txt' else L[:3]))
    print(f'(written to {a.out}/)')


if __name__ == '__main__':
    main()
