#!/usr/bin/env python3
"""Repeated local matches with `cambc run-batch` (engine 0.0.3 draws a random seed per match, so one game
per configuration is noise). Every candidate plays every opponent on every map, from both sides, REPS times.

Usage: python3 scripts/batch.py CAND [CAND ...] --vs OPP [OPP ...] [--maps m1 m2] [--reps 3] [--jobs 8]
Prints, per candidate and map: wins, mean rounds of its wins, mean gems for/against, and a total line.
Maps come from work/pool (scripts/pool.sh).
"""
import argparse, collections, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / '.venv/bin/cambc'
sys.path.insert(0, str(ROOT / 'scripts'))
from statsjson import load


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cands', nargs='+')
    ap.add_argument('--vs', nargs='+', default=['idle'])
    ap.add_argument('--maps', nargs='*')
    ap.add_argument('--reps', type=int, default=3)
    ap.add_argument('--jobs', type=int, default=8)
    a = ap.parse_args()
    maps = a.maps or sorted(p.stem for p in (ROOT / 'work/pool').glob('*.map26a'))
    for b in set(a.cands + a.vs):
        for extra in ([], ['--release']):
            r = subprocess.run([str(CLI), 'build', *extra, b], cwd=ROOT, capture_output=True, text=True)
            if r.returncode:
                raise SystemExit(r.stdout[-2000:] + r.stderr[-2000:])
    out = Path(tempfile.mkdtemp(prefix='batch-', dir='/private/tmp/claude-501/bc'))
    rows, jobs = [], []
    for c in a.cands:
        for o in a.vs:
            for m in maps:
                for side in (0, 1):
                    for k in range(a.reps):
                        tag = f'{c}~{o}~{m}~{side}~{k}'
                        ba, bb = (c, o) if side == 0 else (o, c)
                        st = out / f'{tag}.json'
                        rows.append(f"{ROOT / 'bots' / ba} {ROOT / 'bots' / bb} {ROOT / 'work/pool' / (m + '.map26a')} {out / (tag + '.repl26a')} --statistics {st} --json")
                        jobs.append((c, o, m, side, st))
    man = out / 'manifest.txt'
    man.write_text('\n'.join(rows) + '\n')
    subprocess.run([str(CLI), 'run-batch', str(man), '--jobs', str(a.jobs), '--release', '--json', '--color', 'never'],
                   cwd=ROOT, capture_output=True, text=True)
    agg = collections.defaultdict(lambda: collections.defaultdict(list))
    for c, o, m, side, st in jobs:
        try:
            d = load(st)
        except Exception:
            agg[c][m].append(None)
            continue
        team = 'teamA' if side == 0 else 'teamB'
        win = d['outcome'] == team
        gems = d['teams'][side]['submittedGems']
        egems = d['teams'][1 - side]['submittedGems']
        agg[c][m].append((win, d['round'], gems, egems, side))
    print(f"vs {' '.join(a.vs)}  reps {a.reps}  out={out}")
    print(f"{'map':12s}" + ''.join(f'{c:>28s}' for c in a.cands))
    tot = {c: [0, 0, 0] for c in a.cands}
    for m in maps:
        line = f'{m:12s}'
        for c in a.cands:
            res = agg[c][m]
            ok = [r for r in res if r]
            w = sum(r[0] for r in ok)
            wr = [r[1] for r in ok if r[0]]
            rr = f'{sum(wr) / len(wr):.0f}' if wr else '-'
            g = sum(r[2] for r in ok) / max(1, len(ok))
            eg = sum(r[3] for r in ok) / max(1, len(ok))
            err = len(res) - len(ok)
            line += f"{w:3d}/{len(res):<3d} r{rr:>5s} {g:5.0f}:{eg:<5.0f}" + (f'E{err}' if err else '  ')
            tot[c][0] += w; tot[c][1] += len(res); tot[c][2] += sum(r[1] for r in ok)
        print(line)
    print(f"{'total':12s}" + ''.join(f"{tot[c][0]:9d}/{tot[c][1]:<5d} rounds {tot[c][2]:<8d}" for c in a.cands))


if __name__ == '__main__':
    main()
