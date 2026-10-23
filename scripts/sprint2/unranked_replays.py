#!/usr/bin/env python3
"""Replays (bundles with our bot's stdout) of our unranked games against the 8 teams of docs/sprint2/unranked-plan.md.

  python3 scripts/sprint2/unranked_replays.py list --since 2026-10-22T10:00:00Z --label cand [--until ...] [--kind ranked]
      -> docs/sprint2/data/server/replays-<label>.json (match id, map, opponent, our side) and
         docs/sprint2/data/server/download-replays-<label>.js: paste it in the browser console on
         https://2026a.battlecode.co.uk while signed in; it saves replays-<label>.bin in the Downloads folder.
  python3 scripts/sprint2/unranked_replays.py split ~/Downloads/replays-<label>.bin --label cand
      -> work/sprint2/replays/<label>/<map>__<opponent>__<our side>.repl26a
  python3 scripts/sprint2/diag_trace.py work/sprint2/replays/<label>
      -> mode shares, half-turns, assist calls (from the compact Q trace of the candidate).
--kind unranked (default): our unranked games against the 8 teams of the plan; --kind ranked: all our ranked games
(tune-gems, 21/10: the trace of the candidate on the ranked ladder); --kind all: both.
Public API for the list; the bundles need the signed-in browser.
"""
import argparse
import json
import os
import re
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts' / 'sprint2'))
sys.path.insert(0, str(ROOT / 'scripts' / 'api'))
from unranked import PLAN, US, get  # noqa: E402
from bcapi import JS_TEMPLATE  # noqa: E402

SERVER = ROOT / 'docs' / 'sprint2' / 'data' / 'server'


def slug(s):
    return re.sub(r'[^A-Za-z0-9]+', '-', s).strip('-')[:24] or 'team'


def cmd_list(a):
    rows, cursor = [], None
    while True:
        d = get(f'/match-groups?scope=all&team={US}' + ('&before=' + urllib.parse.quote(cursor) if cursor else ''))
        stop = False
        for g in d['groups']:
            if g['createdAt'] < a.since:
                stop = True
                break
            if g['status'] != 'finished' or g['createdAt'] >= a.until:
                continue
            ranked = g['kind'] == 'ranked'
            if (a.kind == 'unranked' and ranked) or (a.kind == 'ranked' and not ranked):
                continue
            if not ranked and not any(s['teamId'] in PLAN for s in g['sides']):
                continue
            for m in get(f'/match-groups/{g["id"]}')['matches']:
                if m.get('status') != 'finished' or len(m.get('sides') or []) != 2:
                    continue
                me = next(s for s in m['sides'] if s['teamId'] == US)
                op = next(s for s in m['sides'] if s['teamId'] != US)
                rows.append(dict(id=m['id'], map=m['map'], opp=op['teamName'], side=me['side'], result=me.get('result'),
                                 created=m.get('createdAt')))
        if stop or not d.get('more') or not d['groups']:
            break
        cursor = d['next']
    SERVER.mkdir(parents=True, exist_ok=True)
    (SERVER / f'replays-{a.label}.json').write_text(json.dumps(rows, indent=0), encoding='utf-8')
    js = JS_TEMPLATE.replace('IDS', json.dumps([r['id'] for r in rows])).replace('OUTNAME', f'replays-{a.label}.bin')
    (SERVER / f'download-replays-{a.label}.js').write_text(js, encoding='utf-8')
    print(f'{len(rows)} games since {a.since}: wrote {SERVER / f"replays-{a.label}.json"} and download-replays-{a.label}.js')


def cmd_split(a):
    rows = {r['id']: r for r in json.load(open(SERVER / f'replays-{a.label}.json', encoding='utf-8'))}
    out = ROOT / 'work' / 'sprint2' / 'replays' / a.label
    out.mkdir(parents=True, exist_ok=True)
    data = open(os.path.expanduser(a.bin), 'rb').read()
    i = n = 0
    while i + 44 <= len(data):
        mid = data[i:i + 36].decode()
        size = int(data[i + 36:i + 44], 16)
        i += 44
        blob = data[i:i + size]
        i += size
        r = rows.get(mid)
        if not r or blob[:2] != b'PK':
            print('skipped', mid, '(unknown id or bundle not ready)')
            continue
        (out / f"{r['map']}__{slug(r['opp'])}__{r['side']}.repl26a").write_bytes(blob)
        n += 1
    print(f'{n} replays in {out}')


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('list')
    p.add_argument('--since', required=True)
    p.add_argument('--until', default='9999')
    p.add_argument('--label', required=True)
    p.add_argument('--kind', default='unranked', choices=['unranked', 'ranked', 'all'])
    p = sp.add_parser('split')
    p.add_argument('bin')
    p.add_argument('--label', required=True)
    a = ap.parse_args()
    cmd_list(a) if a.cmd == 'list' else cmd_split(a)


if __name__ == '__main__':
    main()
