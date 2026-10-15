#!/usr/bin/env python3
"""Build a database of public matches played between top-ladder teams.

Usage: python3 scripts/topdb_fetch.py [--top 12] [--since 2026-10-14T12:00] [--out work/topdb]

Writes OUT/catalog.jsonl (one line per match: group, map, teams, drafts, score,
winner) and downloads every replay bundle to OUT/replays/<match>.zip. Only the
public API is used; re-running skips groups and bundles already fetched.
"""
import argparse, concurrent.futures, json, time, urllib.parse, urllib.request
from pathlib import Path

API = 'https://2026a.battlecode.co.uk/api/v1'
MAPS = {'3bf50c50': 'collision', '8b48383d': 'corners', 'bb12893c': 'elkring', '4705f2c8': 'expanse',
        '49a6f0b9': 'interlock', 'df106d8d': 'lanes', '3991a8b3': 'monolith', '81824dd7': 'packs', '25d81311': 'rows'}


def get(path, retries=4):
    for i in range(retries):
        try:
            with urllib.request.urlopen(API + path, timeout=30) as r:
                return json.loads(r.read())
        except Exception:
            if i == retries - 1:
                raise
            time.sleep(1.5 * (i + 1))


def download(url, dest, retries=4):
    for i in range(retries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                dest.write_bytes(r.read())
            return True
        except Exception:
            time.sleep(1.5 * (i + 1))
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--top', type=int, default=12)
    ap.add_argument('--since', default='2026-10-14T12:00')
    ap.add_argument('--out', default='work/topdb')
    ap.add_argument('--include', nargs='*', default=['Hidden Wolves ESILV'], help='extra team names to keep')
    a = ap.parse_args()
    out = Path(a.out)
    (out / 'replays').mkdir(parents=True, exist_ok=True)
    ladder = get(f'/ladder?page=1&pageSize={a.top}&category=all')['teams']
    top = {t['teamId']: t['name'] for t in ladder}
    (out / 'ladder.json').write_text(json.dumps([{k: t[k] for k in ('rank', 'name', 'teamId', 'rating', 'wins', 'losses')} for t in ladder], indent=1))
    print('top teams:', ', '.join(top.values()), flush=True)

    # Group ids per team, newest first, until the cut-off.
    groups = {}
    for tid, name in top.items():
        cursor, pages = None, 0
        while pages < 80:
            q = {'scope': 'all', 'team': tid, 'status': 'finished'}
            if cursor:
                q['before'] = cursor
            d = get('/match-groups?' + urllib.parse.urlencode(q))
            pages += 1
            stop = False
            for g in d['groups']:
                if g['createdAt'] < a.since:
                    stop = True
                    break
                ids = [s['teamId'] for s in g['sides']]
                names = [s['teamName'] for s in g['sides']]
                if all(i in top or n in a.include for i, n in zip(ids, names)):
                    groups[g['id']] = g
            if stop or not d.get('more') or not d['groups']:
                break
            last = d['groups'][-1]
            cursor = f"{last['createdAt']}_{last['id']}"
        print(f'{name}: scanned {pages} pages, {len(groups)} top-vs-top groups so far', flush=True)

    catalog_path = out / 'catalog.jsonl'
    known = set()
    if catalog_path.exists():
        for line in catalog_path.read_text().splitlines():
            known.add(json.loads(line)['group'])
    todo = [g for g in groups.values() if g['id'] not in known]
    print(f'{len(groups)} groups, {len(todo)} new', flush=True)

    def detail(g):
        try:
            d = get(f"/match-groups/{g['id']}")
        except Exception as e:
            return g, None
        return g, d

    rows = []
    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        for g, d in ex.map(detail, todo):
            if not d:
                continue
            sides = d['group']['sides']
            for m in d['matches']:
                st = m.get('statistics')
                if not st:
                    continue
                t = st['teams']
                rows.append({'group': g['id'], 'kind': g['kind'], 'created': g['createdAt'], 'match': m['id'],
                             'map': MAPS.get(m['mapId'][:8], m['mapId']), 'teamA': sides[0]['teamName'], 'teamB': sides[1]['teamName'],
                             'versionA': sides[0].get('version'), 'versionB': sides[1].get('version'),
                             'draftA': t[0]['draftPicks'], 'draftB': t[1]['draftPicks'],
                             'gemsA': t[0]['submittedGems'], 'gemsB': t[1]['submittedGems'],
                             'round': st['round'], 'winner': 'A' if st['outcome'] == 'teamA' else 'B',
                             'stats': st['champions']})
    with catalog_path.open('a') as f:
        for r in rows:
            f.write(json.dumps(r) + '\n')
    print(f'catalog +{len(rows)} matches', flush=True)

    allrows = [json.loads(l) for l in catalog_path.read_text().splitlines()]
    need = [r for r in allrows if not (out / 'replays' / f"{r['match']}.zip").exists()]
    print(f'downloading {len(need)} replays', flush=True)

    def fetch(r):
        return download(f"{API}/matches/{r['match']}/bundle", out / 'replays' / f"{r['match']}.zip")
    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        ok = sum(ex.map(fetch, need))
    print(f'downloaded {ok}/{len(need)}; total matches {len(allrows)}')


if __name__ == '__main__':
    main()
