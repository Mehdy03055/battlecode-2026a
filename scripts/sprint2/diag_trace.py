#!/usr/bin/env python3
"""Where our champions spend their time, from the T lines of bots/tune-dbg-trace in replays (team-a.stdout).

  python3 scripts/sprint2/diag_trace.py DIR [--team a]

Replays DIR/<map>__<opp>.repl26a (our bot as team A, or --team b) or DIR/<map>__<opp>__<a|b>.repl26a (our side in the
name, as written by unranked_replays.py split). Trace: T round rank mode target gems x y enemies (tune-dbg-trace, every
round) or Q round rank mode target x y enemies (candidate, on change; enemies are then only known at the change).
Per map:
  - share of champion-rounds by mode;
  - target changes per 100 champion-rounds, split into
      normal changes: since the previous target change the champion captured, tributed, deposited, recalled, healed,
                      retreated, died or fought (mode capture/tribute/deposit/recall/heal/retreat/dead/fight/flee/fallback);
      half-turns:     none of these in between (the champion dropped a target it was walking to or attacking);
      ping-pongs:     half-turns back to a target left less than 30 rounds before;
  - assist calls answered (episodes of mode assist): useful when an enemy is seen or the champion fights during the episode
    or the 5 rounds after it, stale otherwise.
"""
import argparse
import collections
import glob
import zipfile

EVENT = {'capture', 'tribute', 'deposit', 'recall', 'heal', 'retreat', 'dead', 'fight', 'flee', 'fallback'}
FIGHT = {'fight', 'flee', 'fallback', 'support'}


def lines_of(path, team):
    """Per-round (round, rank, mode, target, enemies) records: from the T lines of tune-dbg-trace, or expanded from the
    compact Q lines of the candidate (one line when the mode or the target changes; held until the next one)."""
    txt = zipfile.ZipFile(path).read(f'team-{team}.stdout').decode(errors='replace').replace('\x00', '')
    t_lines, q_lines = [], []
    for l in txt.splitlines():
        p = l.split()
        if p and p[0] == 'T' and len(p) >= 6:
            t_lines.append((int(p[1]), int(p[2]), p[3], int(p[4]), int(p[8]) if len(p) >= 9 else 0))
        elif p and p[0] == 'Q' and len(p) >= 8:
            q_lines.append((int(p[1]), int(p[2]), p[3], int(p[4]), int(p[7])))
    if t_lines:
        yield from t_lines
        return
    last = max((r for r, *_ in q_lines), default=0)
    by = {}
    for q in q_lines:
        by.setdefault(q[1], []).append(q)
    for k, L in by.items():
        for (r, _, mode, t, en), nxt in zip(L, L[1:] + [(last + 1,)]):
            for rr in range(r, nxt[0]):
                yield rr, k, mode, t, en if rr == r else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('dir')
    ap.add_argument('--team', default='a')
    a = ap.parse_args()
    modes = collections.defaultdict(collections.Counter)
    stats = collections.defaultdict(collections.Counter)
    for f in sorted(glob.glob(a.dir + '/*.repl26a')):
        parts = f.split('/')[-1][:-len('.repl26a')].split('__')
        mp = parts[0]
        team = parts[2] if len(parts) >= 3 and parts[2] in ('a', 'b') else a.team  # our side, from unranked_replays.py split
        by = collections.defaultdict(list)
        for r, k, mode, t, en in lines_of(f, team):
            by[k].append((r, mode, t, en))
        stats[mp]['games'] += 1
        for k, L in by.items():
            prev, event, left = None, False, {}
            for i, (r, mode, t, en) in enumerate(L):
                modes[mp][mode] += 1
                stats[mp]['rounds'] += 1
                if mode in EVENT:
                    event = True
                if t >= 0:
                    if prev is not None and t != prev:
                        if event:
                            stats[mp]['normal'] += 1
                        else:
                            stats[mp]['halfturn'] += 1
                            if t in left and r - left[t] < 30:
                                stats[mp]['pingpong'] += 1
                        left[prev] = r
                        event = False
                    prev = t
            # assist episodes
            i = 0
            while i < len(L):
                if L[i][1] != 'assist':
                    i += 1
                    continue
                j = i
                while j < len(L) and L[j][1] == 'assist':
                    j += 1
                window = L[i:min(len(L), j + 5)]
                useful = any(en > 0 or m in FIGHT for _, m, _, en in window)
                stats[mp]['assist_useful' if useful else 'assist_stale'] += 1
                stats[mp]['assist_rounds_useful' if useful else 'assist_rounds_stale'] += j - i
                i = j
    allm = sorted({m for c in modes.values() for m in c}, key=lambda m: -sum(c[m] for c in modes.values()))[:12]
    print(f"{'map':12} " + ' '.join(f'{m[:8]:>8}' for m in allm))
    for mp, c in modes.items():
        n = sum(c.values())
        print(f"{mp:12} " + ' '.join(f'{100 * c[m] / n:7.0f}%' for m in allm))
    print(f"\n{'map':12} {'games':>5} {'changes/100r':>12} {'normal':>7} {'halfturn':>9} {'pingpong':>9} {'per champ/game: halfturns':>26} "
          f"{'assist useful':>14} {'stale':>6} {'stale rounds %':>15}")
    for mp, s in stats.items():
        ch = s['normal'] + s['halfturn']
        champ_games = s['rounds'] / 1000 if s['rounds'] else 1
        print(f"{mp:12} {s['games']:5} {100 * ch / max(1, s['rounds']):12.1f} {s['normal']:7} {s['halfturn']:9} {s['pingpong']:9} "
              f"{s['halfturn'] / max(1, s['games']) / 5:26.1f} {s['assist_useful']:14} {s['assist_stale']:6} "
              f"{100 * s['assist_rounds_stale'] / max(1, s['rounds']):15.1f}")


if __name__ == '__main__':
    main()
