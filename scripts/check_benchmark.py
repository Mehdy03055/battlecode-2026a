#!/usr/bin/env python3
"""Reject incomplete or faulty full-game benchmark artifacts before a release."""
import argparse
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('results', type=Path)
    p.add_argument('--require-goal', action='store_true', help='Require candidate to win by reaching 1000 in every game')
    args = p.parse_args()
    data = json.loads(args.results.read_text())
    rows = data['results']
    failures = []
    if data.get('schema_version', 1) >= 2:
        if len(rows) != data.get('expected_matches'):
            failures.append('Benchmark has missing matches')
        if data.get('inputs_stable') is not True:
            failures.append('Source/module stability was not verified at completion')
    if not rows:
        failures.append('No match results')
    for r in rows:
        label = f"{r['opponent']}/{r['map']}/{r['side']}"
        if r.get('status') != 'complete':
            failures.append(f'{label}: incomplete match')
            continue
        if r.get('faults', 0) or r.get('logged_errors', 0):
            failures.append(f"{label}: faults={r.get('faults')} logged_errors={r.get('logged_errors')}")
        if r.get('stalled') or (r.get('rounds', 0) >= 2000 and r.get('gems') == r.get('enemy_gems') == 0):
            failures.append(f'{label}: both teams stalled at zero')
        if args.require_goal and (not r.get('win') or r.get('gems', 0) < 1000):
            failures.append(f'{label}: candidate did not win at 1000')
    if failures:
        raise SystemExit('\n'.join(failures))
    print(f'{len(rows)} full matches checked: no engine faults, caught exceptions or 0:0 stalls.')


if __name__ == '__main__':
    main()
