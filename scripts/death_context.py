#!/usr/bin/env python3
"""For every death of TEAM's champions, show who was around a few rounds before.

Usage: python3 scripts/death_context.py TIMELINE.json [--team 0] [--before 3] [--radius 7]
Counts allies/enemies alive within RADIUS of the victim and their health, to tell
isolated pick-offs from lost group fights.
"""
import argparse, json

CHAMP = ['ryth', 'vesper', 'vendetta', 'cassi', 'issac', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('timeline')
    ap.add_argument('--team', type=int, default=0)
    ap.add_argument('--before', type=int, default=3)
    ap.add_argument('--radius', type=int, default=7)
    a = ap.parse_args()
    d = json.load(open(a.timeline))
    rounds = {r['round']: r for r in d['rounds'] if r['champions']}
    alive_prev = {}
    isolated = group = 0
    for rn in sorted(rounds):
        r = rounds[rn]
        for c in r['champions']:
            was = alive_prev.get(c['id'])
            if was and not c['alive'] and c['team'] == a.team:
                snap = rounds.get(rn - a.before) or r
                me = next(x for x in snap['champions'] if x['id'] == c['id'])
                if 'position' not in me:
                    continue
                p = me['position']
                near = [x for x in snap['champions'] if x['id'] != c['id'] and x.get('alive') and 'position' in x and
                        max(abs(x['position']['x'] - p['x']), abs(x['position']['y'] - p['y'])) <= a.radius]
                al = [x for x in near if x['team'] == a.team]
                en = [x for x in near if x['team'] != a.team]
                if len(al) + 1 < len(en):
                    isolated += 1
                else:
                    group += 1
                print(f"r{rn} {CHAMP[c['type']]} died at ({p['x']},{p['y']}) hp{int(me.get('health', 0))} gems{me['gems']} | "
                      f"allies {len(al)} [{' '.join(CHAMP[x['type']] + str(int(x['health'])) for x in al)}] | "
                      f"enemies {len(en)} [{' '.join(CHAMP[x['type']] + str(int(x['health'])) for x in en)}]")
        for c in r['champions']:
            alive_prev[c['id']] = c['alive']
    print(f'outnumbered deaths {isolated}, even/group deaths {group}')


if __name__ == '__main__':
    main()
