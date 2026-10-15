#!/usr/bin/env python3
"""Turn-by-turn actions of one team between two rounds of a decoded match.

Usage: python3 scripts/topdb_window.py FILE SIDE FROM TO
Each line: round, then per champion its position, hp and actions this round
(m=move, a=attack camp, A=attack champion, s<slot>=spell on camp, S<slot>=spell on champion,
r=recall, c=channel).
"""
import json, sys
CH = ['ryth', 'vesper', 'vendetta', 'cassi', 'issac', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi']
f, side, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
d = json.load(open(f))
champs = d['champs']
idx = {c['id']: i for i, c in enumerate(champs)}
frames = {r: fr for r, fr in d['frames']}
camps = {c[0]: (c[2], c[3]) for c in d['camps']}
acts = {}
for rnd, actor, kind, fx, fy, tx, ty, slot, tk, tid in d['acts']:
    if not lo <= rnd <= hi:
        continue
    code = {4: 'm', 11: 'r', 12: 'T', 13: '$'}.get(kind, '')
    if kind == 5:
        code = 'a' if tk == 2 else ('A' if tk == 1 else 'x')
    if kind == 6:
        code = (f's{slot}' if tk == 2 else (f'S{slot}' if tk == 1 else f'g{slot}')) + f'({tx},{ty})'
    acts.setdefault((rnd, actor), []).append(code)
for rnd in range(lo, hi + 1):
    fr = frames.get(rnd)
    if not fr:
        continue
    parts = []
    for c in champs:
        if c['team'] != side:
            continue
        s = fr[idx[c['id']]]
        if not s:
            continue
        a = ''.join(acts.get((rnd, c['id']), [])) or '.'
        parts.append(f"{CH[c['type']][:4]}({s[0]:2d},{s[1]:2d}){s[2]:4d} {a:8s}")
    print(f"{rnd:3d} " + ' '.join(parts))
