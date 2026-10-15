#!/usr/bin/env python3
"""Readable timeline from a JSON produced by inspect_replay.mjs.

Usage: python3 scripts/summarize_replay.py TIMELINE.json [--every 20] [--team 0|1]
Prints draft, captures, deposits, deaths, purchases and periodic snapshots.
"""
import argparse, json, collections

CHAMP = ['ryth', 'vesper', 'vendetta', 'cassi', 'issac', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi']
DRAFT = ['ryth', 'vesper', 'vendetta', 'cassi+issac', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi']
FAM = ['monster', 'power', 'durability', 'treasure', 'jungle', 'home', 'bruiser']
STAT = ['str', 'foc', 'hp']
CAMP = ['wolf', 'elk', 'gem', 'gold', 'mono']


def item_name(i):
    fam, rest = divmod(i, 6)
    stat, emblem = divmod(rest, 2)
    return f"{FAM[fam]}-{STAT[stat]}{'-EMBLEM' if emblem else ''}"


def items_str(items):
    return ' '.join(f"{item_name(i)}x{n}" for i, n in enumerate(items) if n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('timeline')
    ap.add_argument('--every', type=int, default=25)
    ap.add_argument('--team', type=int, default=-1)
    ap.add_argument('--until', type=int, default=100000)
    a = ap.parse_args()
    d = json.load(open(a.timeline))
    print(f"map={d['map']} final_round={d['final_round']} outcome={d['outcome']}")
    for t in d['teams']:
        print(f"team{t['team']}: gems={t['submitted_gems']} gold={t['earned_gold']} kills={t['kills']} deaths={t['deaths']} captures={t['capture_count']} first_cap={t['first_capture_round']} first_dep={t['first_deposit_round']}")
    for i, dr in enumerate(d['drafts']):
        print(f"draft team{i}: " + ', '.join(DRAFT[x] for x in dr if x >= 0))
    # camp groups
    camps = d['initial_camps']
    print('camps:', ' '.join(f"{c['id']}:{CAMP[c['type']]}@{c['position']['x']},{c['position']['y']}" for c in camps))
    rounds = d['rounds']
    # champion identities
    first = next(r for r in rounds if r['champions'])
    ids = {c['id']: (c['team'], CHAMP[c['type']]) for c in first['champions']}
    print('champions:', ' '.join(f"{i}={t}:{n}" for i, (t, n) in ids.items()))
    events = []
    for c in d['captures']:
        events.append((c['round'], f"CAPTURE team{c['team']} group{c['group']}"))
    for g in d['gains']:
        t, n = ids.get(g['champion'], (-1, '?'))
        events.append((g['round'], f"  gain {n}(t{t}) +{g['amount']} gems +{g.get('gold_increase', 0)} gold"))
    for dep in d['deposits']:
        actor = dep['step']['actor']['index']
        t, n = ids.get(actor, (-1, '?'))
        events.append((dep['round'], f"DEPOSIT team{dep['team']} {n} {dep['amount']} -> total {dep['total']}"))
    for de in d['deaths']:
        events.append((de['round'], f"DEATH {json.dumps(de)[:200]}"))
    # purchases: diff item arrays
    prev = {}
    for r in rounds:
        for c in r['champions']:
            p = prev.get(c['id'])
            if p is not None and p != c['items']:
                diff = [(i, c['items'][i] - p[i]) for i in range(len(p)) if c['items'][i] != p[i]]
                t, n = ids[c['id']]
                events.append((r['round'], f"  shop {n}(t{t}) " + ' '.join(f"{item_name(i)}{'+' if dlt > 0 else ''}{dlt}" for i, dlt in diff) + (f" @({c['position']['x']},{c['position']['y']})" if 'position' in c else ' (dead)')))
            prev[c['id']] = c['items']
    events.sort(key=lambda e: e[0])
    print('\n# EVENTS')
    for rnd, e in events:
        if rnd > a.until:
            break
        if a.team >= 0 and f'team{1 - a.team}' in e:
            continue
        print(f"{rnd:4d} {e}")
    print('\n# SNAPSHOTS')
    for r in rounds:
        if r['round'] % a.every or not r['champions'] or r['round'] > a.until:
            continue
        print(f"-- round {r['round']} score {r['submitted_gems']}")
        for c in r['champions']:
            if a.team >= 0 and c['team'] != a.team:
                continue
            st = 'DEAD' if not c['alive'] else ''
            ch = f" ch{c['channel_type']}:{c['channel_timer']}" if c['channel_type'] else ''
            pos = c.get('position', {'x': -1, 'y': -1})
            print(f"   t{c['team']} {CHAMP[c['type']]:8s} ({pos['x']:2d},{pos['y']:2d}) hp {int(c.get('health',0))}/{int(c.get('max_health',0))} gems {c['gems']} gold {c['gold']}/{c['earned_gold']} str {c['strength']:.0f} foc {c['focus']:.0f}{ch} {st}")


if __name__ == '__main__':
    main()
