#!/usr/bin/env python3
"""Download the finished ranked match groups of the public API into the compact catalog read by catalog_report.py.

  python3 scripts/sprint2/fetch_catalog.py --since 2026-10-21T05:20:00Z [--min-rating 1450] [--out work/sprint2/catalog.json]
  python3 scripts/sprint2/fetch_catalog.py --since 2026-10-20T02:00:00Z --team 0de32b86-5bad-4f5a-be64-a729408f1f35 --out work/sprint2/ours-catalog.json

Same format as the browser export of 21/10 (work/sprint2/catalog-2026-10-21.json): all finished ranked groups since
--since are listed (25 per page, newest first); the details (five matches each) are fetched for the groups where both
teams are rated >= --min-rating, and for all of ours. Public API, no sign-in. Standard library only. The 21/10 browser
run took 9 minutes for 37 000 groups with 6 parallel requests; keep --workers at 6 or less.
"""
import argparse
import json
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

API = 'https://2026a.battlecode.co.uk/api/v1'
US = '0de32b86-5bad-4f5a-be64-a729408f1f35'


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
    ap.add_argument('--since', required=True, help='ISO time, e.g. 2026-10-21T05:20:00Z (first game of patch 1.0.2)')
    ap.add_argument('--min-rating', type=float, default=1450)
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--out', default='work/sprint2/catalog.json')
    ap.add_argument('--team', help='list only the groups of this team id (e.g. ours, to pool all patches cheaply)')
    a = ap.parse_args()
    groups, cursor, pages = [], None, 0
    while True:
        q = ('/match-groups?scope=all&status=finished&kind=ranked' + (f'&team={a.team}' if a.team else '')
             + ('&before=' + urllib.parse.quote(cursor) if cursor else ''))
        d = get(q)
        pages += 1
        stop = False
        for g in d['groups']:
            if g['createdAt'] < a.since:
                stop = True
                break
            groups.append(g)
        if pages % 100 == 0:
            print(f'{pages} pages, {len(groups)} groups, at {groups[-1]["createdAt"] if groups else "?"}', flush=True)
        if stop or not d.get('more') or not d['groups']:
            break
        cursor = d['next']
    todo = [g for g in groups if any(s['teamId'] == US for s in g['sides'])
            or min((s.get('ratingBefore') or 0) for s in g['sides']) >= a.min_rating]
    print(f'{len(groups)} groups since {a.since}, {len(todo)} details to fetch', flush=True)

    def one(g):
        try:
            return g, get(f'/match-groups/{g["id"]}')
        except Exception as e:
            print('detail failed', g['id'], e, flush=True)
            return g, None
    out = {'teams': [], 'teamNames': [], 'maps': [], 'patches': [], 'ends': [], 'groups': [], 'matches': []}
    idx = {k: {} for k in ('teams', 'maps', 'patches', 'ends')}

    def ix(kind, key, name=None):
        if key not in idx[kind]:
            idx[kind][key] = len(out[kind])
            out[kind].append(key)
            if kind == 'teams':
                out['teamNames'].append(name or '')
        return idx[kind][key]
    done = 0
    with ThreadPoolExecutor(a.workers) as ex:
        for g, d in ex.map(one, todo):
            done += 1
            if done % 1000 == 0:
                print(f'{done}/{len(todo)} details', flush=True)
            if not d:
                continue
            sa, sb = g['sides'][0], g['sides'][1]
            gi = len(out['groups'])
            out['groups'].append([g['id'], g['createdAt'], ix('teams', sa['teamId'], sa['teamName']), sa.get('ratingBefore'), sa.get('ratingAfter'),
                                  ix('teams', sb['teamId'], sb['teamName']), sb.get('ratingBefore'), sb.get('ratingAfter')])
            for m in d['matches']:
                if len(m.get('sides') or []) != 2:
                    continue
                A, B = (m['sides'][0], m['sides'][1]) if m['sides'][0]['side'] == 'a' else (m['sides'][1], m['sides'][0])
                out['matches'].append([gi, m['id'], ix('maps', m['map']), ix('patches', m.get('patchId') or ''), m.get('rounds'),
                                       ix('ends', m.get('endReason') or ''), m.get('createdAt'), 1 if m.get('summaryAvailable') else 0, m.get('status'),
                                       ix('teams', A['teamId'], A.get('teamName')), A.get('result'), A.get('score'), ','.join(A.get('draft') or []),
                                       ix('teams', B['teamId'], B.get('teamName')), B.get('result'), B.get('score'), ','.join(B.get('draft') or [])])
    with open(a.out, 'w', encoding='utf-8') as f:
        json.dump(out, f)
    print(f'{len(out["groups"])} groups, {len(out["matches"])} matches -> {a.out}')


if __name__ == '__main__':
    main()
