#!/usr/bin/env python3
"""Functioning check of a candidate on local games (tune-gems, 21/10): per map, from scripts/gauntlet.py runs.

  python3 scripts/sprint2/gems_check.py work/gauntlet/gems-v1 [work/gauntlet/gems-ref ...]

Per run and map (our bot = the side in the file name): fiche line (F name squad cycle matched/listed dep), bot errors,
bot faults and fuel exhaustion, stall lines, captures and gems collected, share of the collected gems from groups with
a gem cluster or an elk (G/K) and from gem-cluster-only groups, gems collected before round 600, deaths and deaths by a
camp next to an elk group, share of champion-rounds whose target is a G/K group (Q trace), rounds where two champions or
more target the same elk group (pairs); camp deaths, recalls started / cut / cut with an awake camp in reach (R trace of
tune-gems2), first elk-group capture (mean round, 2000 when none) and elk-group captures before round 300. Local games: the functioning is checked here, the server decides on the value.
"""
import collections
import glob
import json
import os
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts' / 'sprint2'))
sys.path.insert(0, str(ROOT / 'scripts' / 'meta'))
from experts import load_dump  # noqa: E402
import diag_trace  # noqa: E402

DUMPS = {}


def dump(mp):
    if mp not in DUMPS:
        DUMPS[mp] = load_dump(ROOT / 'docs' / 'maps' / 'v100' / f'{mp}.txt')
    return DUMPS[mp]


def game(stats_path):
    opp, mp, _, side = os.path.basename(stats_path)[:-5].split('__')
    me = 'team' + side
    s = json.load(open(stats_path))
    d = dump(mp)
    kinds = {g: v['kinds'] for g, v in d['groups'].items()}
    gk = {g for g, k in kinds.items() if 'G' in k or 'K' in k}
    pure = {g for g, k in kinds.items() if 'G' in k and not any(c in k for c in 'WKLM')}
    elk = {g for g, k in kinds.items() if 'K' in k}
    r = collections.Counter(games=1)
    first_elk = None
    for e in s['events']:
        if e['owner'].get('team') != me and e['owner'].get('team') is not None:
            continue
        if e['owner'].get('team') is None and e['owner'] != me:
            continue
        for x in e['entries']:
            rnd = x['timestamp']['round']
            if e['kind'] == 'gemCollection':
                g, v = x['target'].get('id'), int(x['value'])
                r['caps'] += 1
                r['gems'] += v
                r['gems_gk'] += v if g in gk else 0
                r['gems_pure'] += v if g in pure else 0
                r['gems600'] += v if rnd < 600 else 0
                if g in elk:
                    r['elk300'] += rnd < 300
                    first_elk = rnd if first_elk is None else min(first_elk, rnd)
            elif e['kind'] == 'death':
                r['deaths'] += 1
                if x.get('context') == 'camp':
                    r['camp_deaths'] += 1
                    if any(abs(d['groups'][g]['center'][0] - x['x']) <= 5 and abs(d['groups'][g]['center'][1] - x['y']) <= 5 for g in elk):
                        r['elk_deaths'] += 1
            elif e['kind'] in ('botFault', 'fuelExhausted'):
                r[e['kind']] += 1
    rp = stats_path.replace('/stats/', '/replays/').replace('.json', '.repl26a')
    txt = zipfile.ZipFile(rp).read(f'team-{side.lower()}.stdout').decode(errors='replace').replace('\x00', '')
    fiche = next((l for l in txt.splitlines() if l.startswith('F ')), 'F ?')
    r['errors'] = txt.count('bot error')
    r['first_elk'] = first_elk if first_elk is not None else 2000
    for l in txt.splitlines():
        q = l.split()
        if q and q[0] == 'R' and len(q) >= 4:
            r['r_' + q[3]] += 1
            if q[3] == 'cut' and len(q) >= 9 and int(q[7]) > 0:
                r['r_cut_camp'] += 1
    r['stall'] = txt.count('STALL')
    per_round = collections.defaultdict(collections.Counter)
    for rnd, k, mode, t, en in diag_trace.lines_of(rp, side.lower()):
        r['rounds'] += 1
        if t >= 0:
            r['t_rounds'] += 1
            r['t_gk'] += t in gk
            if t in elk:
                per_round[rnd][t] += 1
    r['pair_rounds'] = sum(1 for c in per_round.values() if any(v >= 2 for v in c.values()))
    return mp, fiche, r


def main():
    for run in sys.argv[1:]:
        by = collections.defaultdict(collections.Counter)
        fiches = {}
        for f in sorted(glob.glob(run + '/stats/*.json')):
            mp, fiche, r = game(f)
            by[mp].update(r)
            fiches[mp] = fiche
        print(f'== {run}')
        print(f"{'map':22} {'fiche':44} {'n':>2} {'err':>3} {'flt':>3} {'fuel':>4} {'stall':>5} {'caps':>5} {'gems':>5} "
              f"{'G/K%':>5} {'pureG%':>6} {'g600':>5} {'death':>5} {'elkD':>4} {'tgtGK%':>6} {'pairR':>5} "
              f"{'campD':>5} {'recall':>6} {'cut':>4} {'cutC':>4} {'1stK':>5} {'K<300':>5}")
        tot = collections.Counter()
        for mp, r in sorted(by.items()):
            n = r['games']
            tot.update(r)
            print(f"{mp:22} {fiches[mp][:44]:44} {n:2} {r['errors']:3} {r['botFault']:3} {r['fuelExhausted']:4} {r['stall'] / n:5.0f} "
                  f"{r['caps'] / n:5.0f} {r['gems'] / n:5.0f} {100 * r['gems_gk'] / max(1, r['gems']):5.0f} "
                  f"{100 * r['gems_pure'] / max(1, r['gems']):6.0f} {r['gems600'] / n:5.0f} {r['deaths'] / n:5.1f} {r['elk_deaths'] / n:4.1f} "
                  f"{100 * r['t_gk'] / max(1, r['t_rounds']):6.0f} {r['pair_rounds'] / n:5.0f} "
                  f"{r['camp_deaths'] / n:5.1f} {r['r_start'] / n:6.1f} {r['r_cut'] / n:4.1f} {r['r_cut_camp'] / n:4.1f} "
                  f"{r['first_elk'] / n:5.0f} {r['elk300'] / n:5.1f}")
        n = tot['games']
        print(f"{'ALL':22} {'':44} {n:2} {tot['errors']:3} {tot['botFault']:3} {tot['fuelExhausted']:4} {tot['stall'] / n:5.0f} "
              f"{tot['caps'] / n:5.0f} {tot['gems'] / n:5.0f} {100 * tot['gems_gk'] / max(1, tot['gems']):5.0f} "
              f"{100 * tot['gems_pure'] / max(1, tot['gems']):6.0f} {tot['gems600'] / n:5.0f} {tot['deaths'] / n:5.1f} "
              f"{tot['elk_deaths'] / n:4.1f} {100 * tot['t_gk'] / max(1, tot['t_rounds']):6.0f} {tot['pair_rounds'] / n:5.0f} "
              f"{tot['camp_deaths'] / n:5.1f} {tot['r_start'] / n:6.1f} {tot['r_cut'] / n:4.1f} {tot['r_cut_camp'] / n:4.1f} "
              f"{tot['first_elk'] / n:5.0f} {tot['elk300'] / n:5.1f}")


if __name__ == '__main__':
    main()
