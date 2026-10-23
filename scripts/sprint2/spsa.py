#!/usr/bin/env python3
"""SPSA tuning of the continuous Tactics knobs of one map, on a calibrated local field (docs/sprint2/AUTOTUNE.md, 4).

  python3 scripts/sprint2/spsa.py --map 00corners --base tune-cand1 --field OPP1 OPP2 ... --control OPP5 OPP6 ... \
      [--iters 25] [--draft vesper_vale,...] [--set squad=true --cycle "x,y ..." --spawn-a x,y ...] [--tag NAME] [--seed 1]

Method (simultaneous perturbation, paired games):
  - knobs in normalised coordinates [0, 1] (ranges below, widened to contain the start value of the map);
  - iteration k: a random +-1 vector D, theta+ = theta + c_k D and theta- = theta - c_k D are built as one-map variants of
    BASE (scripts/sprint2/variant.py: only the map's Tactics change) in two fixed bot folders (incremental builds, ~5 s),
    and play exactly the same games: every field opponent, both sides, on the map. The engine is deterministic, so the
    difference f(theta+) - f(theta-) is a paired comparison;
  - f = mean over the games of win + 0.5 x gem gap / 1000 (gap capped at +-1000);
  - theta += a_k (f+ - f-) / (2 c_k) D, clipped to [0, 1]; c_k = c / (k+1)^0.101, a_k = a / (k+1+A)^0.602, a set after
    the first iteration so that the first step moves theta by about --step (0.05);
  - discrete choices (draft, route, squad) are fixed per run: run the script once per combination.
Guards (printed and written to work/spsa/<tag>/result.json):
  - start theta0 and final theta* evaluated on the field; 4 neighbours of theta* (+-0.03 on two random knobs) must also
    beat theta0 for theta* to be kept;
  - theta* against theta0 on the control field (opponents never used while tuning), paired sign test, p < 0.05 to keep.
Every evaluation is appended to work/spsa/<tag>/log.jsonl; game statistics are deleted after reading.
"""
import argparse
import json
import math
import random
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts' / 'sprint2'))
from variant import apply, map_key  # noqa: E402

KNOBS = [  # name, low, high, C++ suffix
    ('depGems', 10, 60, ''), ('depMidGems', 5, 40, ''), ('lowHp', 0.2, 0.5, 'f'), ('escapeHp', 0.25, 0.6, 'f'),
    ('engage', 1.0, 2.0, 'f'), ('breakRatio', 0.35, 0.8, 'f'), ('midFactor', 0.6, 1.6, 'f'), ('dangerFactor', 0.2, 1.0, 'f'),
]
INTS = {'depGems', 'depMidGems'}


def start_values(base, mp):
    """Knob values the base bot uses on the map: Tactics defaults, then the map's tactics file, then variant blocks."""
    src = ROOT / 'bots' / base / 'src'
    vals = {}
    th = (src / 'maps' / 'tactics.h').read_text()
    for name, *_ in KNOBS:
        m = re.search(r'\b' + name + r'\s*=\s*([0-9.]+)f?', th)
        vals[name] = float(m.group(1))
    w, h, g = map_key(mp)
    cond = f'w == {w} && h == {h} && groups == {g}'
    tc = (src / 'tactics.cpp').read_text()
    m = re.search(r'if \(' + re.escape(cond) + r'\) return (tactics_\w+)\(\);', tc)
    if m:
        fn = m.group(1)
        for f in (src / 'maps').glob('*.h'):
            t = f.read_text()
            if f'inline Tactics {fn}()' in t:
                body = t.split(f'inline Tactics {fn}()', 1)[1]
                for name, *_ in KNOBS:
                    for mm in re.finditer(r't\.' + name + r'\s*=\s*([0-9.]+)f?\s*;', body):
                        vals[name] = float(mm.group(1))
    blk = re.search(r'if \(' + re.escape(cond) + r'\) \{  // .*?\n(.*?)\n', tc)
    if blk:
        for name, *_ in KNOBS:
            for mm in re.finditer(r't\.' + name + r' = ([0-9.]+)f?;', blk.group(1)):
                vals[name] = float(mm.group(1))
    return vals


class Tuner:
    def __init__(self, a):
        self.a = a
        self.dir = ROOT / 'work' / 'spsa' / a.tag
        self.dir.mkdir(parents=True, exist_ok=True)
        self.log = open(self.dir / 'log.jsonl', 'a', encoding='utf-8')
        self.exe = shutil.which('cambc')
        self.start = start_values(a.base, a.map)
        self.ranges = [(n, min(lo, self.start[n]), max(hi, self.start[n]), suf) for n, lo, hi, suf in KNOBS
                       if n in a.knobs]
        self.slots = [f'tune-spsa-{a.tag}-{k}' for k in range(4)]
        base = ROOT / 'bots' / a.base
        for s in self.slots:
            d = ROOT / 'bots' / s
            if not d.exists():
                shutil.copytree(base, d, ignore=shutil.ignore_patterns('.cambc'))
        self.pristine = {f: (base / 'src' / f).read_text() for f in ('tactics.cpp', 'draft.cpp')}
        self.evals = 0

    def theta0(self):
        return [(self.start[n] - lo) / (hi - lo) for n, lo, hi, _ in self.ranges]

    def values(self, theta):
        out = {}
        for (n, lo, hi, _), x in zip(self.ranges, theta):
            v = lo + min(1.0, max(0.0, x)) * (hi - lo)
            out[n] = int(round(v)) if n in INTS else round(v, 3)
        return out

    def write(self, slot, theta):
        d = ROOT / 'bots' / slot
        for f, t in self.pristine.items():
            p = d / 'src' / f
            if p.read_text() != t:
                p.write_text(t)
        vals = self.values(theta)
        sets = [f'{n}={vals[n]}{suf}' for n, _, _, suf in self.ranges] + list(self.a.set)
        if self.a.cycle:
            sets.append('cycle={' + ', '.join('{%s}' % p for p in self.a.cycle.split()) + '}')
        if self.a.spawn_a:
            sets.append(f'spawnA={{{self.a.spawn_a}}}')
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            apply(d, self.a.map, slot, self.a.draft, sets)
        r = subprocess.run([self.exe, 'build', slot, '--release'], cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            sys.exit(f'build failed for {slot}:\n{r.stdout[-2000:]}{r.stderr[-2000:]}')
        return vals

    def play(self, slots, opponents):
        """Every slot against every opponent, both sides, on the map, in one batch. Returns slot -> [(key, win, gap)]."""
        run = self.dir / f'run{self.evals}'
        self.evals += 1
        (run / 'stats').mkdir(parents=True, exist_ok=True)
        lines, jobs = [], []
        pool = ROOT / 'work' / 'pool' / f'{self.a.map}.map26a'
        for s in slots:
            for o in opponents:
                for side in 'AB':
                    A, B = (s, o) if side == 'A' else (o, s)
                    st = run / 'stats' / f'{s}__{o}__{side}.json'
                    rp = run / f'{s}__{o}__{side}.repl26a'
                    lines.append(f"{ROOT / 'bots' / A} {ROOT / 'bots' / B} {pool} {rp} --statistics {st} --json")
                    jobs.append((s, o, side, st))
        man = run / 'manifest.txt'
        man.write_text('\n'.join(lines) + '\n')
        subprocess.run([self.exe, 'run-batch', str(man), '--jobs', str(self.a.jobs), '--release', '--log-limit', '0'],
                       cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        out = {s: [] for s in slots}
        for s, o, side, st in jobs:
            try:
                d = json.load(open(st, encoding='utf-8'))
                me, them = ('teamA', 'teamB') if side == 'A' else ('teamB', 'teamA')
                gems = {t['team']: int(t['submittedGems']) for t in d['teams']}
                win = d['match'].get('outcome') == me
                out[s].append(((o, side), win, gems.get(me, 0) - gems.get(them, 0)))
            except (OSError, ValueError, KeyError):
                out[s].append(((o, side), False, -1000))
        shutil.rmtree(run, ignore_errors=True)
        return out

    @staticmethod
    def f(games):
        return sum((1.0 if w else 0.0) + 0.5 * max(-1000, min(1000, g)) / 1000 for _, w, g in games) / max(1, len(games))

    def evaluate(self, thetas, opponents, label):
        slots = self.slots[:len(thetas)]
        vals = [self.write(s, t) for s, t in zip(slots, thetas)]
        res = self.play(slots, opponents)
        out = []
        for s, t, v in zip(slots, thetas, vals):
            g = res[s]
            rec = dict(label=label, theta=[round(x, 4) for x in t], values=v, f=round(self.f(g), 4),
                       wins=sum(w for _, w, _ in g), games=len(g), detail=[[k[0], k[1], w, gap] for k, w, gap in g],
                       time=time.strftime('%H:%M:%S'))
            self.log.write(json.dumps(rec) + '\n')
            self.log.flush()
            out.append((self.f(g), g))
        return out


def sign_test(better, worse):
    n = better + worse
    return sum(math.comb(n, i) for i in range(better, n + 1)) / 2 ** n if n else 1.0


def paired(g1, g0):
    s = lambda w, gap: (w, gap)
    d0 = {k: s(w, gap) for k, w, gap in g0}
    up = sum(1 for k, w, gap in g1 if s(w, gap) > d0[k])
    dn = sum(1 for k, w, gap in g1 if s(w, gap) < d0[k])
    return up, dn, sign_test(up, dn)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--map', required=True)
    ap.add_argument('--base', default='tune-cand1')
    ap.add_argument('--field', nargs='+', required=True)
    ap.add_argument('--control', nargs='+', required=True)
    ap.add_argument('--knobs', nargs='+', default=[k[0] for k in KNOBS])
    ap.add_argument('--iters', type=int, default=25)
    ap.add_argument('--c', type=float, default=0.1)
    ap.add_argument('--step', type=float, default=0.05)
    ap.add_argument('--draft')
    ap.add_argument('--set', action='append', default=[])
    ap.add_argument('--cycle')
    ap.add_argument('--spawn-a')
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--tag')
    a = ap.parse_args()
    a.tag = a.tag or f'{a.map}-{time.strftime("%H%M%S")}'
    rnd = random.Random(a.seed)
    T = Tuner(a)
    th0 = T.theta0()
    p = len(th0)
    print(f'{a.map}: start {T.values(th0)} (base {a.base}' + (f', draft {a.draft}' if a.draft else '') +
          (f', {a.set}' if a.set else '') + (f', cycle {a.cycle}' if a.cycle else '') + ')', flush=True)
    theta, A, scale = list(th0), max(1, a.iters // 10), None
    for k in range(a.iters):
        ck = a.c / (k + 1) ** 0.101
        D = [rnd.choice((-1, 1)) for _ in range(p)]
        tp = [min(1, max(0, x + ck * d)) for x, d in zip(theta, D)]
        tm = [min(1, max(0, x - ck * d)) for x, d in zip(theta, D)]
        (fp, _), (fm, _) = T.evaluate([tp, tm], a.field, f'iter {k}')
        ghat = (fp - fm) / (2 * ck)
        if scale is None:
            scale = a.step * (A + 1) ** 0.602 / max(abs(ghat), 0.05 / (2 * ck))
        ak = scale / (k + 1 + A) ** 0.602
        theta = [min(1, max(0, x + ak * ghat * d)) for x, d in zip(theta, D)]
        print(f'  iter {k:2}: f+ {fp:+.3f} f- {fm:+.3f}  -> {T.values(theta)}', flush=True)
    # Guards: start vs final vs 4 neighbours on the field, then final vs start on the control field.
    neigh = []
    for _ in range(4):
        t = list(theta)
        for i in rnd.sample(range(p), min(2, p)):
            t[i] = min(1, max(0, t[i] + rnd.choice((-0.03, 0.03))))
        neigh.append(t)
    res = T.evaluate([th0, theta], a.field, 'final field')
    (f0, g0), (f1, g1) = res
    nres = T.evaluate(neigh, a.field, 'neighbours')
    nb = [f for f, _ in nres]
    cres = T.evaluate([th0, theta], a.control, 'control')
    (c0, cg0), (c1, cg1) = cres
    up, dn, pval = paired(cg1, cg0)
    fup, fdn, fp_ = paired(g1, g0)
    keep = f1 > f0 and all(x > f0 for x in nb) and pval < 0.05
    result = dict(map=a.map, base=a.base, draft=a.draft, set=a.set, cycle=a.cycle, start=T.values(th0), final=T.values(theta),
                  field=a.field, control=a.control, f_start=round(f0, 4), f_final=round(f1, 4),
                  field_wins=[sum(w for _, w, _ in g0), sum(w for _, w, _ in g1), len(g1)], field_sign=[fup, fdn, round(fp_, 4)],
                  neighbours=[round(x, 4) for x in nb], control_f=[round(c0, 4), round(c1, 4)],
                  control_wins=[sum(w for _, w, _ in cg0), sum(w for _, w, _ in cg1), len(cg1)], control_sign=[up, dn, round(pval, 4)],
                  keep=keep)
    (T.dir / 'result.json').write_text(json.dumps(result, indent=1))
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
