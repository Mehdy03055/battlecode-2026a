import re, glob, os, sys
OLD = {'W': (22, 90), 'K': (36, 160), 'G': (24, 0), 'g': (0, 35), 'M': (200, 300)}
NEW = {'W': (4, 40), 'K': (15, 90), 'G': (7, 0), 'g': (0, 20), 'M': (200, 300)}
NAME = {'W': 'loup', 'K': 'elan', 'G': 'amas gemmes', 'g': 'amas or', 'M': 'monolithe'}
rows = []
for f in sorted(glob.glob(sys.argv[1] + '/*.txt')):
    m = os.path.basename(f)[:-4]
    lines = open(f).read().splitlines()
    hdr = lines[0]
    groups = []
    for l in lines[1:]:
        mm = re.match(r'group (\d+) gems=(\d+) gold=(\d+) respawn=(\d+) : (.*)', l)
        if not mm: continue
        mem = re.findall(r'([A-Za-z])\((\d+),(\d+)\)', mm.group(5))
        kinds = [k for k, _, _ in mem]
        go = sum(OLD[k][0] for k in kinds); au = sum(OLD[k][1] for k in kinds)
        assert go == int(mm.group(2)) and au == int(mm.group(3)), (m, l)
        gn = sum(NEW[k][0] for k in kinds); an = sum(NEW[k][1] for k in kinds)
        groups.append(dict(id=int(mm.group(1)), kinds=kinds, go=go, gn=gn, ao=au, an=an, resp=int(mm.group(4))))
    # potential income per round = sum(gems / respawn), whole map
    po = sum(g['go'] / g['resp'] for g in groups); pn = sum(g['gn'] / g['resp'] for g in groups)
    ao = sum(g['ao'] / g['resp'] for g in groups); an = sum(g['an'] / g['resp'] for g in groups)
    by = {}
    for g in groups:
        for k in g['kinds']:
            by.setdefault(k, [0, 0])
            by[k][0] += OLD[k][0] / g['resp']; by[k][1] += NEW[k][0] / g['resp']
    share = {NAME[k]: round(100 * v[1] / pn) for k, v in by.items() if v[1] > 0}
    shareo = {NAME[k]: round(100 * v[0] / po) for k, v in by.items() if v[0] > 0}
    best = sorted(groups, key=lambda g: -g['gn'])[:3]
    rows.append((m, hdr, po, pn, ao, an, shareo, share, [(g['id'], g['go'], g['gn'], ''.join(sorted(g['kinds']))) for g in best]))
for r in rows:
    m, hdr, po, pn, ao, an, so, s, best = r
    print(f"{m:12s} {hdr[4:]:28s} gemmes/round {po:6.2f} -> {pn:5.2f} ({100*pn/po:3.0f}%)  or/round {ao:6.1f} -> {an:5.1f} ({100*an/ao:3.0f}%)  ratio or/gemme {ao/po:4.1f} -> {an/pn:4.1f}")
    print(f"             parts avant {so}")
    print(f"             parts apres {s}  meilleurs groupes {best}")

# projection: median game length today x (old potential / new potential); fast = twice today's efficiency
med = {'ambush':590,'collision':735,'contest':2000,'corners':535,'eight':639,'elkring':576,'expanse':506,'fragment':747,
       'interlock':662,'lanes':459,'monolith':436,'packs':533,'pilgrimage':816,'rows':380,'rushbait-v2':658,'stampede':714,'swirl':582}
print()
for r in rows:
    m, hdr, po, pn = r[0], r[1], r[2], r[3]
    R = med[m]; e = (1000 / R) / (po / 2)
    same = R * po / pn
    print(f"{m:12s} aujourd'hui {R:5d} rounds, efficacite {100*e:3.0f}% du potentiel ; meme efficacite -> {same:6.0f} rounds ; efficacite x2 -> {same/2:6.0f} ; gemmes au round 2000 (meme eff.) {min(1000, 2000*e*pn/2):5.0f}")
