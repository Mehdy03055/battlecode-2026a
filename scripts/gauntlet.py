#!/usr/bin/env python3
"""Gauntlet: one bot against a field of opponents on every map, both sides, with statistics.

Inspired by Pantheon's gauntlet.py (Cambridge Battlecode 2026 winners). Every (opponent, map) is played as
pairs: one game with our bot as team A and one as team B. Engine 0.0.3 draws a fresh seed per match, so
repeated pairs are different games.

Usage:
  python scripts/gauntlet.py run BOT [--opponents wolves-v68 wolves-v14 ...] [--maps 00rows 01big-world ...] [--pool DIR]
                                     [--pairs 2] [--jobs 4] [--tag NAME]
  python scripts/gauntlet.py report work/gauntlet/NAME [work/gauntlet/OTHER]

`run` writes work/gauntlet/<tag>/results.jsonl (one line per game) and prints the report.
`report` with one directory summarises it; with two it compares them map by map (same opponents and maps
recommended: e.g. a variant and the current bot run against the same field).

Statistics:
  - p (sign test): one-sided binomial test on the pairs won 2-0 against the pairs lost 0-2 (1-1 pairs carry
    no information about who is better). Low p = our bot is better than the field on that map.
  - Bo5: probability of winning a 5-game ranked series given the per-game win rate.
  - compare: one-sided two-proportion z-test of win rates between the two runs.
"""
import argparse, json, math, os, shutil, subprocess, sys, time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Current map pool: the newest maps/pool-YYYY-MM-DD folder (team convention), else work/pool.
_pools = sorted((ROOT / 'maps').glob('pool-*'))
POOL = _pools[-1] if _pools else ROOT / 'work' / 'pool'
OUT = ROOT / 'work' / 'gauntlet'
DEFAULT_OPPONENTS = ['tune-recall-c', 'tune-focus', 'tune-wolf', 'wolves-alex']


def cli():
    exe = shutil.which('cambc')
    if not exe:
        sys.exit('cambc not found on PATH')
    return exe


def binom_tail(k, n, p=0.5):
    """P(X >= k) for X ~ Binomial(n, p)."""
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1)) if n else 1.0


def bo5(p):
    return sum(math.comb(5, k) * p ** k * (1 - p) ** (5 - k) for k in range(3, 6))


def z_better(k1, n1, k2, n2):
    """One-sided p-value that rate 1 > rate 2 (two-proportion z-test)."""
    if not n1 or not n2:
        return 1.0
    p = (k1 + k2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2)) or 1e-9
    z = (k1 / n1 - k2 / n2) / se
    return 0.5 * math.erfc(z / math.sqrt(2))


def run(a):
    global POOL
    if a.pool:
        POOL = Path(a.pool).resolve()
    maps = a.maps or sorted(p.stem for p in POOL.glob('*.map26a'))
    missing = [m for m in maps if not (POOL / f'{m}.map26a').exists()]
    if missing:
        sys.exit(f'missing maps in {POOL}: {missing} (cambc maps pull, then copy them without uuid suffix)')
    tag = a.tag or f"{a.bot}-{time.strftime('%Y%m%d-%H%M%S')}"
    d = OUT / tag
    if ' ' in tag:
        sys.exit('tag must not contain spaces')
    (d / 'stats').mkdir(parents=True, exist_ok=True)
    (d / 'replays').mkdir(exist_ok=True)
    exe = cli()
    for b in {a.bot, *a.opponents}:  # build once, so parallel matches do not race on the same build directory
        r = subprocess.run([exe, 'build', b, '--release'], cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            sys.exit(f'build failed for {b}:\n{r.stdout[-2000:]}{r.stderr[-2000:]}')
    jobs, lines = [], []
    for opp in a.opponents:
        for m in maps:
            for k in range(a.pairs):
                for side in 'AB':
                    ba, bb = (a.bot, opp) if side == 'A' else (opp, a.bot)
                    name = f'{opp}__{m}__{k}__{side}'
                    st = d / 'stats' / f'{name}.json'
                    jobs.append(dict(opp=opp, map=m, pair=k, side=side, stats=str(st)))
                    # run-batch splits manifest lines on spaces ("OneDrive - DVHE") and resolves relative paths
                    # from the manifest's folder
                    rel = lambda q: Path(os.path.relpath(q, d)).as_posix()
                    lines.append(f"{rel(ROOT / 'bots' / ba)} {rel(ROOT / 'bots' / bb)} {rel(POOL / (m + '.map26a'))} "
                                 f"{rel(d / 'replays' / (name + '.repl26a'))} --statistics {rel(st)} --json")
    man = d / 'manifest.txt'
    man.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'{a.bot}: {len(a.opponents)} opponents x {len(maps)} maps x {a.pairs} pairs = {len(jobs)} games, {a.jobs} jobs -> {d}')
    t0 = time.time()
    subprocess.run([exe, 'run-batch', str(man), '--jobs', str(a.jobs), '--release'], cwd=ROOT,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with open(d / 'results.jsonl', 'w', encoding='utf-8') as fh:
        for j in jobs:
            fh.write(json.dumps(dict(j, bot=a.bot, **parse(j['stats'], j['side']))) + '\n')
    print(f'done in {(time.time() - t0) / 60:.1f} min')
    report([d])


def parse(path, side):
    try:
        s = json.load(open(path, encoding='utf-8'))
    except (OSError, ValueError):
        return dict(result='error')
    me, them = ('teamA', 'teamB') if side == 'A' else ('teamB', 'teamA')
    gems = {t['team']: int(t['submittedGems']) for t in s.get('teams', [])}
    out = s['match'].get('outcome')
    return dict(result='win' if out == me else 'loss' if out == them else 'draw',
                gems=gems.get(me, 0), opp_gems=gems.get(them, 0), rounds=s['match'].get('roundsCompleted'),
                faults=s.get('diagnostics', {}).get('botFaults', {}).get(me, 0))


def load(d):
    rows = [json.loads(l) for l in open(Path(d) / 'results.jsonl', encoding='utf-8')]
    return rows


def summarise(rows):
    """Per map: games, wins, pairs 2-0 / 1-1 / 0-2, side split, gems."""
    out = {}
    by = defaultdict(list)
    for r in rows:
        by[r['map']].append(r)
    by['ALL'] = rows
    for m, L in by.items():
        ok = [r for r in L if r['result'] in ('win', 'loss', 'draw')]
        pairs = defaultdict(dict)
        for r in ok:
            pairs[(r['opp'], r['map'], r['pair'])][r['side']] = r['result'] == 'win'
        full = [p for p in pairs.values() if len(p) == 2]
        out[m] = dict(n=len(ok), w=sum(r['result'] == 'win' for r in ok), errors=len(L) - len(ok),
                      p20=sum(p['A'] and p['B'] for p in full), p11=sum(p['A'] != p['B'] for p in full),
                      p02=sum(not p['A'] and not p['B'] for p in full),
                      wA=sum(r['result'] == 'win' for r in ok if r['side'] == 'A'), nA=sum(r['side'] == 'A' for r in ok),
                      wB=sum(r['result'] == 'win' for r in ok if r['side'] == 'B'), nB=sum(r['side'] == 'B' for r in ok),
                      gems=sum(r.get('gems', 0) for r in ok) / max(1, len(ok)),
                      opp=sum(r.get('opp_gems', 0) for r in ok) / max(1, len(ok)),
                      faults=sum(r.get('faults', 0) for r in ok))
    return out


def report(dirs):
    runs = [summarise(load(d)) for d in dirs]
    names = [load(d)[0]['bot'] for d in dirs]
    if len(runs) == 1:
        s = runs[0]
        print(f"\n{names[0]}  (p = sign test on 2-0 vs 0-2 pairs; low = better than the field)")
        print(f"{'map':12} {'W/N':>7} {'win%':>5} {'Bo5':>5}  {'2-0':>3} {'1-1':>3} {'0-2':>3} {'p':>6}  {'A%':>4} {'B%':>4}  gems")
        for m in sorted(s, key=lambda m: (m == 'ALL', -s[m]['w'] / max(1, s[m]['n']))):
            x = s[m]; wr = x['w'] / max(1, x['n'])
            p = binom_tail(x['p20'], x['p20'] + x['p02'])
            err = f"  errors {x['errors']}" if x['errors'] else ''
            flt = f"  faults {x['faults']}" if x['faults'] else ''
            print(f"{m:12} {x['w']:3}/{x['n']:<3} {100*wr:4.0f}% {100*bo5(wr):4.0f}%  {x['p20']:3} {x['p11']:3} {x['p02']:3} {p:6.3f}  "
                  f"{100*x['wA']/max(1,x['nA']):4.0f} {100*x['wB']/max(1,x['nB']):4.0f}  {x['gems']:4.0f}-{x['opp']:4.0f}{err}{flt}")
    else:
        s1, s2 = runs[0], runs[1]
        print(f"\n{names[0]} (1) vs {names[1]} (2) against their fields  (p1>2 = one-sided z-test that 1 is better)")
        print(f"{'map':12} {'1: W/N':>9} {'2: W/N':>9} {'diff':>6} {'p1>2':>6} {'p2>1':>6}")
        for m in sorted(set(s1) & set(s2), key=lambda m: (m == 'ALL', m)):
            a, b = s1[m], s2[m]
            d = 100 * (a['w'] / max(1, a['n']) - b['w'] / max(1, b['n']))
            print(f"{m:12} {a['w']:4}/{a['n']:<4} {b['w']:4}/{b['n']:<4} {d:+5.0f}  {z_better(a['w'], a['n'], b['w'], b['n']):6.3f} "
                  f"{z_better(b['w'], b['n'], a['w'], a['n']):6.3f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    r = sp.add_parser('run')
    r.add_argument('bot')
    r.add_argument('--opponents', nargs='+', default=DEFAULT_OPPONENTS)
    r.add_argument('--maps', nargs='+')
    r.add_argument('--pairs', type=int, default=2, help='pairs (A+B games) per opponent and map')
    r.add_argument('--jobs', type=int, default=max(1, (os.cpu_count() or 4) // 2))
    r.add_argument('--tag')
    r.add_argument('--pool', help='folder of .map26a files (default: newest maps/pool-*)')
    p = sp.add_parser('report')
    p.add_argument('dirs', nargs='+')
    a = ap.parse_args()
    run(a) if a.cmd == 'run' else report(a.dirs[:2])


if __name__ == '__main__':
    main()
