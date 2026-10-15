#!/usr/bin/env python3
"""Fetch public results of match groups, download replays and print a table.

Usage: python3 scripts/server_results.py GROUP_ID [...] [--team "Hidden Wolves ESILV"] [--download]
Replays go to replays/server/<group>/<map>-<match>.zip (gitignored).
"""
import argparse, json, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = 'https://2026a.battlecode.co.uk/api/v1'
NAMES = ['ryth', 'vesper', 'vendetta', 'C&I', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi']
MAPS = {}


def get(path):
    with urllib.request.urlopen(API + path, timeout=30) as r:
        return json.loads(r.read())


def map_names():
    if not MAPS:
        # Map ids are stable; names come from any finished group's match listing.
        known = {'3bf50c50': 'collision', '8b48383d': 'corners', 'bb12893c': 'elkring', '4705f2c8': 'expanse',
                 '49a6f0b9': 'interlock', 'df106d8d': 'lanes', '3991a8b3': 'monolith', '81824dd7': 'packs', '25d81311': 'rows'}
        MAPS.update(known)
    return MAPS


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('groups', nargs='+')
    ap.add_argument('--team', default='Hidden Wolves ESILV')
    ap.add_argument('--download', action='store_true')
    a = ap.parse_args()
    names = map_names()
    total = [0, 0]
    rows = []
    for gid in a.groups:
        d = get(f'/match-groups/{gid}')
        g = d['group']
        sides = g['sides']
        me = 0 if sides[0]['teamName'] == a.team else 1
        opp = sides[1 - me]['teamName']
        if g['status'] != 'finished':
            print(f'{opp:28s} {gid[:8]} status={g["status"]}')
            continue
        for m in d['matches']:
            st = m.get('statistics')
            mp = names.get(m['mapId'][:8], m['mapId'][:8])
            if not st:
                print(f'{opp:28s} {mp:10s} no statistics ({m["status"]})')
                continue
            t = st['teams']
            win = st['outcome'] == ('teamA' if me == 0 else 'teamB')
            total[0 if win else 1] += 1
            mine, theirs = t[me], t[1 - me]
            champs = st['champions']
            deaths = sum(c['deaths'] for c in champs if c['team'] == me)
            kills = sum(c['kills'] for c in champs if c['team'] == me)
            rows.append((opp, mp, win, mine['submittedGems'], theirs['submittedGems'], st['round'], deaths, kills,
                         '+'.join(NAMES[p] for p in mine['draftPicks']), '+'.join(NAMES[p] for p in theirs['draftPicks']), m['id']))
            if a.download:
                out = ROOT / 'replays' / 'server' / gid
                out.mkdir(parents=True, exist_ok=True)
                f = out / f'{mp}-{m["id"][:8]}-{"A" if me == 0 else "B"}.zip'
                if not f.exists():
                    with urllib.request.urlopen(f'{API}/matches/{m["id"]}/bundle', timeout=60) as r:
                        f.write_bytes(r.read())
    for r in sorted(rows):
        print(f'{r[0]:28s} {r[1]:10s} {"WIN " if r[2] else "loss"} {r[3]:5d}:{r[4]:<5d} r{r[5]:<4d} d{r[6]} k{r[7]}  {r[8]}  vs  {r[9]}')
    print(f'total wins {total[0]}/{sum(total)}')


if __name__ == '__main__':
    main()
