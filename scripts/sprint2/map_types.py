#!/usr/bin/env python3
"""Elk maps and wolf maps (E37): which kind of camp group the gems come from, per map.

  python3 scripts/sprint2/map_types.py [--out docs/sprint2/data/map-types.txt] [--dps 60]

Sources:
  - docs/sprint2/data/experts/TYPES.txt: share of the captured gems per group type (elk = any group with an elk;
    wolf_gems = wolves with gem clusters; wolf = wolves without gem clusters; clusters = gem/gold clusters alone; golem;
    monolith) for the experts (winners >= 1850, patch 1.0.2) and for us (every "us ranked..." line, pooled by games);
  - docs/sprint2/data/server/unranked-v6*-results.txt: our unranked games per version (wins, gems, theirs);
  - docs/maps/v100/<map>.txt: the groups of our half (closer to our spawn S than to E, by walking distance).
Type of a map: "loups" when the experts take 40 % or more of their gems on wolf groups (wolf_gems + wolf), "mixte" from
25 % to 40 %, otherwise the dominant type ("élans", "monolithe", "amas").
Yield of a group type (our half, median over its groups): gems per champion-round for a party of 1 or 2 champions dealing
--dps each per round: kill time (health / party dps) + 5 rounds of capture + the walk from the nearest other group of
our half (walking distance, walls and holes), all multiplied by the party size; damage taken per gem: the monsters hit
until they die, killed in the order that minimises the damage (sequential bound of the bot, 0.8 allowance).
"""
import argparse
import collections
import glob
import re
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TYPES = ['elk', 'wolf_gems', 'wolf', 'clusters', 'golem', 'monolith', 'other']
STATS = {'W': (1350, 20), 'K': (2400, 60), 'G': (120, 0), 'g': (120, 0), 'L': (5000, 120), 'M': (20000, 200)}


def read_types():
    out = collections.defaultdict(dict)
    cur = None
    for line in open(ROOT / 'docs/sprint2/data/experts/TYPES.txt', encoding='utf-8'):
        if not line.strip() or line.startswith('#') or line.startswith('map '):
            continue
        if not line.startswith(' '):
            cur = line.split()[0]
            line = line[len(cur):]
        m = re.match(r'\s*(.+?)\s{2,}(\d+)\s+' + r'\s+'.join([r'(\d+)%'] * 7) + r'\s+(\d+)\s+(\d+)\s+(\d+)', line)
        if not m or cur is None:
            continue
        who, n = m.group(1).strip(), int(m.group(2))
        shares = [int(m.group(3 + i)) for i in range(7)]
        out[cur][who] = dict(n=n, shares=dict(zip(TYPES, shares)), gems=int(m.group(10)), camp=int(m.group(11)),
                             champ=int(m.group(12)))
    return out


def group_type(kinds):
    if 'M' in kinds:
        return 'monolith'
    if 'L' in kinds:
        return 'golem'
    if 'K' in kinds:
        return 'elk'
    if 'W' in kinds:
        return 'wolf_gems' if 'G' in kinds else 'wolf'
    return 'clusters'


def load_map(mp):
    lines = open(ROOT / 'docs/maps/v100' / f'{mp}.txt', encoding='utf-8').read().splitlines()
    W, H = map(int, re.match(r'MAP (\d+)x(\d+)', lines[0]).groups())
    team = int(re.search(r'teamsize=(\d+)', lines[0]).group(1))
    groups, grid = {}, []
    for l in lines[1:]:
        g = re.match(r'group (\d+) gems=(\d+) gold=(\d+) respawn=(\d+) :(.*)', l)
        if g:
            mem = [(k, int(x), int(y)) for k, x, y in re.findall(r'([A-Za-z])\((\d+),(\d+)\)', g.group(5))]
            groups[int(g.group(1))] = dict(members=mem, gems=int(g.group(2)), respawn=int(g.group(4)),
                                           kinds=''.join(sorted(k for k, _, _ in mem)))
        elif len(l) == W and len(grid) < H and not l.startswith(('CAMP', 'SETTINGS', 'CHAMP')):
            grid.append(l)
    return W, H, team, groups, grid


def bfs(grid, W, H, sources):
    INF = 10 ** 9
    dist = [[INF] * W for _ in range(H)]
    q = collections.deque()
    for x, y in sources:
        dist[y][x] = 0
        q.append((x, y))
    while q:
        x, y = q.popleft()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                nx, ny = x + dx, y + dy
                if 0 <= nx < W and 0 <= ny < H and dist[ny][nx] == INF and grid[ny][nx] not in '#oAE':
                    dist[ny][nx] = dist[y][x] + 1
                    q.append((nx, ny))
    return dist


def seq_damage(members, dps):
    hs = sorted(((STATS[k][0], STATS[k][1]) for k, _, _ in members if STATS[k][1] > 0), key=lambda m: m[0] / m[1])
    t = dmg = 0.0
    for h, s in hs:
        t += h / dps
        dmg += s * t
    return 0.8 * dmg


def unranked():
    res = collections.defaultdict(lambda: collections.defaultdict(list))
    for f in sorted(glob.glob(str(ROOT / 'docs/sprint2/data/server/unranked-v6*-results.txt'))):
        v = re.search(r'unranked-(v\d+)-', f).group(1)
        for line in open(f, encoding='utf-8'):
            p = line.strip().split('|')
            if len(p) < 7 or p[0] == 'opponent':
                continue
            res[p[1]][v].append((p[3] == 'win', int(p[4]), int(p[5])))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=str(ROOT / 'docs/sprint2/data/map-types.txt'))
    ap.add_argument('--dps', type=float, default=60.0)
    a = ap.parse_args()
    types = read_types()
    unr = unranked()
    rows, yields = [], collections.defaultdict(lambda: collections.defaultdict(list))
    for f in sorted(glob.glob(str(ROOT / 'docs/maps/v100/*.txt'))):
        mp = Path(f).stem
        if mp not in types:
            continue
        W, H, team, groups, grid = load_map(mp)
        S = [(x, y) for y, r in enumerate(grid) for x, c in enumerate(r) if c == 'S']
        E = [(x, y) for y, r in enumerate(grid) for x, c in enumerate(r) if c == 'E']
        dS, dE = bfs(grid, W, H, S), bfs(grid, W, H, E)
        walk = lambda d, g: min(min(d[y + dy][x + dx] for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                                    if 0 <= x + dx < W and 0 <= y + dy < H) for _, x, y in g['members'])
        ours = {i: g for i, g in groups.items() if walk(dS, g) <= walk(dE, g)}
        dist_g = {i: bfs(grid, W, H, [(x, y) for _, x, y in g['members']]) for i, g in ours.items()}
        comp = collections.Counter()
        for i, g in ours.items():
            t = group_type(g['kinds'])
            comp[t] += g['gems']
            hp = sum(STATS[k][0] for k, _, _ in g['members'] if STATS[k][1] > 0)
            near = [walk(dist_g[j], g) for j in ours if j != i]
            hop = min(near) if near else walk(dS, g)
            hop = hop if hop < 10 ** 8 else walk(dS, g)
            if not g['gems']:
                yields[t]['gold_only'].append(1)
                continue
            for k in (1, 2):
                dps = k * a.dps
                rounds = k * ((hp + 120 * sum(1 for kk, _, _ in g['members'] if STATS[kk][1] == 0)) / dps + 5 + hop)
                yields[t][f'gpr{k}'].append(g['gems'] / max(1.0, rounds))
                yields[t][f'dmg{k}'].append(seq_damage(g['members'], dps) / max(1, g['gems']))
                yields[t]['g1000'].append(1000 * g['gems'] / max(1, hp)) if k == 1 and hp else None
            yields[t]['n'].append(1)
        ex = types[mp].get('experts (winners)')
        us = [v for who, v in types[mp].items() if who.startswith('us ranked')]
        nu = sum(v['n'] for v in us)
        ush = {t: sum(v['shares'][t] * v['n'] for v in us) / nu for t in TYPES} if nu else None
        exw = ex['shares']['wolf_gems'] + ex['shares']['wolf']
        if exw >= 40:
            kind = 'loups'
        elif exw >= 25:
            kind = 'mixte'
        else:
            dom = max(('elk', 'clusters', 'golem', 'monolith'), key=lambda t: ex['shares'][t])
            kind = {'elk': 'élans', 'clusters': 'amas', 'golem': 'golem', 'monolith': 'monolithe'}[dom]
        rows.append((kind, -exw, mp, team, ex, exw, ush, nu, comp, unr.get(mp, {})))
    order = {'loups': 0, 'mixte': 1, 'élans': 2, 'amas': 3, 'golem': 4, 'monolithe': 5}
    rows.sort(key=lambda r: (order[r[0]], r[1], r[2]))
    out = ['# Elk maps and wolf maps (scripts/sprint2/map_types.py, E37).',
           '# experts: share of the gems on wolf groups (wolf_gems + wolf), elk groups, clusters alone, golem, monolith (TYPES.txt,',
           '#   winners >= 1850, patch 1.0.2, n games); us: every "us ranked" line of TYPES.txt pooled (n games);',
           '# our half: gems on offer per group type (W = wolves, W+G = wolves with gem clusters, K = elk groups, C = clusters alone);',
           '# unranked: our wins / games and mean gems us-them per version (docs/sprint2/data/server/unranked-v6*-results.txt).',
           '', f"{'map':22} {'type':10} {'ch':>2} | {'experts: wolf  elk clust golem mono':37} | {'us ranked: wolf  elk  (n)':26} | "
           f"{'our half: W  W+G    K    C':27} | unranked"]
    for kind, _, mp, team, ex, exw, ush, nu, comp, ur in rows:
        s = ex['shares']
        e = f"{exw:4}% {s['elk']:4}% {s['clusters']:4}% {s['golem']:4}% {s['monolith']:4}% (n {ex['n']:2})"
        u = (f"{ush['wolf_gems'] + ush['wolf']:4.0f}% {ush['elk']:4.0f}% (n {nu:2})" if ush else f"{'-':>22}")
        c = f"{comp['wolf']:4} {comp['wolf_gems']:4} {comp['elk']:4} {comp['clusters']:4}"
        un = ' '.join(f"{v} {sum(w for w, _, _ in L)}/{len(L)} {st.mean(x for _, x, _ in L):.0f}-{st.mean(y for _, _, y in L):.0f}"
                      for v, L in sorted(ur.items()))
        out.append(f"{mp:22} {kind:10} {team:2} | {e:37} | {u:26} | {c:>27} | {un}")
    out += ['', f'Yield per group type on our half (all 37 maps, median over groups; party dps {a.dps:.0f} per champion; '
            'gems per champion-round with the walk from the nearest other group of our half and 5 rounds of capture; '
            'damage taken per gem):',
            '(groups without gems, gold only, left out of the medians and counted in "gold only")',
            f"  {'type':10} {'groups':>6} {'gold only':>9} {'gems/1000 hp':>12} {'gems/champ-round solo':>22} {'pair':>6} {'damage/gem solo':>16} {'pair':>6}"]
    for t in ('wolf', 'wolf_gems', 'elk', 'clusters', 'golem', 'monolith'):
        y = yields.get(t)
        if not y:
            continue
        g1000 = f"{st.median(y['g1000']):.1f}" if y['g1000'] else '-'
        out.append(f"  {t:10} {len(y['n']):6} {len(y['gold_only']):9} {g1000:>12} {st.median(y['gpr1']):22.3f} {st.median(y['gpr2']):6.3f} "
                   f"{st.median(y['dmg1']):16.0f} {st.median(y['dmg2']):6.0f}")
    text = '\n'.join(out) + '\n'
    print(text)
    Path(a.out).write_text(text, encoding='utf-8')


if __name__ == '__main__':
    main()
