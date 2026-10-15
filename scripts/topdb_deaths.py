#!/usr/bin/env python3
"""Context of our deaths vs top teams: at death round-3, allies/enemies near,
hp, whether we were hitting a camp, and what we did in the last 5 rounds.

Usage: python3 scripts/topdb_deaths.py [--map collision] [--since ...]
"""
import argparse, collections, json, statistics, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from topdb_analyze import CH
US = 'Hidden Wolves ESILV'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--since', default='2026-10-14T00:00')
    ap.add_argument('--map')
    ap.add_argument('--team', default=US)
    ap.add_argument('--show', type=int, default=0)
    a = ap.parse_args()
    agg = collections.Counter()
    first = []
    n_games = 0
    shown = 0
    for line in (ROOT / 'work/topdb/catalog.jsonl').read_text().splitlines():
        r = json.loads(line)
        if a.team not in (r['teamA'], r['teamB']) or r['created'] < a.since or (a.map and r['map'] != a.map):
            continue
        f = ROOT / 'work/topdb/decoded' / f"{r['match']}.json"
        if not f.exists():
            continue
        d = json.loads(f.read_text())
        n_games += 1
        side = 0 if r['teamA'] == a.team else 1
        champs = {c['id']: c for c in d['champs']}
        idx = {c['id']: i for i, c in enumerate(d['champs'])}
        frames = {fr[0]: fr[1] for fr in d['frames']}
        acts = collections.defaultdict(list)
        for x in d['acts']:
            acts[(x[0], x[1])].append(x)
        deaths = [x for x in d['deaths'] if x[1] in champs and champs[x[1]]['team'] == side]
        if deaths:
            first.append(min(x[0] for x in deaths))
        for rnd, cid, lost, killer, kind in deaths:
            fr = frames.get(rnd - 3)
            if not fr or not fr[idx[cid]]:
                continue
            me = fr[idx[cid]]
            def near(team, rad):
                return sum(1 for c2, i in idx.items() if c2 != cid and champs[c2]['team'] == team and fr[i] and fr[i][4]
                           and max(abs(fr[i][0] - me[0]), abs(fr[i][1] - me[1])) <= rad)
            al, en = near(side, 4), near(1 - side, 4)
            agg['deaths'] += 1
            agg[f'allies<=4:{min(al,3)}'] += 1
            agg[f'enemies<=4:{min(en,4)}'] += 1
            agg['hp_frac_sum'] += me[2] / max(1, me[3])
            agg['gems_sum'] += lost
            # what were we doing in the 5 rounds before
            kinds = collections.Counter()
            for rr in range(rnd - 5, rnd + 1):
                for x in acts.get((rr, cid), []):
                    k = x[2]
                    if k in (5, 6):
                        kinds['hit_champ' if x[8] == 1 else 'hit_camp'] += 1
                    elif k == 4:
                        kinds['move'] += 1
                    elif k == 11:
                        kinds['recall'] += 1
            agg['did_hit_champ'] += kinds['hit_champ'] > 0
            agg['did_hit_camp'] += kinds['hit_camp'] > 0
            agg['did_recall'] += kinds['recall'] > 0
            agg['type:' + CH[champs[cid]['type']]] += 1
            if shown < a.show:
                shown += 1
                print(f"{r['map']} {r['match'][:8]} r{rnd} {CH[champs[cid]['type']]} hp {me[2]}/{me[3]} gems {lost} allies {al} enemies {en} acts {dict(kinds)}")
    n = agg['deaths'] or 1
    print(f"games {n_games} deaths {agg['deaths']} ({agg['deaths']/max(1,n_games):.1f}/game) first death median r{statistics.median(first) if first else '-'}")
    print(f"hp at death-3: {agg['hp_frac_sum']/n:.2f}  gems lost/death {agg['gems_sum']/n:.1f}  hitting champ {agg['did_hit_champ']*100//n}%  hitting camp {agg['did_hit_camp']*100//n}%  recall {agg['did_recall']*100//n}%")
    print('allies within 4: ' + ' '.join(f"{k.split(':')[1]}={agg[k]*100//n}%" for k in sorted(agg) if k.startswith('allies')))
    print('enemies within 4: ' + ' '.join(f"{k.split(':')[1]}={agg[k]*100//n}%" for k in sorted(agg) if k.startswith('enemies')))
    print('by type: ' + ' '.join(f"{k[5:]}={agg[k]}" for k in sorted(agg) if k.startswith('type:')))


if __name__ == '__main__':
    main()
