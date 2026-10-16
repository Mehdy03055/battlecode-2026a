#!/usr/bin/env python3
"""One-line report for a decoded local game: result, rounds, oscillation windows and freezes of one side.
Usage: python3 scripts/scan_report.py LABEL SIDE DECODED.json"""
import json, subprocess, sys
label, s, f = sys.argv[1], int(sys.argv[2]), sys.argv[3]
d = json.load(open(f))
me, op = d['submitted'][s], d['submitted'][1 - s]
def count(script, extra):
    out = subprocess.run(['python3', script, f, '--side', str(s)] + extra, capture_output=True, text=True).stdout.strip().splitlines()
    return out[-1].split(':')[-1].strip() if out else '?'
print(f"{label:10s} side{s} {'WIN ' if me > op and me >= 1000 else '----'} {me:5d}:{op:<5d} r{d['final_round']:5d} osc {count('scripts/find_oscillations.py', ['--min', '24'])} freezes {count('scripts/find_freezes.py', ['--min', '30'])}")
