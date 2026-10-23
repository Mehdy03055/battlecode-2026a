#!/usr/bin/env python3
"""Ranked games of the strong teams on some maps (e.g. maps new to the pool), ready for experts.py: the meta file and the
browser script that downloads their official summaries.

  python3 scripts/sprint2/map_games.py --maps 00gemfight 00gem_fields --since 2026-10-21T15:00:00Z \
      [--min-rating 1800] [--max 300] [--out docs/sprint2/data/experts]

Lists the finished ranked groups since --since (public API, newest first), keeps the games on --maps where the winner
was rated >= --min-rating before the group, and writes OUT/meta-newmaps.json (format of meta-top.json) and
OUT/download-newmaps.js (paste in the browser console, signed in; saves summaries-newmaps*.bin in Downloads).
"""
import argparse
import json
import sys
import time
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts' / 'meta'))
sys.path.insert(0, str(ROOT / 'scripts' / 'sprint2'))
from meta import CONSOLE_JS  # noqa: E402
from our_summaries import get  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--maps', nargs='+', required=True)
    ap.add_argument('--since', required=True)
    ap.add_argument('--min-rating', type=float, default=1800)
    ap.add_argument('--max', type=int, default=300)
    ap.add_argument('--out', default=str(ROOT / 'docs' / 'sprint2' / 'data' / 'experts'))
    a = ap.parse_args()
    meta, cursor, pages, seen = [], None, 0, 0
    while len(meta) < a.max:
        d = get('/match-groups?scope=all&status=finished&kind=ranked' + ('&before=' + urllib.parse.quote(cursor) if cursor else ''))
        pages += 1
        stop = False
        for g in d['groups']:
            if g['createdAt'] < a.since:
                stop = True
                break
            rating = {s['teamId']: s.get('ratingBefore') or 0 for s in g['sides']}
            if max(rating.values()) < a.min_rating:
                continue
            seen += 1
            for m in get(f'/match-groups/{g["id"]}')['matches']:
                if m['map'] not in a.maps or m.get('status') != 'finished' or len(m.get('sides') or []) != 2:
                    continue
                win = [s for s in m['sides'] if s.get('result') == 'win']
                if not win or rating.get(win[0]['teamId'], 0) < a.min_rating:
                    continue
                meta.append(dict(id=m['id'], map=m['map'], group=g['id'], at=m.get('createdAt'), rounds=m.get('rounds'),
                                 end=m.get('endReason'), ours=False,
                                 sides=[dict(side=s['side'], team=s['teamName'], teamId=s['teamId'], rating=rating.get(s['teamId']),
                                             result=s.get('result'), score=s.get('score'), draft=s.get('draft')) for s in m['sides']]))
        if stop or not d.get('more') or not d['groups']:
            break
        cursor = d['next']
    out = Path(a.out)
    (out / 'meta-newmaps.json').write_text(json.dumps(meta), encoding='utf-8')
    js = (CONSOLE_JS.replace('__IDS__', json.dumps([m['id'] for m in meta])).replace('__OUT__', 'summaries-newmaps.bin')
          .replace('__STEM__', 'summaries-newmaps').replace('__DATE__', time.strftime('%Y%m%d-%H%M')))
    (out / 'download-newmaps.js').write_text(js, encoding='utf-8')
    per = {}
    for m in meta:
        per[m['map']] = per.get(m['map'], 0) + 1
    print(f'{pages} pages, {seen} groups with a team >= {a.min_rating:.0f}; {len(meta)} games won by such a team: {per}')


if __name__ == '__main__':
    main()
