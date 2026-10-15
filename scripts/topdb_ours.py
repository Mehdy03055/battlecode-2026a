#!/usr/bin/env python3
"""Why do we lose against the top? For every decoded match of ours vs a top team:
pace (gems submitted by r100/200/300) of both sides, deaths and gems lost in
deaths, captures, and camps the opponent took while we were hitting them.

Usage: python3 scripts/topdb_ours.py [--since 2026-10-15T00:00] [--map rows]
"""
import argparse, collections, json, statistics, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from topdb_analyze import MapInfo
US = 'Hidden Wolves ESILV'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--since', default='2026-10-14T00:00')
    ap.add_argument('--map')
    a = ap.parse_args()
    per = collections.defaultdict(list)
    for line in (ROOT / 'work/topdb/catalog.jsonl').read_text().splitlines():
        r = json.loads(line)
        if US not in (r['teamA'], r['teamB']) or r['created'] < a.since or (a.map and r['map'] != a.map):
            continue
        f = ROOT / 'work/topdb/decoded' / f"{r['match']}.json"
        if not f.exists():
            continue
        d = json.loads(f.read_text())
        mi = MapInfo(r['map'])
        side = 0 if r['teamA'] == US else 1
        opp = r['teamB'] if side == 0 else r['teamA']
        champs = {c['id']: c for c in d['champs']}
        camp_group = {cid: mi.tile_group[(x, y)] for cid, t, x, y, hp in d['camps'] if (x, y) in mi.tile_group}
        s = {}
        for t, key in ((side, 'us'), (1 - side, 'op')):
            s[key + '_r200'] = sum(x for rnd, tt, ac, x in d['deps'] if tt == t and rnd <= 200)
            s[key + '_r300'] = sum(x for rnd, tt, ac, x in d['deps'] if tt == t and rnd <= 300)
            s[key + '_final'] = d['submitted'][t]
            s[key + '_caps'] = sum(1 for rnd, tt, g in d['caps'] if tt == t)
            dd = [(rnd, lost) for rnd, cid, lost, k, kind in d['deaths'] if cid in champs and champs[cid]['team'] == t]
            s[key + '_deaths'] = len(dd)
            s[key + '_lost'] = sum(l for _, l in dd)
        # steals: opponent captures a group we hit in the 15 rounds before
        hits = collections.defaultdict(list)
        for rnd, actor, kind, fx, fy, tx, ty, slot, tk, tid in d['acts']:
            if actor in champs and kind in (5, 6) and tk == 2 and tid in camp_group:
                hits[(champs[actor]['team'], camp_group[tid])].append(rnd)
        st = [0, 0]
        for rnd, tt, g in d['caps']:
            other = 1 - tt
            if any(rnd - 20 <= h <= rnd for h in hits.get((other, g), [])):
                st[0 if tt != side else 1] += 1  # st[0]: they stole from us, st[1]: we stole
        s['stolen_from_us'], s['we_stole'] = st
        s['win'] = (r['winner'] == 'A') == (side == 0)
        s['rounds'] = d['final_round']
        per[(r['map'], opp)].append(s)
        per[('ALL', 'ALL')].append(s)
        per[(r['map'], 'ALL')].append(s)
    keys = ['us_r200', 'op_r200', 'us_r300', 'op_r300', 'us_final', 'op_final', 'us_caps', 'op_caps', 'us_deaths', 'op_deaths', 'us_lost', 'op_lost', 'stolen_from_us', 'we_stole', 'rounds']
    print(f"{'map':10s} {'opp':14s} {'n':>3s} {'win':>4s} " + ' '.join(f'{k[:10]:>10s}' for k in keys))
    for (mp, opp), v in sorted(per.items(), key=lambda kv: (kv[0][0] != 'ALL', kv[0][0], kv[0][1] != 'ALL', kv[0][1])):
        if opp != 'ALL' and len(v) < 4:
            continue
        print(f"{mp:10s} {opp[:14]:14s} {len(v):3d} {sum(x['win'] for x in v):4d} " + ' '.join(f"{statistics.mean(x[k] for x in v):10.1f}" for k in keys))


if __name__ == '__main__':
    main()
