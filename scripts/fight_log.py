#!/usr/bin/env python3
"""Champion-versus-champion damage from a timeline made by inspect_replay.mjs.

Usage: python3 scripts/fight_log.py TIMELINE.json [--from 0 --to 120] [--log]
Prints, per team, damage dealt by champion type split into basic attacks and
abilities, kills, the share of damage on the most-hit target type, and with
--log every hit in the window.
"""
import argparse, collections, json

CHAMP = ['ryth', 'vesper', 'vendetta', 'cassi', 'issac', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('timeline')
    ap.add_argument('--from', dest='start', type=int, default=0)
    ap.add_argument('--to', type=int, default=100000)
    ap.add_argument('--log', action='store_true')
    a = ap.parse_args()
    d = json.load(open(a.timeline))
    ev = [e for e in d.get('champion_damage', []) if a.start <= e['round'] <= a.to]
    for team in (0, 1):
        mine = [e for e in ev if e['actor_team'] == team]
        by = collections.defaultdict(lambda: [0.0, 0.0, 0])
        targets = collections.Counter()
        for e in mine:
            k = CHAMP[e['actor_type']]
            if e['slot'] is None:
                by[k][0] += e['damage']
            else:
                by[k][1] += e['damage']
            by[k][2] += e['died']
            targets[CHAMP[e['target_type']]] += e['damage']
        total = sum(v[0] + v[1] for v in by.values())
        print(f"team{team}: champion damage {total:.0f}, kills {sum(v[2] for v in by.values())}, hits {len(mine)}")
        for k, (b, s, kills) in sorted(by.items(), key=lambda x: -(x[1][0] + x[1][1])):
            print(f"   {k:8s} basic {b:6.0f}  spells {s:6.0f}  kills {kills}")
        print('   damage taken by type: ' + ' '.join(f"{t}:{v:.0f}" for t, v in targets.most_common()))
    if a.log:
        for e in ev:
            print(f"r{e['round']} t{e['actor_team']} {CHAMP[e['actor_type']]:8s}({e['actor_pos']['x']},{e['actor_pos']['y']}) -> "
                  f"{CHAMP[e['target_type']]:8s} {e['damage']:5.0f} ({e['before']:.0f}hp) {'slot' + str(e['slot']) if e['slot'] is not None else 'basic'}{' KILL' if e['died'] else ''}")


if __name__ == '__main__':
    main()
