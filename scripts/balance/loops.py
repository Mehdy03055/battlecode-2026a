import re, sys, itertools
from collections import deque
NEW = {'W': (4, 40, 1350), 'K': (15, 90, 2400), 'G': (7, 0, 500), 'g': (0, 20, 500), 'M': (200, 300, 20000)}
OLD = {'W': (22, 90, 1350), 'K': (36, 160, 2400), 'G': (24, 0, 500), 'g': (0, 35, 500), 'M': (200, 300, 20000)}
f, dps = sys.argv[1], float(sys.argv[2])
L = open(f).read().splitlines()
W, H = map(int, re.match(r'MAP (\d+)x(\d+)', L[0]).groups())
grid = [l for l in L if len(l) == W and not l.startswith(('group', 'MAP'))][:H]
def bfs(starts):
    d = {s: 0 for s in starts}; q = deque(starts)
    while q:
        x, y = q.popleft()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                n = (x + dx, y + dy)
                if 0 <= n[0] < W and 0 <= n[1] < H and n not in d and grid[n[1]][n[0]] not in '#oAE':
                    d[n] = d[(x, y)] + 1; q.append(n)
    return d
S = [(x, y) for y in range(H) for x in range(W) if grid[y][x] == 'S']
E = [(x, y) for y in range(H) for x in range(W) if grid[y][x] == 'E']
dS, dE = bfs(S), bfs(E)
gs = []
for l in L:
    mm = re.match(r'group (\d+) gems=\d+ gold=\d+ respawn=(\d+) : (.*)', l)
    if not mm: continue
    mem = [(k, int(a), int(b)) for k, a, b in re.findall(r'([A-Za-z])\((\d+),(\d+)\)', mm.group(3))]
    tiles = [(x, y) for _, x, y in mem]
    g = dict(id=int(mm.group(1)), kinds=''.join(sorted(k for k, _, _ in mem)), resp=int(mm.group(2)), tiles=tiles,
             gn=sum(NEW[k][0] for k, _, _ in mem), go=sum(OLD[k][0] for k, _, _ in mem), hp=sum(NEW[k][2] for k, _, _ in mem),
             ds=min(dS.get(t, 999) for t in tiles), de=min(dE.get(t, 999) for t in tiles))
    if g['gn'] > 0 and g['ds'] <= g['de'] + 2: gs.append(g)
for g in gs: g['field'] = bfs(g['tiles'])
def dist(a, b): return max(0, min(a['field'].get(t, 999) for t in b['tiles']) - 1)
def best(key):
    out = []
    for n in (1, 2, 3, 4):
        for combo in itertools.combinations(range(len(gs)), n):
            first = combo[0]
            for perm in itertools.permutations(combo[1:]):
                order = (first,) + perm
                travel = sum(dist(gs[order[i]], gs[order[(i + 1) % n]]) for i in range(n)) if n > 1 else 0
                work = sum(gs[i]['hp'] / dps + 5 for i in order)
                period = max(travel + work, max(gs[i]['resp'] for i in order))
                gems = sum(gs[i][key] for i in order)
                out.append((gems / period, period, travel + work, [f"g{gs[i]['id']}" for i in order]))
    out.sort(key=lambda r: -r[0])
    seen, res = set(), []
    for r in out:
        k = tuple(sorted(r[3]))
        if k in seen: continue
        seen.add(k); res.append(r)
    return res
for key, lab in (('go', 'valeurs actuelles'), ('gn', 'nouvelles valeurs')):
    print(f"-- {lab}, DPS d'equipe {dps:.0f}")
    for r in best(key)[:4]:
        print(f"   {r[0]:.2f} gemmes/round  boucle {' -> '.join(r[3])}  periode {r[1]:.0f} (tour {r[2]:.0f})")
if len(sys.argv) > 3:
    byid = {f"g{g['id']}": i for i, g in enumerate(gs)}
    for spec in sys.argv[3:]:
        order = [byid[x] for x in spec.split(',') if x in byid]
        if len(order) != len(spec.split(',')): print('   (groupe absent)', spec); continue
        n = len(order)
        travel = sum(dist(gs[order[i]], gs[order[(i + 1) % n]]) for i in range(n)) if n > 1 else 0
        work = sum(gs[i]['hp'] / dps + 5 for i in order)
        period = max(travel + work, max(gs[i]['resp'] for i in order))
        print(f"   boucle {spec}: periode {period:.0f}, {sum(gs[i]['go'] for i in order)/period:.2f} -> {sum(gs[i]['gn'] for i in order)/period:.2f} gemmes/round  (spawn: {[gs[i]['ds'] for i in order]})")
