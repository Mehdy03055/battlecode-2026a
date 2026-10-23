#!/usr/bin/env python3
"""Teleport crystals of the top teams, per map (sprint 2, 23/10). Standard library only.

  python3 scripts/tp/top_crystals.py list [--since 2026-10-22T09:30:00Z] [--teams 6] [--per-team 100]
      public API, no sign-in: ranked matches of the top teams of /ladder (prism best girl and the next ones), spread over
      the maps (newest first); writes work/tp/top-matches.json and the console script
      docs/sprint2/data/experts/download-summaries-tp-top.js (paste it in Chrome, signed in on the site).
  python3 scripts/tp/top_crystals.py count ~/Downloads/summaries-tp-top*.bin [--out docs/sprint2/data/tp-top.txt]
      decodes the summaries (scripts/meta/camstat.py): crystals bought and used (bought - left at the end) per game,
      per team and per map, with the rounds of the purchases.
"""
import argparse, collections, glob, json, os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
# camstat names consumables only for the engines it knows (0.0.x); in 1.0.x the crystal is raw id 0
CRYSTAL = ('Teleport Crystal', 'Unknown consumable (0)')
sys.path.insert(0, str(ROOT / 'scripts' / 'meta'))
API = 'https://2026a.battlecode.co.uk/api/v1'
MATCHES = ROOT / 'work' / 'tp' / 'top-matches.json'
JS = ROOT / 'docs' / 'sprint2' / 'data' / 'experts' / 'download-summaries-tp-top.js'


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


def cmd_list(a):
    ladder = get('/ladder')['teams']
    teams = [(t['teamId'], t['name'], t['rating']) for t in ladder[:a.teams]]
    out = []
    for tid, name, rating in teams:
        groups, cursor = [], None
        while True:
            d = get(f'/match-groups?scope=all&status=finished&kind=ranked&team={tid}' + ('&before=' + urllib.parse.quote(cursor) if cursor else ''))
            stop = False
            for g in d['groups']:
                if g['createdAt'] < a.since:
                    stop = True
                    break
                groups.append(g)
            if stop or not d.get('more') or not d['groups'] or len(groups) >= 3 * a.per_team:
                break
            cursor = d['next']
        with ThreadPoolExecutor(6) as ex:
            details = list(ex.map(lambda g: get(f'/match-groups/{g["id"]}'), groups))
        bymap = collections.defaultdict(list)
        for d in details:
            for m in d['matches']:
                if not m.get('summaryAvailable') or len(m.get('sides') or []) != 2:
                    continue
                me = next((s for s in m['sides'] if s['teamId'] == tid), None)
                op = next((s for s in m['sides'] if s['teamId'] != tid), None)
                if not me:
                    continue
                bymap[m['map']].append({'id': m['id'], 'map': m['map'], 'team': name, 'teamId': tid, 'side': me['side'],
                                        'result': me['result'], 'score': me['score'], 'oppScore': op['score'], 'opp': op['teamName'],
                                        'draft': me['draft'], 'rounds': m['rounds'], 'at': m['createdAt'], 'patch': (m.get('patchId') or '').split(':')[0]})
        picked = []
        for k in range(1000):  # round robin over the maps, newest first
            added = False
            for mp in sorted(bymap):
                if k < len(bymap[mp]) and len(picked) < a.per_team:
                    picked.append(bymap[mp][k]); added = True
            if not added or len(picked) >= a.per_team:
                break
        print(f'{name} ({rating:.0f}): {len(groups)} groups since {a.since}, {sum(map(len, bymap.values()))} matches on {len(bymap)} maps, {len(picked)} picked')
        out += picked
    MATCHES.parent.mkdir(parents=True, exist_ok=True)
    MATCHES.write_text(json.dumps(out, indent=0))
    import meta
    stem = 'summaries-tp-top'
    ids = list(dict.fromkeys(m['id'] for m in out))
    js = (meta.CONSOLE_JS.replace('__IDS__', json.dumps(ids)).replace('__OUT__', stem + '.bin').replace('__STEM__', stem)
          .replace('__DATE__', time.strftime('%Y%m%d-%H%M')))
    js = js.replace('python scripts/meta/meta.py import "~/Downloads/' + stem + '*.bin"',
                    'python scripts/tp/top_crystals.py count "~/Downloads/' + stem + '*.bin"')
    JS.write_text(js)
    print(f'{len(ids)} matches -> {MATCHES}; console script {JS}')


def cmd_count(a):
    import camstat
    info = {}
    if MATCHES.exists():
        for m in json.loads(MATCHES.read_text()):
            info.setdefault(m['id'], []).append(m)
    from meta import _iter_inputs
    per = collections.defaultdict(list)  # (team, map) -> [(bought, used, buy rounds, win)]
    seen = set()
    for mid, data in _iter_inputs(a.files):
        if mid in seen:
            continue
        seen.add(mid)
        try:
            s = camstat.decode(data)
        except Exception as e:
            print('bad summary', mid, e); continue
        for m in info.get(mid, []):
            side = 'teamA' if m['side'] == 'a' else 'teamB'
            bought = left = 0
            for c in s['champions']:
                if c.get('team') != side:
                    continue
                bought += sum(int(x['quantity']) for x in c['consumablesBought'] if x['consumable'] in CRYSTAL)
                left += sum(int(x['quantity']) for x in c['consumables'] if x['consumable'] in CRYSTAL)
            rounds = []
            for st in s['events']:
                if st['kind'] == 'buyConsumable' and st['owner'].get('team') == side:
                    rounds += [e['timestamp']['round'] for e in st['entries'] if e['target']['name'] in CRYSTAL]
            per[(m['team'], m['map'])].append((bought, bought - left, sorted(rounds), m['result'] == 'win'))
    lines = [f'# Cristaux de téléportation des équipes du haut, par carte ({len(seen)} résumés ; scripts/tp/top_crystals.py count)',
             '# achetés / utilisés (achetés - restant en fin de partie) par partie ; premiers achats (rounds, médiane de la 1re) ; victoires', '']
    teams = sorted({t for t, _ in per})
    for t in teams:
        rows = [(mp, v) for (tt, mp), v in per.items() if tt == t]
        n = sum(len(v) for _, v in rows)
        b = sum(x[0] for _, v in rows for x in v); u = sum(x[1] for _, v in rows for x in v)
        lines.append(f'## {t} : {n} parties, {b / max(n, 1):.2f} achetés et {u / max(n, 1):.2f} utilisés par partie')
        for mp, v in sorted(rows, key=lambda r: -sum(x[1] for x in r[1]) / len(r[1])):
            firsts = sorted(x[2][0] for x in v if x[2])
            med = firsts[len(firsts) // 2] if firsts else '-'
            lines.append(f'  {mp:22} {len(v):3} parties  achetés {sum(x[0] for x in v) / len(v):5.2f}  utilisés {sum(x[1] for x in v) / len(v):5.2f}'
                         f'  max {max(x[1] for x in v):3}  1er achat r{med}  victoires {sum(x[3] for x in v)}/{len(v)}')
        lines.append('')
    lines.append('## Toutes équipes réunies, par carte (utilisés par partie)')
    maps = sorted({mp for _, mp in per})
    for mp in sorted(maps, key=lambda mp: -sum(x[1] for (t, m2), v in per.items() if m2 == mp for x in v) / max(1, sum(len(v) for (t, m2), v in per.items() if m2 == mp))):
        v = [x for (t, m2), vv in per.items() if m2 == mp for x in vv]
        lines.append(f'  {mp:22} {len(v):3} parties  utilisés {sum(x[1] for x in v) / len(v):5.2f}  achetés {sum(x[0] for x in v) / len(v):5.2f}')
    Path(a.out).write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    l = sub.add_parser('list')
    l.add_argument('--since', default='2026-10-22T09:30:00Z')
    l.add_argument('--teams', type=int, default=6)
    l.add_argument('--per-team', type=int, default=100)
    c = sub.add_parser('count')
    c.add_argument('files', nargs='+')
    c.add_argument('--out', default=str(ROOT / 'docs' / 'sprint2' / 'data' / 'tp-top.txt'))
    a = ap.parse_args()
    cmd_list(a) if a.cmd == 'list' else cmd_count(a)


if __name__ == '__main__':
    main()
