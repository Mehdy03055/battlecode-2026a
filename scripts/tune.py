#!/usr/bin/env python3
"""Random-mutation hill climbing over params.h for a bot.

Usage: python3 scripts/tune.py BOT [--iters 20] [--par 4] [--opp idle] [--maps ...]
Each candidate is a copy of bots/BOT/src with a tune.h; the objective is the mean
number of rounds to reach 1000 gems over all maps and both sides (2000 when the
goal is missed, plus 600 per loss). Lower is better. Best values go to tune-best.h.
"""
import argparse, concurrent.futures, json, random, re, shutil, subprocess, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / '.venv/bin/cambc'


def defaults(bot):
    text = (ROOT / 'bots' / bot / 'src' / 'params.h').read_text()
    out = {}
    for name, val in re.findall(r'#define (P_\w+) ([\d.]+)f?', text):
        out[name] = float(val)
    return out


def write_tune(src_dir, params):
    lines = [f'#define {k} {v:.4f}f' if not float(v).is_integer() or k in FLOATS else f'#define {k} {int(v)}' for k, v in params.items()]
    (src_dir / 'tune.h').write_text('#pragma once\n' + '\n'.join(lines) + '\n')


FLOATS = {'P_ENGAGE', 'P_BREAK', 'P_DANGER_FACTOR', 'P_LOW_HP_FIGHT', 'P_WAIT_COST', 'P_LOW_HP', 'P_GOLD_W', 'P_ALTAR_W', 'P_STICKY', 'P_FULL_KILL', 'P_TANK_MARGIN', 'P_SPLASH', 'P_OVERHEAD', 'P_GEMLESS'}


def evaluate(bot, slot, params, opps, maps):
    name = f'tune-{slot}'
    d = ROOT / 'bots' / name
    if d.exists():
        shutil.rmtree(d / 'src')
    d.mkdir(exist_ok=True)
    shutil.copytree(ROOT / 'bots' / bot / 'src', d / 'src')
    write_tune(d / 'src', params)
    b = subprocess.run([str(CLI), 'build', name], cwd=ROOT, capture_output=True, text=True)
    if b.returncode:
        return 1e9, {}
    total, per = 0.0, {}
    out = tempfile.mkdtemp(prefix=f'tune{slot}-', dir='/private/tmp/claude-501/bc')
    jobs = [(o, m, s) for o in opps for m in maps for s in (0, 1)]

    def run(job):
        o, m, s = job
        a, bb = (name, o) if s == 0 else (o, name)
        st = Path(out) / f'{o}-{m}-{s}.json'
        r = subprocess.run([str(CLI), 'run', a, bb, '--map', f'maps/{m}.map26a', '--statistics', str(st), '--out-dir', out],
                           cwd=ROOT, capture_output=True, text=True)
        if r.returncode or not st.exists():
            return job, 2600
        js = json.loads(st.read_text())
        mine = js['teams'][s]['submittedGems']
        win = js['outcome'] == ('teamA' if s == 0 else 'teamB')
        cost = js['round'] if mine >= 1000 else 2000
        if not win:
            cost += 600
        return job, cost
    with concurrent.futures.ThreadPoolExecutor(2) as ex:
        for job, c in ex.map(run, jobs):
            total += c
            per[f'{job[0]}-{job[1]}-{job[2]}'] = c
    shutil.rmtree(out, ignore_errors=True)
    return total / len(jobs), per


def mutate(p, rng, keys=None):
    q = dict(p)
    keys = keys or list(q)
    for k in rng.sample(keys, min(len(keys), rng.randint(1, 3))):
        v = q[k]
        if k in FLOATS:
            q[k] = round(max(0.01, v * rng.choice([0.6, 0.75, 0.85, 1.15, 1.3, 1.6])), 4)
        else:
            q[k] = max(1, int(round(v * rng.choice([0.6, 0.75, 0.85, 1.15, 1.3, 1.6]))))
    return q


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('bot')
    ap.add_argument('--iters', type=int, default=15)
    ap.add_argument('--par', type=int, default=4)
    ap.add_argument('--opp', nargs='+', default=['idle'])
    ap.add_argument('--maps', nargs='*')
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--params', nargs='*', help='only mutate these parameters')
    a = ap.parse_args()
    rng = random.Random(a.seed)
    maps = a.maps or sorted(p.stem for p in (ROOT / 'maps').glob('*.map26a'))
    for o in a.opp:
        subprocess.run([str(CLI), 'build', o], cwd=ROOT, capture_output=True)
    best = defaults(a.bot)
    best_cost, _ = evaluate(a.bot, 0, best, a.opp, maps)
    print(f'base {best_cost:.1f} {best}', flush=True)
    for it in range(a.iters):
        cands = [mutate(best, rng, a.params) for _ in range(a.par)]
        with concurrent.futures.ThreadPoolExecutor(a.par) as ex:
            res = list(ex.map(lambda ic: evaluate(a.bot, ic[0] + 1, ic[1], a.opp, maps), enumerate(cands)))
        for c, (cost, _) in zip(cands, res):
            diff = {k: v for k, v in c.items() if v != best[k]}
            print(f'it{it} {cost:.1f} {diff}', flush=True)
        i = min(range(len(res)), key=lambda i: res[i][0])
        if res[i][0] < best_cost:
            best_cost, best = res[i][0], cands[i]
            print(f'  NEW BEST {best_cost:.1f}', flush=True)
            write_tune(ROOT / 'bots' / a.bot / 'src', best)
            (ROOT / 'bots' / a.bot / 'src' / 'tune.h').rename(ROOT / 'bots' / a.bot / 'src' / 'tune-best.h')
    print(f'final {best_cost:.1f} {best}')


if __name__ == '__main__':
    main()
