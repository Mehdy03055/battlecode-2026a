#!/usr/bin/env python3
"""PvP damage and kill balance over downloaded server replays of challenge groups.

Usage: python3 scripts/fight_stats.py GROUP_ID [...]
Requires scripts/server_results.py GROUP... --download first. Decodes each replay
with inspect_replay.mjs (cached in insp/), then prints per map: our damage dealt
to champions, damage taken, kills and deaths (bodies), and the gem score.
"""
import collections, glob, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def timeline(zip_path):
    out = zip_path.parent / 'insp'
    out.mkdir(exist_ok=True)
    stem = zip_path.stem
    found = [f for f in out.glob(f'*{stem}*.json')]
    if not found:
        subprocess.run(['node', str(ROOT / 'scripts/inspect_replay.mjs'), str(zip_path), '--out-dir', str(out)],
                       capture_output=True)
        found = [f for f in out.glob(f'*{stem}*.json')]
    return found[0] if found else None


def main():
    agg = collections.defaultdict(lambda: [0, 0.0, 0.0, 0, 0, 0, 0])
    for gid in sys.argv[1:]:
        for z in sorted((ROOT / 'replays' / 'server' / gid).glob('*.zip')):
            side = 0 if z.stem.endswith('-A') else 1
            f = timeline(z)
            if not f:
                continue
            d = json.load(open(f))
            if 'champion_damage' not in d:
                f.unlink()
                f = timeline(z)
                d = json.load(open(f))
            mp = z.stem.split('-')[0]
            dealt = sum(e['damage'] for e in d['champion_damage'] if e['actor_team'] == side)
            taken = sum(e['damage'] for e in d['champion_damage'] if e['actor_team'] != side)
            t = d['teams']
            a = agg[mp]
            a[0] += 1
            a[1] += dealt
            a[2] += taken
            a[3] += t[side]['deaths']
            a[4] += t[1 - side]['deaths']
            a[5] += t[side]['submitted_gems']
            a[6] += t[1 - side]['submitted_gems']
    tot = [0, 0.0, 0.0, 0, 0, 0, 0]
    for mp, a in sorted(agg.items()):
        n = a[0]
        print(f'{mp:10s} games {n:2d}  dmg dealt {a[1]/n:6.0f} taken {a[2]/n:6.0f} ratio {a[1]/max(a[2],1):4.2f}  '
              f'deaths {a[3]/n:4.1f} vs {a[4]/n:4.1f}  gems {a[5]/n:4.0f} vs {a[6]/n:4.0f}')
        tot = [x + y for x, y in zip(tot, a)]
    n = max(tot[0], 1)
    print(f'{"ALL":10s} games {tot[0]:2d}  dmg ratio {tot[1]/max(tot[2],1):4.2f}  deaths {tot[3]/n:4.1f} vs {tot[4]/n:4.1f}  gems {tot[5]/n:4.0f} vs {tot[6]/n:4.0f}')


if __name__ == '__main__':
    main()
