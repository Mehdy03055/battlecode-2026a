#!/usr/bin/env python3
"""Per-champion activity of one team in decoded matches: share of turns attacking camps,
attacking champions, moving, idle, recalling/channelling, dead; recalls and camp damage.

Usage: python3 scripts/topdb_activity.py FILE_OR_GLOB [...] --team-name NAME | --side 0
"""
import argparse, collections, glob, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
CH = ['ryth', 'vesper', 'vendetta', 'cassi', 'issac', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='+')
    ap.add_argument('--team-name')
    ap.add_argument('--side', type=int)
    ap.add_argument('--until', type=int, default=400)
    a = ap.parse_args()
    cat = {}
    if a.team_name:
        for line in (ROOT / 'work/topdb/catalog.jsonl').read_text().splitlines():
            r = json.loads(line)
            cat[r['match']] = r
    tot = collections.defaultdict(collections.Counter)
    games = 0
    for pat in a.files:
        for f in glob.glob(pat):
            d = json.load(open(f))
            if a.team_name:
                r = cat.get(Path(f).stem)
                if not r or a.team_name not in (r['teamA'], r['teamB']):
                    continue
                side = 0 if r['teamA'] == a.team_name else 1
            else:
                side = a.side
            games += 1
            champs = {c['id']: c for c in d['champs']}
            idx = {c['id']: i for i, c in enumerate(d['champs'])}
            frames = {fr[0]: fr[1] for fr in d['frames']}
            acts = collections.defaultdict(set)
            for rnd, actor, kind, fx, fy, tx, ty, slot, tk, tid in d['acts']:
                if rnd > a.until or actor not in champs or champs[actor]['team'] != side:
                    continue
                if kind in (5, 6) and tk == 2:
                    acts[(rnd, actor)].add('camp')
                elif kind in (5, 6) and tk == 1:
                    acts[(rnd, actor)].add('pvp')
                elif kind == 4:
                    acts[(rnd, actor)].add('move')
                elif kind == 11:
                    tot[CH[champs[actor]['type']]]['recalls'] += 1
            for rnd, fr in frames.items():
                if rnd > a.until:
                    continue
                for cid, c in champs.items():
                    if c['team'] != side:
                        continue
                    s = fr[idx[cid]] if idx[cid] < len(fr) else None
                    t = CH[c['type']]
                    if not s:
                        continue
                    st = acts.get((rnd, cid), set())
                    if not s[4]:
                        k = 'dead'
                    elif s[9]:
                        k = 'channel'
                    elif 'camp' in st:
                        k = 'camp'
                    elif 'pvp' in st:
                        k = 'pvp'
                    elif 'move' in st:
                        k = 'move'
                    else:
                        k = 'idle'
                    tot[t][k] += 1
                    tot[t]['turns'] += 1
    print(f'{games} games, rounds <= {a.until}')
    for t, c in sorted(tot.items()):
        n = max(1, c['turns'])
        print(f"  {t:8s} camp {c['camp']*100//n:3d}%  pvp {c['pvp']*100//n:3d}%  move {c['move']*100//n:3d}%  idle {c['idle']*100//n:3d}%  channel {c['channel']*100//n:3d}%  dead {c['dead']*100//n:3d}%  recalls/game {c['recalls']/max(1,games):.1f}")


if __name__ == '__main__':
    main()
