#!/usr/bin/env python3
"""Calibrated local field (docs/sprint2/AUTOTUNE.md, section 3): which local opponents make the local difference between
two versions of our bot predict the server's, map by map.

  python3 scripts/sprint2/calibrate.py --old work/gauntlet/ref-all ... --new work/gauntlet/c1-all ... \
      [--server-old docs/sprint2/data/server/unranked-v60.txt --server-new docs/sprint2/data/server/unranked-v62.txt] \
      [--out docs/sprint2/data/field-calibrated.txt]

--old / --new: gauntlet directories of the two versions (here tune-ref = v60 and tune-cand1 = v62), against the same
opponents. Per opponent o and map m, the local difference D[o][m] = mean over sides of score(new) - score(old), with
score = win + 0.5 x gem gap / 1000 (gap capped at +-1000), the score of scripts/sprint2/server_pairs.py.
A field is a set of opponents with equal weights; its difference on a map is the mean of D over its opponents.
Criteria (AUTOTUNE.md): 1) same class as the server on >= 8 maps of 10 (classes: '+' above +TAU, '0' within +-TAU,
'-' below -TAU; on the server's '0' maps the local difference must be '0' or '-'); 2) Spearman rank correlation with the
server >= 0.6; 3) local win rate of the new version close to its server win rate against the plan's teams.
Every subset of at least --min-size opponents is scored (agreement, then Spearman, then win-rate distance); the best is
chosen on one set of 5 maps of the plan and checked on the other 5 (out of sample), both ways; then leave one map out
(chosen on 9 maps, predicted on the 10th, for each map); then chosen on all 10 maps.
"""
import argparse
import itertools
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from server_pairs import load as load_server, per_map, score  # noqa: E402

SET1 = ['00rushbait_v2', '00rows', '01gold_rush', '01corridors', '01big_world']
SET2 = ['00ambush', '00corners', '00elkring', '01shortcut', '01fracture']
TAU = 0.15


def load_local(dirs):
    out = {}
    for d in dirs:
        for line in open(Path(d) / 'results.jsonl', encoding='utf-8'):
            r = json.loads(line)
            if r.get('result') in ('win', 'loss', 'draw'):
                out[(r['opp'], r['map'], r['side'])] = (r['result'] == 'win', r['gems'] - r['opp_gems'])
    return out


def cls(x):
    return '+' if x > TAU else ('-' if x < -TAU else '0')


def agree(local, server):
    s, l = cls(server), cls(local)
    return l in ('0', '-') if s == '0' else l == s


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2
        i = j + 1
    return r


def spearman(a, b):
    if len(a) < 3:
        return 0.0
    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5
    return num / den if den else 0.0


class Data:
    def __init__(self, old, new, server):
        self.D = defaultdict(dict)     # opp -> map -> local score difference (mean over sides)
        self.W = defaultdict(dict)     # opp -> map -> local win rate of the new version
        self.G = defaultdict(dict)     # opp -> map -> games
        for (o, m, s) in set(old) & set(new):
            pass
        by = defaultdict(list)
        for k in set(old) & set(new):
            by[(k[0], k[1])].append((old[k], new[k]))
        for (o, m), L in by.items():
            self.D[o][m] = sum(score(*b) - score(*a) for a, b in L) / len(L)
            self.W[o][m] = sum(b[0] for _, b in L) / len(L)
            self.G[o][m] = len(L)
        self.S = {m: sum(score(*y) - score(*x) for x, y in L) / len(L) for m, L in server.items()}
        self.SW = sum(y[0] for L in server.values() for _, y in L) / sum(len(L) for L in server.values())
        self.opps = sorted(self.D)

    def field(self, opps, maps):
        """Local difference per map and win rate of the new version for a field (equal weights)."""
        loc, wins, n = {}, 0.0, 0
        for m in maps:
            xs = [self.D[o][m] for o in opps if m in self.D[o]]
            if xs:
                loc[m] = sum(xs) / len(xs)
            for o in opps:
                if m in self.W[o]:
                    wins += self.W[o][m]
                    n += 1
        return loc, (wins / n if n else 0.0)

    def criteria(self, opps, maps):
        loc, wr = self.field(opps, maps)
        ms = [m for m in maps if m in loc and m in self.S]
        a = sum(agree(loc[m], self.S[m]) for m in ms)
        rho = spearman([loc[m] for m in ms], [self.S[m] for m in ms])
        return a, len(ms), rho, wr, loc

    def best(self, maps, min_size):
        best = None
        for k in range(min_size, len(self.opps) + 1):
            for sub in itertools.combinations(self.opps, k):
                a, n, rho, wr, _ = self.criteria(sub, maps)
                key = (a, round(rho, 3), -abs(wr - self.SW), k)
                if best is None or key > best[0]:
                    best = (key, sub)
        return best[1]


def table(d, opps, maps, title):
    a, n, rho, wr, loc = d.criteria(opps, maps)
    lines = [f'{title}: agreement {a}/{n}, Spearman {rho:+.2f}, local win rate of the new version {100 * wr:.0f}% '
             f'(server {100 * d.SW:.0f}%)',
             f"  {'map':16} {'server':>7} {'local':>7}  class  agree"]
    for m in maps:
        if m in loc:
            lines.append(f"  {m:16} {d.S[m]:+7.3f} {loc[m]:+7.3f}  {cls(d.S[m])}/{cls(loc[m])}    {'yes' if agree(loc[m], d.S[m]) else 'NO'}")
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--old', nargs='+', required=True)
    ap.add_argument('--new', nargs='+', required=True)
    ap.add_argument('--server-old', default='docs/sprint2/data/server/unranked-v60.txt')
    ap.add_argument('--server-new', default='docs/sprint2/data/server/unranked-v62.txt')
    ap.add_argument('--min-size', type=int, default=3)
    ap.add_argument('--exclude', nargs='*', default=[])
    ap.add_argument('--out')
    a = ap.parse_args()
    d = Data(load_local(a.old), load_local(a.new), per_map(load_server(a.server_old), load_server(a.server_new)))
    d.opps = [o for o in d.opps if o not in a.exclude]
    maps = SET1 + SET2
    out = ['# Calibrated local field (scripts/sprint2/calibrate.py). Local and server differences are new - old version',
           '# (here v62 - v60), score = win + 0.5 x gem gap / 1000. Classes: + above +%.2f, 0 within, - below.' % TAU, '']
    out.append('Per opponent: local difference per map (both sides), local win rate of the new version')
    out.append(f"  {'opponent':26} " + ' '.join(f'{m[2:10]:>9}' for m in maps) + '   win%')
    for o in d.opps:
        _, wr = d.field([o], maps)
        out.append(f'  {o:26} ' + ' '.join(f"{d.D[o][m]:+9.2f}" if m in d.D[o] else f"{'':>9}" for m in maps) + f'   {100 * wr:4.0f}')
    out.append(f"  {'server':26} " + ' '.join(f'{d.S[m]:+9.2f}' for m in maps) + f'   {100 * d.SW:4.0f}')
    out.append('')
    out += table(d, d.opps, maps, 'Old field (all opponents, equal weights), 10 maps')
    for train, test, name in ((SET1, SET2, 'set 1 -> set 2'), (SET2, SET1, 'set 2 -> set 1')):
        sub = d.best(train, a.min_size)
        out += ['', f'Out of sample, {name}: field chosen on {", ".join(train)}: {", ".join(sub)}']
        out += table(d, sub, train, '  in sample')
        out += table(d, sub, test, '  OUT OF SAMPLE')
    # Leave one map out: the field chosen on the 9 other maps predicts the class of the left-out map.
    out += ['', 'Leave one map out (field chosen on the 9 other maps, prediction on the 10th):']
    hits = 0
    for m in maps:
        sub = d.best([x for x in maps if x != m], a.min_size)
        loc, _ = d.field(sub, [m])
        ok = agree(loc[m], d.S[m])
        hits += ok
        out.append(f"  {m:16} server {d.S[m]:+.3f} ({cls(d.S[m])})  predicted {loc[m]:+.3f} ({cls(loc[m])})  {'yes' if ok else 'NO'}   field: {', '.join(sub)}")
    out.append(f'  leave-one-out agreement: {hits}/{len(maps)}')
    sub = d.best(maps, a.min_size)
    out += ['', f'Field chosen on the 10 maps: {", ".join(sub)} (equal weights)']
    out += table(d, sub, maps, 'Calibrated field, 10 maps (in sample)')
    text = '\n'.join(out) + '\n'
    print(text)
    if a.out:
        open(a.out, 'w', encoding='utf-8').write(text)


if __name__ == '__main__':
    main()
