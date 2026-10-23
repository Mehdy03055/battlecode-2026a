#!/usr/bin/env python3
"""Our unranked match groups, paired reference / candidate (docs/sprint2/unranked-plan.md).

  python3 scripts/sprint2/unranked.py --since 2026-10-21T10:00:00Z --split 2026-10-22T08:00:00Z [--split2 ...]

Targeted sets repeat a map within a group (docs/sprint2/unranked-plan.md): the k-th game of a team on a map and side in
one pass pairs with the k-th of the other pass. Lists every finished non-ranked group of our team created after --since, with its five games. Groups created before
--split are the reference pass, after it the candidate pass (before --split2, if given, for a second candidate). Games
are paired on (opponent, map, our side); per map and overall: wins of each pass, better / worse games (a win beats a
loss, then the gem gap decides) and the one-sided sign test. The public API hides the submission versions (null when
not signed in): check them on the site if an opponent may have resubmitted between the passes.
"""
import argparse
import json
import math
import time
import urllib.parse
import urllib.request
from collections import defaultdict

API = 'https://2026a.battlecode.co.uk/api/v1'
US = '0de32b86-5bad-4f5a-be64-a729408f1f35'
# The eight opponents of docs/sprint2/unranked-plan.md (other teams also challenge us in unranked: ignored).
PLAN = {'695ddbdf-afd9-43bf-9988-2a98fdb0f750', 'c877bb23-a84a-4989-bd01-a88511d92cae', '292625c5-0f3a-49f0-a08a-9757b8f58658',
        'd9124ac1-e2c0-40ca-ba01-6297618af1dd', '2de3fa1c-2f18-4911-9d0d-c282886b9b34', 'd4f3c646-d772-4f2c-805f-2d1e35337946',
        '0c75a4f1-2e92-48e4-b1c1-384ddad80450', '58cf3e57-7f17-4712-903c-88b3a27eb79d'}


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


def sign_p(better, worse):
    n = better + worse
    return sum(math.comb(n, i) for i in range(better, n + 1)) / 2 ** n if n else 1.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--since', required=True)
    ap.add_argument('--split', required=True, help='submission time of the candidate (ISO)')
    ap.add_argument('--split2', help='submission time of a second candidate (ISO)')
    a = ap.parse_args()
    groups, cursor = [], None
    while True:
        d = get(f'/match-groups?scope=all&team={US}' + ('&before=' + urllib.parse.quote(cursor) if cursor else ''))
        stop = False
        for g in d['groups']:
            if g['createdAt'] < a.since:
                stop = True
                break
            if g['kind'] != 'ranked' and g['status'] == 'finished' and any(x['teamId'] in PLAN for x in g['sides']):
                groups.append(g)
        if stop or not d.get('more') or not d['groups']:
            break
        cursor = d['next']
    passes = defaultdict(dict)  # pass -> (opp, map, side, k) -> (result, gap, version)
    seen = defaultdict(int)  # (pass, opp, map, side) -> games so far: the k-th game of a repeated map pairs with the k-th
    for g in sorted(groups, key=lambda g: g['createdAt']):
        p = 0 if g['createdAt'] < a.split else (1 if not a.split2 or g['createdAt'] < a.split2 else 2)
        dd = get(f'/match-groups/{g["id"]}')
        for m in dd['matches']:
            if m.get('status') != 'finished' or len(m.get('sides') or []) != 2:
                continue
            me = next(s for s in m['sides'] if s['teamId'] == US)
            op = next(s for s in m['sides'] if s['teamId'] != US)
            base = (op['teamName'], m['map'], me['side'])
            key = base + (seen[(p,) + base],)
            seen[(p,) + base] += 1
            passes[p][key] = (me['result'], (me['score'] or 0) - (op['score'] or 0), op.get('version'))
        print(f"{g['createdAt'][:16]}  pass {p}  {g['sides'][0]['teamName'][:24]:24} vs {g['sides'][1]['teamName'][:24]:24}  "
              f"wins {g['sides'][0]['wins']}-{g['sides'][1]['wins']}")
    names = ['reference', 'candidate 1', 'candidate 2']
    for p in sorted(passes):
        if p == 0:
            continue
        ref, cand = passes[0], passes[p]
        keys = sorted(set(ref) & set(cand))
        print(f"\n{names[p]} against the reference: {len(keys)} paired games")
        by = defaultdict(list)
        for k in keys:
            by[k[1]].append(k)
        tot = [0, 0, 0, 0]
        for mp in sorted(by):
            ks = by[mp]
            wr = sum(ref[k][0] == 'win' for k in ks)
            wc = sum(cand[k][0] == 'win' for k in ks)
            sc = lambda r: (r[0] == 'win', r[1])
            up = sum(sc(cand[k]) > sc(ref[k]) for k in ks)
            dn = sum(sc(cand[k]) < sc(ref[k]) for k in ks)
            tot = [tot[0] + wr, tot[1] + wc, tot[2] + up, tot[3] + dn]
            print(f"  {mp:22} n={len(ks):2}  wins {wr} -> {wc}  better {up}  worse {dn}  p={sign_p(up, dn):.3f}")
        print(f"  {'ALL':22} n={len(keys):2}  wins {tot[0]} -> {tot[1]}  better {tot[2]}  worse {tot[3]}  p={sign_p(tot[2], tot[3]):.3f}")


if __name__ == '__main__':
    main()
