#!/usr/bin/env python3
"""Evaluate one server version from its challenge groups (docs/research/server-groups/<ver>groups.txt).

Usage: python3 scripts/server_eval.py v13 [v5 v11 ...]
Fetches finished matches (public API), downloads + decodes replays into
work/topdb, then prints per version and map: wins, gems, deaths, kills and the
support rate (share of rounds a champion hits an enemy while an ally within 5
tiles fights).
"""
import collections, json, subprocess, sys, tempfile, os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from topdb_fetch import get, download, API, MAPS
from topdb_support import process as support
US = 'Hidden Wolves ESILV'


def matches(ver):
    out = []
    seen = set()
    for gid in (ROOT / 'docs/research/server-groups' / f'{ver}groups.txt').read_text().split():
        d = get(f'/match-groups/{gid}')
        sides = d['group']['sides']
        for m in d['matches']:
            st = m.get('statistics')
            if not st:
                continue
            if m['id'] in seen:
                continue
            seen.add(m['id'])
            out.append(dict(outcome=st['outcome'], match=m['id'], map=MAPS.get(m['mapId'][:8], m['mapId']), teamA=sides[0]['teamName'], teamB=sides[1]['teamName'], champs=st['champions']))
    return out


def main():
    rep, dec = ROOT / 'work/topdb/replays', ROOT / 'work/topdb/decoded'
    for ver in sys.argv[1:]:
        ms = matches(ver)
        todo = [m for m in ms if not (dec / f"{m['match']}.json").exists()]
        if todo:
            tmp = Path(tempfile.mkdtemp(dir='/private/tmp/claude-501/bc'))
            for m in todo:
                z = rep / f"{m['match']}.zip"
                if not z.exists():
                    download(f"{API}/matches/{m['match']}/bundle", z)
                os.symlink(z, tmp / z.name)
            subprocess.run(['node', str(ROOT / 'scripts/topdb_decode.mjs'), str(tmp), '--decoded', str(dec)], capture_output=True)
        per = collections.defaultdict(lambda: collections.Counter())
        sup = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
        for m in ms:
            f = dec / f"{m['match']}.json"
            if not f.exists():
                continue
            d = json.loads(f.read_text())
            side = 0 if m['teamA'] == US else 1
            champs = {c['id']: c for c in d['champs']}
            for key in (m['map'], 'ALL'):
                c = per[key]
                c['n'] += 1
                c['win'] += m['outcome'] == ('teamA' if side == 0 else 'teamB')
                c['gems'] += d['submitted'][side]
                c['egems'] += d['submitted'][1 - side]
                c['deaths'] += sum(1 for x in d['deaths'] if x[1] in champs and champs[x[1]]['team'] == side)
                c['kills'] += sum(1 for x in d['deaths'] if x[1] in champs and champs[x[1]]['team'] != side)
                support(d, side, sup[key])
                for ch in m['champs']:
                    k = 'u' if ch['team'] == side else 'o'
                    c[k + 'dmg'] += ch.get('championDamageDone', 0)
                    c[k + 'gold'] += ch.get('earnedGold', 0)
        print(f'== {ver}: {per["ALL"]["n"]} matches')
        for k, c in sorted(per.items(), key=lambda kv: (kv[0] != 'ALL', kv[0])):
            n = c['n']
            s = sup[k]['all']
            hit = s['hit'] * 100 // max(1, sum(s.values()))
            print(f"   {k:10s} n={n:3d} wins {c['win']:3d}  gems {c['gems']/n:5.0f} vs {c['egems']/n:5.0f}  deaths {c['deaths']/n:5.1f} kills {c['kills']/n:4.1f}  support-hit {hit}%  champ-dmg {c['udmg']/n:5.0f} vs {c['odmg']/n:5.0f}  gold {c['ugold']/n:5.0f} vs {c['ogold']/n:5.0f}")


if __name__ == '__main__':
    main()
