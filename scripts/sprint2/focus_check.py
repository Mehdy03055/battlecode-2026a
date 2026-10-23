#!/usr/bin/env python3
"""Functioning check of the shared focus target (tune-focus, E35) on scripts/gauntlet.py runs.

  python3 scripts/sprint2/focus_check.py work/gauntlet/RUN [work/gauntlet/RUN2 ...] [--maps 00elkring 00corners]

Per run (our side from the file name): wins, gems banked, kills and deaths against champions per 10 team fights (a team
fight: consecutive rounds where one of our champions has an enemy within 6 tiles, F lines of the fight trace, gaps of
3 rounds or less merged), share of our attacks and spells on champions that hit the shared target while one is set
(H lines), focus codes written (K) and cleared (C) per game, share of clears on squad maps that give the squad target
back (C value > 0), bot errors. Works on bots without the focus code (H, K, C then absent).
"""
import argparse
import collections
import glob
import json
import zipfile

SQUAD = {'00ambush', '00collision', '00contest', '00eight', '00elkring', '00interlock', '00packs', '00rushbait_v2',
         '00stampede', '00swirl'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('runs', nargs='+')
    ap.add_argument('--maps', nargs='*')
    a = ap.parse_args()
    for run in a.runs:
        t = collections.Counter()
        n = 0
        for f in sorted(glob.glob(run + '/stats/*.json')):
            mp = f.split('__')[1]
            if a.maps and mp not in a.maps:
                continue
            side = 'team' + f[-6]
            s = json.load(open(f))
            n += 1
            t['win'] += s['match']['outcome'] == side
            t['gems'] += int(s['teams'][0 if side == 'teamA' else 1]['submittedGems'])
            for e in s['events']:
                if e['owner'].get('team') != side:
                    continue
                if e['kind'] == 'death':
                    t['deaths_champ'] += sum(1 for x in e['entries'] if x.get('context') == 'champion')
                elif e['kind'] == 'kill':
                    t['kills'] += len(e['entries'])
            rp = f.replace('/stats/', '/replays/').replace('.json', '.repl26a')
            txt = zipfile.ZipFile(rp).read(f'team-{side[-1].lower()}.stdout').decode(errors='replace').replace('\x00', '')
            t['errors'] += txt.count('bot error')
            fight_rounds = set()
            for line in txt.splitlines():
                q = line.split()
                if not q:
                    continue
                if q[0] == 'F' and len(q) >= 3 and q[1].isdigit():
                    fight_rounds.add(int(q[1]))
                elif q[0] == 'H' and len(q) == 4:
                    t['hits'] += 1
                    t['hits_focus'] += q[3] == '1'
                elif q[0] == 'K' and len(q) == 4:
                    t['K'] += 1
                elif q[0] == 'C' and len(q) == 4:
                    t['C'] += 1
                    if mp in SQUAD:
                        t['C_squad'] += 1
                        t['C_squad_back'] += q[3] != '0'
            last = -99
            for r in sorted(fight_rounds):
                if r - last > 3:
                    t['fights'] += 1
                last = r
        if not n:
            continue
        per10 = lambda k: 10 * t[k] / max(1, t['fights'])
        print(f"{run}: {n} games, wins {t['win']}, gems banked {t['gems'] / n:.0f}/game, team fights {t['fights'] / n:.1f}/game, "
              f"per 10 fights: kills {per10('kills'):.2f}, deaths to champions {per10('deaths_champ'):.2f}; "
              f"hits on the shared target {100 * t['hits_focus'] / max(1, t['hits']):.0f}% of {t['hits']}; "
              f"codes written {t['K'] / n:.1f}/game, cleared {t['C'] / n:.1f}/game, squad maps: squad target given back "
              f"{t['C_squad_back']}/{t['C_squad']}; errors {t['errors']}")


if __name__ == '__main__':
    main()
