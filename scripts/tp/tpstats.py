#!/usr/bin/env python3
"""Teleport-crystal trace of tune-tp (P_TP_LOG) over runs of scripts/pf/run.py.

  python3 scripts/tp/tpstats.py TAG [TAG...] [--maps]
Per run: crystals bought (TB) and used (T) per game, channels that did not land (T without TA within 4 rounds: stun or
death), rounds saved (route distance - landing distance - 3, the measured cost: used on round r, the champion acts at
the landing on round r + 3), uses by mode, bot errors per game.
"""
import collections, sys
from pathlib import Path
D = Path(__file__).resolve().parents[2] / 'work' / 'pf'
args = [a for a in sys.argv[1:] if not a.startswith('--')]
per_map = '--maps' in sys.argv
for tag in args:
    games = 0; tb = tu = broken = saved = errors = 0
    modes = collections.Counter(); bym = collections.defaultdict(lambda: [0, 0, 0, 0])
    for f in sorted((D / tag).glob('*/me.log')):
        m = f.parent.name.rsplit('-', 1)[0]
        games += 1; bym[m][0] += 1
        pend = {}
        for l in f.read_text(errors='replace').splitlines():
            t = l.split()
            if not t: continue
            if 'bot error' in l: errors += 1
            if t[0] == 'TB': tb += 1; bym[m][1] += 1
            elif t[0] == 'T' and len(t) >= 11:
                tu += 1; bym[m][2] += 1; modes[t[3]] += 1
                s = int(t[9]) - int(t[10]) - 3; saved += s; bym[m][3] += s
                pend[t[2]] = int(t[1])
            elif t[0] == 'TA':
                pend.pop(t[2], None)
        broken += len(pend)
    n = max(games, 1)
    print(f'{tag}: {games} games | bought {tb / n:.2f} used {tu / n:.2f} per game | not landed {broken} | rounds saved {saved / n:.1f} per game'
          f' ({saved / max(tu, 1):.1f} per jump) | bot errors {errors / n:.2f} per game | modes {dict(modes)}')
    if per_map:
        for m, v in sorted(bym.items(), key=lambda x: -x[1][3]):
            if v[1] or v[2]:
                print(f'  {m:22} games {v[0]:3}  bought {v[1] / v[0]:5.2f}  used {v[2] / v[0]:5.2f}  saved {v[3] / v[0]:6.1f}')
