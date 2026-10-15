#!/usr/bin/env python3
"""Readable timeline of one team in one decoded match (work/topdb/decoded).

Usage: python3 scripts/topdb_timeline.py MATCH_ID_OR_PREFIX "TEAM" [--until 200] [--every 10]
Captures, deposits, recalls, purchases and deaths of that team, plus periodic
positions. Positions are shown as stored (no mirroring).
"""
import argparse, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CH = ['ryth', 'vesper', 'vendetta', 'cassi', 'issac', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi']
FAM = ['monster', 'power', 'durability', 'treasure', 'jungle', 'home', 'bruiser']
STAT = ['str', 'foc', 'hp']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('match')
    ap.add_argument('team')
    ap.add_argument('--until', type=int, default=200)
    ap.add_argument('--every', type=int, default=10)
    a = ap.parse_args()
    cat = {}
    for line in (ROOT / 'work/topdb/catalog.jsonl').read_text().splitlines():
        r = json.loads(line)
        cat[r['match']] = r
    f = next((ROOT / 'work/topdb/decoded').glob(a.match + '*.json'))
    r = cat[f.stem]
    d = json.loads(f.read_text())
    side = 0 if r['teamA'] == a.team else 1
    print(f"{r['map']} {r['teamA']} vs {r['teamB']} winner {r['winner']} round {d['final_round']} score {d['submitted']}; {a.team} is side {'AB'[side]}")
    champs = {c['id']: c for c in d['champs']}
    idx = {c['id']: i for i, c in enumerate(d['champs'])}
    frames = {fr[0]: fr[1] for fr in d['frames']}
    mine = {cid for cid, c in champs.items() if c['team'] == side}
    ev = []
    for rnd, team, g in d['caps']:
        if team == side:
            who = [CH[champs[c]['type']] for (gr, c, inc, gold, kind) in d['gains'] if gr == rnd and kind == 2 and c in mine]
            ev.append((rnd, f"CAPTURE g{g} by {','.join(who)}"))
    for rnd, team, actor, amount in d['deps']:
        if team == side:
            ev.append((rnd, f"DEPOSIT {amount} by {CH[champs[actor]['type']] if actor in champs else '?'}"))
    for rnd, actor, kind, fx, fy, tx, ty, slot, tk, tid in d['acts']:
        if actor in mine and kind == 11:
            s = frames.get(rnd, [None] * 20)[idx[actor]]
            ev.append((rnd, f"RECALL {CH[champs[actor]['type']]} hp {s[2]}/{s[3]} gold {s[6]}" if s else f"RECALL {CH[champs[actor]['type']]}"))
    buys = {}
    for rnd, cid, i, dlt in d['items']:
        if cid in mine and dlt > 0 and i % 2 == 0:
            f_, rr = divmod(i, 6)
            st, _ = divmod(rr, 2)
            buys.setdefault((rnd, cid), []).append(f"{FAM[f_]}-{STAT[st]}x{dlt}")
    for (rnd, cid), items in buys.items():
        ev.append((rnd, f"  shop {CH[champs[cid]['type']]}: {' '.join(items)}"))
    for rnd, cid, lost, killer, kind in d['deaths']:
        ev.append((rnd, f"DEATH {'ours' if cid in mine else 'theirs'} {CH[champs[cid]['type']]} lost {lost} gems"))
    for rnd, e in sorted(ev):
        if rnd <= a.until:
            print(f"{rnd:4d} {e}")
    for rnd in sorted(frames):
        if rnd % a.every or rnd > a.until:
            continue
        fr = frames[rnd]
        parts = []
        for cid in sorted(mine):
            s = fr[idx[cid]] if idx[cid] < len(fr) else None
            if s:
                parts.append(f"{CH[champs[cid]['type']]}({s[0]},{s[1]}) {s[2]}hp g{s[5]} ${s[6]}{' ch'+str(s[9]) if s[9] else ''}")
        print(f"r{rnd}: " + ' | '.join(parts))


if __name__ == '__main__':
    main()
