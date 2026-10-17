#!/usr/bin/env python3
"""Fast local arena: candidate vs opponents on every map, both sides, in parallel.

Usage: python3 scripts/arena.py CANDIDATE OPP [OPP ...] [--maps rows packs] [--jobs 8] [--keep]
Prints one line per match and a per-opponent summary. Replays go to /tmp unless --keep.
"""
import argparse, concurrent.futures, json, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / '.venv/bin/cambc'
sys.path.insert(0, str(ROOT / 'scripts'))


def build(name):
    for extra in ([], ['--release']):
        r = subprocess.run([str(CLI), 'build', *extra, name], cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(r.stdout + r.stderr)


def run(cand, opp, mp, side, out):
    a, b = (cand, opp) if side == 0 else (opp, cand)
    d = Path(out) / f'{opp}-{mp}-{side}'
    d.mkdir(parents=True, exist_ok=True)
    stats = d / 'stats.json'
    r = subprocess.run([str(CLI), 'run', a, b, '--map', str(ROOT / 'work/pool' / f'{mp}.map26a'), '--statistics', str(stats), '--json', '--release', '--out-dir', str(d)],
                       cwd=ROOT, capture_output=True, text=True, timeout=600)
    if r.returncode or not stats.exists():
        return dict(opp=opp, map=mp, side='AB'[side], error=(r.stdout + r.stderr)[-300:])
    from statsjson import load
    s = load(stats)
    t = s['teams']
    me, them = t[side], t[1 - side]
    champs = [c for c in s['champions'] if c['team'] == side]
    errors = 0
    for f in d.glob('*.repl26a'):
        import zipfile
        with zipfile.ZipFile(f) as z:
            out_name = 'team-a.stdout' if side == 0 else 'team-b.stdout'
            if out_name in z.namelist():
                errors += z.read(out_name).count(b'bot error')
    return dict(opp=opp, map=mp, side='AB'[side], win=s['outcome'] == ('teamA' if side == 0 else 'teamB'),
                gems=me['submittedGems'], egems=them['submittedGems'], rounds=s['round'],
                deaths=sum(c['deaths'] for c in champs), kills=sum(c['kills'] for c in champs),
                gold=sum(c['earnedGold'] for c in champs), spent=sum(c['spentGold'] for c in champs),
                faults=s['botFaults'][side], errors=errors, dir=str(d))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('candidate')
    ap.add_argument('opponents', nargs='+')
    ap.add_argument('--maps', nargs='*')
    ap.add_argument('--jobs', type=int, default=8)
    ap.add_argument('--out')
    a = ap.parse_args()
    for n in dict.fromkeys([a.candidate] + a.opponents):
        build(n)
    maps = a.maps or sorted(p.stem for p in (ROOT / 'work/pool').glob('*.map26a'))
    out = a.out or tempfile.mkdtemp(prefix='arena-', dir='/private/tmp/claude-501/bc')
    jobs = [(o, m, s) for o in a.opponents for m in maps for s in (0, 1)]
    t0 = time.time()
    rows = []
    with concurrent.futures.ThreadPoolExecutor(a.jobs) as ex:
        futs = [ex.submit(run, a.candidate, o, m, s, out) for o, m, s in jobs]
        for f in futs:
            rows.append(f.result())
    rows.sort(key=lambda r: (r['opp'], r['map'], r['side']))
    for r in rows:
        if 'error' in r:
            print(f"{r['opp']:28s} {r['map']:10s} {r['side']} ERROR {r['error']}")
            continue
        print(f"{r['opp']:28s} {r['map']:10s} {r['side']} {'WIN ' if r['win'] else 'loss'} {r['gems']:5d}:{r['egems']:<5d} r{r['rounds']:<5d} "
              f"d{r['deaths']} k{r['kills']} gold {r['spent']}/{r['gold']} faults {r['faults']} err {r['errors']}")
    print()
    for o in a.opponents:
        rs = [r for r in rows if r['opp'] == o and 'error' not in r]
        w = sum(r['win'] for r in rs)
        print(f"{o:28s} wins {w}/{len(rs)}  avg gems {sum(r['gems'] for r in rs)/max(1,len(rs)):.0f} vs {sum(r['egems'] for r in rs)/max(1,len(rs)):.0f}  avg rounds {sum(r['rounds'] for r in rs)/max(1,len(rs)):.0f}")
    print(f"out={out} time={time.time()-t0:.1f}s")
    (Path(out) / 'results.json').write_text(json.dumps(rows, indent=1))


if __name__ == '__main__':
    main()
