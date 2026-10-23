#!/usr/bin/env python3
"""Functioning check of the Prism carrier (tune-prism, E36) on scripts/gauntlet.py runs.

  python3 scripts/sprint2/prism_check.py work/gauntlet/RUN [work/gauntlet/REF ...]

Per run (our side from the file name): games with Prism drafted, Prism's largest bag (P trace lines, every 100 rounds,
and its gem loss at death), Prism's tributes (count, size, round), its deaths and gems lost against the other champions'
(per champion), the others' tribute sizes, gems banked, wins, bot errors.
"""
import collections
import glob
import json
import statistics as st
import sys
import zipfile


def main():
    for run in sys.argv[1:]:
        t = collections.Counter()
        bags, ptrib, otrib, ptrib_round = [], [], [], []
        n = 0
        for f in sorted(glob.glob(run + '/stats/*.json')):
            side = 'team' + f[-6]
            s = json.load(open(f))
            n += 1
            t['win'] += s['match']['outcome'] == side
            t['gems'] += int(s['teams'][0 if side == 'teamA' else 1]['submittedGems'])
            names = {c['id']: c['name'] for c in s['roster']['champions'] if c['team'] == side}
            prism = [i for i, nm in names.items() if nm == 'Prism']
            t['prism_games'] += bool(prism)
            t['champs'] += len(names)
            for e in s['events']:
                o = e['owner']
                if o.get('team') != side:
                    continue
                isp = o.get('id') in prism
                for x in e['entries']:
                    if e['kind'] == 'death':
                        t['p_deaths' if isp else 'o_deaths'] += 1
                    elif e['kind'] == 'gemLoss':
                        t['p_lost' if isp else 'o_lost'] += int(x['value'])
                        if isp:
                            bags.append(int(x['value']))
                    elif e['kind'] == 'gemSubmission':
                        (ptrib if isp else otrib).append(int(x['value']))
                        if isp:
                            ptrib_round.append(x['timestamp']['round'])
            rp = f.replace('/stats/', '/replays/').replace('.json', '.repl26a')
            txt = zipfile.ZipFile(rp).read(f'team-{side[-1].lower()}.stdout').decode(errors='replace').replace('\x00', '')
            t['errors'] += txt.count('bot error')
            best = 0
            for line in txt.splitlines():
                q = line.split()
                if q and q[0] == 'P' and len(q) == 6:
                    best = max(best, int(q[3]))
            if prism:
                bags.append(best)
                t['bag_max_sum'] += best
                t['bag100'] += best >= 100
                t['bag200'] += best >= 200
        pg = max(1, t['prism_games'])
        others = max(1, t['champs'] - t['prism_games'])
        print(f"{run}: {n} games, wins {t['win']}, gems banked {t['gems'] / n:.0f}/game, errors {t['errors']}")
        if t['prism_games']:
            print(f"  Prism drafted in {t['prism_games']} games; largest bag per game (P lines): mean {t['bag_max_sum'] / pg:.0f}, "
                  f">= 100 in {t['bag100']}, >= 200 in {t['bag200']}; tributes {len(ptrib)} "
                  f"(median {st.median(ptrib) if ptrib else 0:.0f} gems, median round {st.median(ptrib_round) if ptrib_round else 0:.0f})")
            print(f"  deaths per champion and game: Prism {t['p_deaths'] / pg:.1f}, the others {t['o_deaths'] / others:.1f}; "
                  f"gems lost at death per game: Prism {t['p_lost'] / pg:.0f}, the others {t['o_lost'] / n:.0f}")
        print(f"  others' tributes: {len(otrib) / n:.1f} per game, median {st.median(otrib) if otrib else 0:.0f} gems"
              f" (quartiles {sorted(otrib)[len(otrib) // 4] if otrib else 0}-{sorted(otrib)[3 * len(otrib) // 4] if otrib else 0})")


if __name__ == '__main__':
    main()
