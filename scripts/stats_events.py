#!/usr/bin/env python3
"""Timeline of one local game from its `--statistics --json` summary (cambc 2.2): camp clears, gem
collections and submissions, deaths, purchases. Usage: python3 scripts/stats_events.py S.JSON [TEAM a|b] [--kinds k1,k2]"""
import json, sys
d = json.load(open(sys.argv[1]))
team = 'team' + (sys.argv[2].upper() if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else 'A')
kinds = sys.argv[sys.argv.index('--kinds') + 1].split(',') if '--kinds' in sys.argv else ['campClear', 'gemSubmission', 'death']
rows = []
for e in d['events']:
    if e['kind'] not in kinds or e['owner'].get('team') != team:
        continue
    for x in e['entries']:
        rows.append((x['timestamp']['round'], e['kind'], e['owner']['name'], x.get('value'), x.get('context'), (x.get('x'), x.get('y')), (x.get('target') or {}).get('id') if isinstance(x.get('target'), dict) else x.get('target')))
rows.sort()
for r in rows:
    print(*r)
