import re, glob, os, sys
from collections import deque
OLD = {'W': (22, 90), 'K': (36, 160), 'G': (24, 0), 'g': (0, 35), 'M': (200, 300)}
NEW = {'W': (4, 40), 'K': (15, 90), 'G': (7, 0), 'g': (0, 20), 'M': (200, 300)}
def bfs(grid, starts, H, W):
    d = {s: 0 for s in starts}; q = deque(starts)
    while q:
        x, y = q.popleft()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                nx, ny = x + dx, y + dy
                if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in d and grid[ny][nx] not in '#oAE':
                    d[(nx, ny)] = d[(x, y)] + 1; q.append((nx, ny))
    return d
only = sys.argv[2].split(',') if len(sys.argv) > 2 else None
for f in sorted(glob.glob(sys.argv[1] + '/*.txt')):
    m = os.path.basename(f)[:-4]
    if only and m not in only: continue
    L = open(f).read().splitlines()
    W, H = map(int, re.match(r'MAP (\d+)x(\d+)', L[0]).groups())
    grid = [l for l in L if len(l) == W and not l.startswith('group') and not l.startswith('MAP')][:H]
    S = [(x, y) for y in range(H) for x in range(W) if grid[y][x] == 'S']
    E = [(x, y) for y in range(H) for x in range(W) if grid[y][x] == 'E']
    Alt = [(x, y) for y in range(H) for x in range(W) if grid[y][x] == 'A']
    g2 = [r.replace('E', '.') for r in grid]; dS = bfs(g2, S, H, W)
    g3 = [r.replace('S', '.').replace('E', 'S') for r in grid]; dE = bfs([r.replace('S','.') for r in [l.replace('E','.') for l in grid]], E, H, W)
    adj = [(x+dx, y+dy) for (x, y) in Alt for dx in (-1,0,1) for dy in (-1,0,1) if 0<=x+dx<W and 0<=y+dy<H and grid[y+dy][x+dx] not in '#oAE']
    dA = bfs([r.replace('E','.') for r in grid], adj, H, W)
    gs = []
    for l in L:
        mm = re.match(r'group (\d+) gems=(\d+) gold=(\d+) respawn=(\d+) : (.*)', l)
        if not mm: continue
        mem = [(k, int(a), int(b)) for k, a, b in re.findall(r'([A-Za-z])\((\d+),(\d+)\)', mm.group(5))]
        kinds = ''.join(sorted(k for k, _, _ in mem)); resp = int(mm.group(4))
        go = sum(OLD[k][0] for k, _, _ in mem); gn = sum(NEW[k][0] for k, _, _ in mem)
        an = sum(NEW[k][1] for k, _, _ in mem)
        ds = min(dS.get((x, y), 999) for _, x, y in mem); de = min(dE.get((x, y), 999) for _, x, y in mem)
        da = min(dA.get((x, y), 999) for _, x, y in mem)
        cx = sum(x for _, x, _ in mem) // len(mem); cy = sum(y for _, _, y in mem) // len(mem)
        gs.append(dict(id=int(mm.group(1)), kinds=kinds, go=go, gn=gn, an=an, resp=resp, ds=ds, de=de, da=da, c=(cx, cy)))
    mine = [g for g in gs if g['ds'] <= g['de'] and g['gn'] > 0]
    oldrank = sorted(mine, key=lambda g: -g['go'] / g['resp'])
    newrank = sorted(mine, key=lambda g: -g['gn'] / g['resp'])
    print(f"== {m} : groupes a gemmes de notre cote ({len(mine)}), classes par gemmes/round de reapparition (nouvelles valeurs)")
    for g in newrank[:7]:
        print(f"   g{g['id']:<3d} {g['kinds']:13s} centre {str(g['c']):9s} {g['go']:4d}->{g['gn']:3d} gemmes, {g['gn']/g['resp']:.2f}/round (avant {g['go']/g['resp']:.2f}, rang {oldrank.index(g)+1}), spawn {g['ds']:3d} pas, autel {g['da']:3d}, adversaire {g['de']:3d}")
