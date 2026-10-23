#!/usr/bin/env python3
"""Prism's deaths and bag in scripts/pf/run.py series (tune-prismsafe trace, E42).

  python3 scripts/sprint2/prism_safe.py diag BOT [opp1,opp2,...]        deaths of Prism: round, bag, health, mode, killers
  python3 scripts/sprint2/prism_safe.py cmp NEW OLD [opp1,...] [--maps m1,m2]   bag protection and paired results

Trace lines (bots/tune-prismsafe, P_PS_LOG): `P round rank gems focus hp` every 100 rounds (tune-prism; first runs
also had `Q round gems hp` every 10 rounds); at Prism's death
`X round gems hp hpAtContact contactRounds lastMode modeAtContact near closest stunned kinds(hex) ourScore theirScore`
(state at Prism's last turn; contact = the run of turns with an enemy champion within 8 tiles before the death).
"""
import collections
import json
import math
import statistics as st
import sys
from pathlib import Path

D = Path(__file__).resolve().parents[2] / 'work' / 'pf'
OPPS = ['tune-imit-hor', 'tune-imit-str', 'tune-imit-van', 'tune-recall-c']
KINDS = ['ryth', 'vesper', 'vendetta', 'cassi', 'issac', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi', 'hor']


def games(bot, opps, maps=None):
    """One record per game: result plus Prism's deaths and its bag at the end."""
    out = {}
    for o in opps:
        tag = f'{bot}-vs-{o}'
        for r in map(json.loads, (D / tag / 'results.jsonl').read_text().splitlines()):
            if maps and r['map'] not in maps:
                continue
            log = D / tag / f"{r['map']}-{r['side']}" / 'me.log'
            deaths, last = [], (0, 0)
            for line in log.read_text(errors='replace').splitlines():
                q = line.split()
                if not q:
                    continue
                if q[0] == 'Q' and len(q) == 4:
                    last = (int(q[1]), int(q[2]))
                elif q[0] == 'P' and len(q) == 6 and q[1].isdigit() and int(q[1]) >= last[0]:  # P round rank gems focus hp
                    last = (int(q[1]), int(q[3]))
                elif q[0] == 'X' and len(q) == 14:
                    d = dict(round=int(q[1]), gems=int(q[2]), hp=int(q[3]), hp0=int(q[4]), rounds=int(q[5]), mode=q[6],
                             mode0=q[7], near=int(q[8]), closest=int(q[9]), stun=int(q[10]), kinds=int(q[11], 16),
                             us=int(q[12]), them=int(q[13]))
                    deaths.append(d)
                    if d['round'] >= last[0]:
                        last = (d['round'], 0)
            r['win'] = r['winner'] not in (None, o)
            r['margin'] = r.get('me_gems', 0) - r.get('op_gems', 0)
            r['deaths'] = deaths
            r['end_bag'] = last[1]
            r['opp'] = o
            out[(o, r['map'], r['side'])] = r
    return out


def bag_stats(gs):
    n = len(gs)
    loss = [g for g in gs if not g['win']]
    lost = sum(d['gems'] for g in gs for d in g['deaths'])
    return dict(n=n, wins=n - len(loss), deaths=sum(len(g['deaths']) for g in gs) / n, lost=lost / n,
                big=sum(d['gems'] >= 100 for g in gs for d in g['deaths']),
                loss_deaths=sum(len(g['deaths']) for g in loss) / max(1, len(loss)),
                loss_lost=sum(d['gems'] for g in loss for d in g['deaths']) / max(1, len(loss)),
                loss_end=sum(g['end_bag'] for g in loss) / max(1, len(loss)),
                end=sum(g['end_bag'] for g in gs) / n)


def diag(bot, opps):
    gs = games(bot, opps)
    s = bag_stats(list(gs.values()))
    print(f"{bot}: {s['n']} games, {s['wins']} wins; Prism deaths {s['deaths']:.2f} per game, gems lost {s['lost']:.0f} per game, "
          f"deaths with >= 100 gems {s['big']}; in losses: deaths {s['loss_deaths']:.2f}, lost {s['loss_lost']:.0f}, bag at the end {s['loss_end']:.0f}")
    ds = [(k, d) for k, g in gs.items() for d in g['deaths']]
    big = [(k, d) for k, d in ds if d['gems'] >= 100]
    for name, sel in (('all deaths', ds), ('deaths with >= 100 gems', big)):
        if not sel:
            continue
        dd = [d for _, d in sel]
        print(f"\n{name}: {len(dd)}")
        print(f"  round: median {st.median(d['round'] for d in dd):.0f}; <600 {sum(d['round'] < 600 for d in dd)}, "
              f"600-1199 {sum(600 <= d['round'] < 1200 for d in dd)}, 1200-1699 {sum(1200 <= d['round'] < 1700 for d in dd)}, >=1700 {sum(d['round'] >= 1700 for d in dd)}")
        print(f"  bag: median {st.median(d['gems'] for d in dd):.0f}, total {sum(d['gems'] for d in dd)}")
        print(f"  health when the contact began: median {st.median(d['hp0'] for d in dd):.0f}; contact length median {st.median(d['rounds'] for d in dd):.0f} rounds, "
              f"<= 3 rounds {sum(d['rounds'] <= 3 for d in dd)}")
        print(f"  stunned in the last 5 turns: {sum(d['stun'] for d in dd)}; enemies within 8 at the last turn: median {st.median(d['near'] for d in dd):.0f}, "
              f">= 2: {sum(d['near'] >= 2 for d in dd)}; trailing on the score: {sum(d['us'] < d['them'] for d in dd)}")
        print('  mode at the contact start:', dict(collections.Counter(d['mode0'] for d in dd).most_common(8)))
        print('  mode at the last turn:', dict(collections.Counter(d['mode'] for d in dd).most_common(8)))
        kc = collections.Counter(KINDS[i] for d in dd for i in range(13) if d['kinds'] >> i & 1)
        print('  killers seen within 8 (games):', dict(kc.most_common()))
        print('  by opponent:', dict(collections.Counter(k[0] for k, _ in sel)))
        print('  by map:', dict(collections.Counter(k[1] for k, _ in sel).most_common(12)))


def cmp(new, old, opps, maps=None):
    a, b = games(new, opps, maps), games(old, opps, maps)
    keys = sorted(set(a) & set(b))
    sa, sb = bag_stats([a[k] for k in keys]), bag_stats([b[k] for k in keys])
    print(f'{new} vs {old}: {len(keys)} paired games')
    for lab, key, fmt in (('wins', 'wins', '{:.0f}'), ('Prism deaths / game', 'deaths', '{:.2f}'), ('gems lost by Prism / game', 'lost', '{:.0f}'),
                          ('deaths with >= 100 gems', 'big', '{:.0f}'), ('losses: Prism deaths / game', 'loss_deaths', '{:.2f}'),
                          ('losses: gems lost / game', 'loss_lost', '{:.0f}'), ('losses: bag at the end', 'loss_end', '{:.0f}'),
                          ('bag at the end (all)', 'end', '{:.0f}')):
        print(f'  {lab:32} {fmt.format(sb[key]):>7} -> {fmt.format(sa[key]):>7}')
    better = sum(a[k]['margin'] > b[k]['margin'] for k in keys)
    worse = sum(a[k]['margin'] < b[k]['margin'] for k in keys)
    n = better + worse
    p = 0.5 * math.erfc(((better - n / 2) / math.sqrt(n / 4)) / math.sqrt(2)) if n else 1
    ma, mb = sum(a[k]['margin'] for k in keys), sum(b[k]['margin'] for k in keys)
    ga, gb = sum(a[k].get('me_gems', 0) for k in keys), sum(b[k].get('me_gems', 0) for k in keys)
    print(f'  margin better {better} worse {worse} (one-sided p = {p:.3f}); mean margin {mb / len(keys):+.0f} -> {ma / len(keys):+.0f}; '
          f'gems {gb} -> {ga} ({100 * (ga / gb - 1):+.1f} %)')
    pm = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0])
    for k in keys:
        v = pm[k[1]]
        v[0] += b[k]['win']; v[1] += a[k]['win']; v[2] += a[k]['margin'] > b[k]['margin']; v[3] += a[k]['margin'] < b[k]['margin']
        v[4] += sum(d['gems'] for d in b[k]['deaths']); v[5] += sum(d['gems'] for d in a[k]['deaths'])
    if '--per-map' in sys.argv:
        print('  per map: wins old -> new | margin better/worse | gems lost by Prism old -> new')
        for m, v in sorted(pm.items(), key=lambda x: (x[1][1] - x[1][0], x[1][2] - x[1][3])):
            print(f'    {m:22} {v[0]} -> {v[1]} | {v[2]}/{v[3]} | {v[4]:5} -> {v[5]:5}')


if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    maps = None
    if '--maps' in sys.argv:
        maps = set(sys.argv[sys.argv.index('--maps') + 1].split(','))
        args = [x for x in args if x != sys.argv[sys.argv.index('--maps') + 1]]
    if args[0] == 'diag':
        diag(args[1], args[2].split(',') if len(args) > 2 else OPPS)
    else:
        cmp(args[1], args[2], args[3].split(',') if len(args) > 3 else OPPS, maps)
