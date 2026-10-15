#!/usr/bin/env python3
"""Select a per-map policy using only training profiles, then report held-out results.

This is offline empirical policy selection, not XGBoost and not evidence about
the private programs of real leaderboard teams. Requires a completed league.
"""
import argparse
import json
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('league', type=Path)
    a = ap.parse_args()
    manifest = json.loads((a.league/'manifest.json').read_text())
    summary = json.loads((a.league/'summary.json').read_text())
    if not summary['inputs_stable'] or summary['executed'] != manifest['expected_matches']:
        raise ValueError('League must finish with stable source inputs before policy selection')
    rows = [json.loads(line) for line in (a.league/'results.jsonl').read_text().splitlines()]
    old, new = manifest['candidates']
    keyed = {(r['candidate'],r['model'],r['map'],r['side']):r for r in rows}
    choices = {}
    for mp in manifest['map_sha256']:
        clean_pairs = []
        for r in rows:
            if r['candidate'] != old or r['split'] != 'training' or r['map'] != mp:
                continue
            other = keyed[(new,r['model'],mp,r['side'])]
            if r.get('clean') and other.get('clean'):
                clean_pairs.append((r,other))
        gain = sum(int(x['win'])-int(y['win']) for x,y in clean_pairs)
        side_gains = {s:sum(int(x['win'])-int(y['win']) for x,y in clean_pairs if x['side']==s) for s in 'AB'}
        # Retain the new policy unless the old one has a sizeable training
        # advantage and does not obtain it at the cost of either spawn side.
        use_old = len(clean_pairs)>=30 and gain>=4 and min(side_gains.values())>=0
        choices[mp] = dict(policy=old if use_old else new,clean_training_pairs=len(clean_pairs),
                           old_minus_new_training_wins=gain,side_gains=side_gains)
    validation = [r for r in rows if r['split']=='validation' and r['status']=='complete']
    selected = [r for r in validation if r['candidate']==choices[r['map']]['policy']]
    report = dict(rule='Training profiles only; choose old only with >=30 jointly clean fixtures, >=4 additional wins, and nonnegative gain on both sides. New is the default.',
                  policies=choices,validation=dict(wins=sum(r['win'] for r in selected),games=len(selected),
                  clean_wins=sum(r['win'] for r in selected if r['clean']),clean_games=sum(r['clean'] for r in selected)),
                  caveat='Mixed-policy score is an offline selection of fixed fixture results, not a newly compiled bot test.')
    (a.league/'policy-selection.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
