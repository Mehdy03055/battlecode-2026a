#!/usr/bin/env python3
"""Our ranked games since a time, ready for experts.py: the meta file (teams, ratings, results) and the browser script
that downloads their official summaries (.camstat; the site needs a signed-in browser).

  python3 scripts/sprint2/our_summaries.py --since 2026-10-21T11:29:00Z --label "ranked v62" \
      [--exclude docs/sprint2/data/experts/meta-top.json ...] [--out docs/sprint2/data/experts]

Writes OUT/meta-ours-<label>.json (format of meta-top.json: id, map, ours, label, sides with team, rating, result,
score) and OUT/download-ours-<label>.js: paste it in the browser console on https://2026a.battlecode.co.uk while signed
in; it follows the download budget and saves summaries-ours-<label>*.bin in the Downloads folder. Then:
  python3 scripts/sprint2/experts.py "~/Downloads/summaries-*.bin" --meta docs/sprint2/data/experts/meta-top.json \
      docs/sprint2/data/experts/meta-unranked.json OUT/meta-ours-<label>.json
Games already listed in an --exclude meta file are left out. Public API only (no sign-in) for the list.
"""
import argparse
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts' / 'meta'))
from meta import CONSOLE_JS  # noqa: E402

API = 'https://2026a.battlecode.co.uk/api/v1'
US = '0de32b86-5bad-4f5a-be64-a729408f1f35'
US_NAME = 'ESILV - Hidden Wolves'


def get(path, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(API + path, headers={'Accept': 'application/json', 'User-Agent': 'hidden-wolves-sprint2'})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read())
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(1.5 * (k + 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--since', required=True)
    ap.add_argument('--until', default='9999')
    ap.add_argument('--label', default='ranked v62')
    ap.add_argument('--kind', default='ranked')
    ap.add_argument('--exclude', nargs='*', default=[])
    ap.add_argument('--out', default=str(ROOT / 'docs' / 'sprint2' / 'data' / 'experts'))
    a = ap.parse_args()
    skip = {m['id'] for f in a.exclude for m in json.load(open(f, encoding='utf-8'))}
    groups, cursor = [], None
    while True:
        d = get(f'/match-groups?scope=all&team={US}' + ('&before=' + urllib.parse.quote(cursor) if cursor else ''))
        stop = False
        for g in d['groups']:
            if g['createdAt'] < a.since:
                stop = True
                break
            if g['kind'] == a.kind and g['status'] == 'finished' and g['createdAt'] < a.until:
                groups.append(g)
        if stop or not d.get('more') or not d['groups']:
            break
        cursor = d['next']
    meta = []
    for g in groups:
        rating = {s['teamId']: s.get('ratingBefore') or 0 for s in g['sides']}
        for m in get(f'/match-groups/{g["id"]}')['matches']:
            if m.get('status') != 'finished' or len(m.get('sides') or []) != 2 or m['id'] in skip:
                continue
            meta.append(dict(id=m['id'], map=m['map'], ours=True, label=a.label, created=m.get('createdAt'),
                             sides=[dict(side=s['side'], team=US_NAME if s['teamId'] == US else s['teamName'],
                                         rating=round(rating.get(s['teamId'], 0)), result=s.get('result'), score=s.get('score'))
                                    for s in m['sides']]))
    slug = re.sub(r'[^a-z0-9]+', '-', a.label.lower()).strip('-')
    out = Path(a.out)
    (out / f'meta-ours-{slug}.json').write_text(json.dumps(meta), encoding='utf-8')
    stem = f'summaries-ours-{slug}'
    js = (CONSOLE_JS.replace('__IDS__', json.dumps([m['id'] for m in meta])).replace('__OUT__', stem + '.bin')
          .replace('__STEM__', stem).replace('__DATE__', time.strftime('%Y%m%d-%H%M')))
    (out / f'download-ours-{slug}.js').write_text(js, encoding='utf-8')
    maps = {}
    for m in meta:
        maps[m['map']] = maps.get(m['map'], 0) + 1
    wins = sum(1 for m in meta for s in m['sides'] if s['team'] == US_NAME and s['result'] == 'win')
    print(f'{len(groups)} groups, {len(meta)} games ({wins} won) since {a.since}, {len(skip)} excluded ids; '
          f'{len(maps)} maps: ' + ', '.join(f'{k} {v}' for k, v in sorted(maps.items())))
    print(f'wrote {out / f"meta-ours-{slug}.json"} and {out / f"download-ours-{slug}.js"}')


if __name__ == '__main__':
    main()
