#!/usr/bin/env python3
"""Per capture: transit (previous kill end -> first hit on the group) and kill time
(first hit -> capture-5), for one team in decoded matches.

Usage: python3 scripts/topdb_killtime.py FILE_OR_GLOB... (--team-name NAME | --side 0) [--map rows]
"""
import argparse, glob, json, statistics, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from topdb_analyze import MapInfo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='+')
    ap.add_argument('--team-name')
    ap.add_argument('--side', type=int)
    ap.add_argument('--map', required=True)
    ap.add_argument('--until', type=int, default=350)
    a = ap.parse_args()
    mi = MapInfo(a.map)
    cat = {}
    if a.team_name:
        for line in (ROOT / 'work/topdb/catalog.jsonl').read_text().splitlines():
            r = json.loads(line)
            cat[r['match']] = r
    kills, transits, gaps = [], [], []
    for pat in a.files:
        for f in glob.glob(pat):
            d = json.load(open(f))
            if a.team_name:
                r = cat.get(Path(f).stem)
                if not r or r['map'] != a.map or a.team_name not in (r['teamA'], r['teamB']):
                    continue
                side = 0 if r['teamA'] == a.team_name else 1
            else:
                side = a.side
            champs = {c['id']: c for c in d['champs']}
            camp_group = {cid: mi.tile_group[(x, y)] for cid, t, x, y, hp in d['camps'] if (x, y) in mi.tile_group}
            hits = {}
            for rnd, actor, kind, fx, fy, tx, ty, slot, tk, tid in d['acts']:
                if actor in champs and champs[actor]['team'] == side and kind in (5, 6) and tk == 2 and tid in camp_group:
                    hits.setdefault(camp_group[tid], []).append(rnd)
            caps = [(rnd, g) for rnd, team, g in d['caps'] if team == side and rnd <= a.until]
            last_cap = {}
            prev_end = None
            for rnd, g in caps:
                start = min((h for h in hits.get(g, []) if h > last_cap.get(g, -1) and h <= rnd), default=None)
                end = rnd - 5
                if start is not None:
                    kills.append(end - start)
                    if prev_end is not None and start >= prev_end:
                        transits.append(start - prev_end)
                if prev_end is not None:
                    gaps.append(rnd - (prev_end + 5))
                prev_end = end
                last_cap[g] = rnd
    if kills:
        print(f"captures {len(kills)}  kill time median {statistics.median(kills)} mean {statistics.mean(kills):.1f}  "
              f"transit median {statistics.median(transits) if transits else '-'}  capture gap median {statistics.median(gaps) if gaps else '-'}")


if __name__ == '__main__':
    main()
