#!/usr/bin/env python3
"""Sweep params.h constants and score each variant by rounds-to-1000 vs idle on the fight maps.

Usage: python3 scripts/pace_sweep.py BASE_BOT NAME=v1,v2 [NAME=v1,v2 ...]
Variants are temporary bots/sw_<n>; the table lists the sum of rounds over the 7 fight maps
(both sides, lower is better). rows/expanse are scripted and excluded.
"""
import re, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FIGHT = ['collision', 'corners', 'elkring', 'interlock', 'lanes', 'monolith', 'packs']


def variant(base, name, val, tag):
    dst = ROOT / 'bots' / tag
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(ROOT / 'bots' / base, dst, ignore=shutil.ignore_patterns('.cambc'))
    p = dst / 'src/params.h'
    s = p.read_text()
    s2 = re.sub(rf'#define {name} [^\n]+', f'#define {name} {val}', s)
    assert s2 != s or f'#define {name} {val}' in s, name
    p.write_text(s2)


def score(tags):
    out = subprocess.run([str(ROOT / 'scripts/pace_idle.sh'), *tags], capture_output=True, text=True, cwd=ROOT).stdout.splitlines()
    res = {}
    for line in out[1:]:
        parts = line.split()
        if not parts: continue
        tag = parts[0]
        total = 0
        for cell in parts[1:-1]:
            pass
        # columns: collision corners elkring expanse interlock lanes monolith packs rows total
        cells = parts[1:10]
        vals = {}
        for m, c in zip(['collision', 'corners', 'elkring', 'expanse', 'interlock', 'lanes', 'monolith', 'packs', 'rows'], cells):
            a, b = c.split('/')
            vals[m] = int(a) + int(b)
        res[tag] = (sum(vals[m] for m in FIGHT), vals)
    return res


def main():
    base = sys.argv[1]
    specs = [a.split('=') for a in sys.argv[2:]]
    tags, labels = [base], {base: 'base'}
    for name, vals in specs:
        for v in vals.split(','):
            tag = f'sw_{name.lower()}_{v.replace(".", "p")}'
            variant(base, name, v, tag)
            tags.append(tag); labels[tag] = f'{name}={v}'
    res = score(tags)
    b = res[base][0]
    for tag in tags:
        t, vals = res[tag]
        print(f"{labels[tag]:26s} fight-maps total {t:6d} ({(t-b)*100/b:+5.1f}%)  " + ' '.join(f"{m[:4]}{vals[m]}" for m in FIGHT))
    for tag in tags[1:]:
        shutil.rmtree(ROOT / 'bots' / tag, ignore_errors=True)


main()
