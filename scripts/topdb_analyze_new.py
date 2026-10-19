#!/usr/bin/env python3
"""Engine 0.0.3 version of topdb_analyze.py: reads map layouts from docs/maps/new (expanse2 / interlock2 / rushbait_v2 mapped to their files).
How does a team play a map? Aggregates decoded replays (work/topdb/decoded).

Usage: python3 scripts/topdb_analyze.py MAP "TEAM NAME" [--since 2026-10-15T00:00] [--json OUT]

Everything is normalised to the team's own point of view: when it played side B,
positions and camp groups are mirrored through the map symmetry so that the
report reads as if it always started from spawn A (the "S" tiles of docs/maps).
"""
import argparse, collections, json, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CH = ['ryth', 'vesper', 'vendetta', 'cassi', 'issac', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi']
DRAFT = ['ryth', 'vesper', 'vendetta', 'C&I', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi']
FAM = ['monster', 'power', 'durability', 'treasure', 'jungle', 'home', 'bruiser']
STAT = ['str', 'foc', 'hp']


def item_name(i):
    f, r = divmod(i, 6)
    s, e = divmod(r, 2)
    return f"{FAM[f]}-{STAT[s]}{'*' if e else ''}"


NEW = {'expanse2': 'expanse', 'interlock2': 'interlock', 'rushbait_v2': 'rushbait-v2'}


class MapInfo:
    def __init__(self, name):
        lines = (ROOT / 'docs' / 'maps' / 'new' / (NEW.get(name, name) + '.txt')).read_text().splitlines()
        head = lines[0].split()
        self.w, self.h = map(int, head[1].split('x'))
        self.sym = int(head[2].split('=')[1])
        self.groups = []
        i = 1
        while lines[i].startswith('group'):
            parts = lines[i].split(':')
            meta = parts[0].split()
            spawns = []
            for tok in parts[1].split():
                xy = tok[2:-1].split(',')
                spawns.append((int(xy[0]), int(xy[1])))
            self.groups.append({'gems': int(meta[2].split('=')[1]), 'gold': int(meta[3].split('=')[1]), 'spawns': spawns,
                                'kinds': ''.join(t[0] for t in parts[1].split())})
            i += 1
        self.grid = lines[i:i + self.h]
        self.tile_group = {}
        for g, grp in enumerate(self.groups):
            for p in grp['spawns']:
                self.tile_group[p] = g
        self.altars = [(x, y) for y, row in enumerate(self.grid) for x, c in enumerate(row) if c == 'A']
        self.mirror_group = {}
        for g, grp in enumerate(self.groups):
            m = {self.mirror(p) for p in grp['spawns']}
            for g2, grp2 in enumerate(self.groups):
                if set(grp2['spawns']) == m:
                    self.mirror_group[g] = g2

    def mirror(self, p):
        x, y = p
        if self.sym == 0:
            return (self.w - 1 - x, y)
        if self.sym == 1:
            return (x, self.h - 1 - y)
        return (self.w - 1 - x, self.h - 1 - y)

    def label(self, g):
        grp = self.groups[g]
        cx = sum(p[0] for p in grp['spawns']) // len(grp['spawns'])
        cy = sum(p[1] for p in grp['spawns']) // len(grp['spawns'])
        return f"g{g}[{grp['kinds']}@{cx},{cy} {grp['gems']}gem]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('map')
    ap.add_argument('team')
    ap.add_argument('--since', default='2026-10-15T00:00')
    ap.add_argument('--json')
    a = ap.parse_args()
    mi = MapInfo(a.map)
    cat = {}
    for line in (ROOT / 'work/topdb/catalog.jsonl').read_text().splitlines():
        r = json.loads(line)
        cat[r['match']] = r
    games = []
    for f in (ROOT / 'work/topdb/decoded').glob('*.json'):
        r = cat.get(f.stem)
        if not r or r['map'] != a.map or r['created'] < a.since or a.team not in (r['teamA'], r['teamB']):
            continue
        games.append((r, json.loads(f.read_text())))
    print(f"{a.map} / {a.team}: {len(games)} decoded games")
    if not games:
        return

    drafts = collections.Counter()
    wins = 0
    cap_seq = collections.Counter()
    cap_first = collections.defaultdict(list)
    farm = collections.defaultdict(collections.Counter)      # type -> group -> hits (round <= 250)
    capt_by = collections.defaultdict(collections.Counter)   # type -> group -> captures
    dep_sizes = collections.defaultdict(list)
    dep_altar = collections.Counter()
    recall_hp = collections.defaultdict(list)
    builds = collections.defaultdict(collections.Counter)
    first_items = collections.defaultdict(list)
    pvp = collections.Counter()
    deaths = collections.Counter()
    rounds = []
    captures_total = []
    open_moves = collections.defaultdict(collections.Counter)  # type -> first group attacked
    for r, d in games:
        side = 0 if r['teamA'] == a.team else 1
        mirror = side == 1
        norm_g = (lambda g: mi.mirror_group.get(g, g)) if mirror else (lambda g: g)
        win = (r['winner'] == 'A') == (side == 0)
        wins += win
        rounds.append(d['final_round'])
        drafts['+'.join(sorted(DRAFT[p] for p in (r['draftA'] if side == 0 else r['draftB'])))] += 1
        champs = {c['id']: c for c in d['champs']}
        idx = {c['id']: i for i, c in enumerate(d['champs'])}
        frames = {fr[0]: fr[1] for fr in d['frames']}
        camp_group = {}
        for cid, ctype, x, y, hp in d['camps']:
            g = mi.tile_group.get((x, y))
            if g is not None:
                camp_group[cid] = g
        mine = {cid for cid, c in champs.items() if c['team'] == side}
        # captures
        seq = []
        for rnd, team, g in d['caps']:
            if team != side:
                continue
            ng = norm_g(g)
            seq.append(ng)
            if len(seq) <= 3:
                cap_first[len(seq)].append((rnd, ng))
            who = [CH[champs[c]['type']] for (gr, c, inc, gold, kind) in d['gains'] if gr == rnd and kind == 2 and c in mine]
            for w in who:
                capt_by[w][ng] += 1
        captures_total.append(len(seq))
        cap_seq[tuple(seq[:4])] += 1
        # attacks
        first_seen = set()
        for rnd, actor, kind, fx, fy, tx, ty, slot, tk, tid in d['acts']:
            if actor not in mine:
                if kind in (5, 6) and tk == 1 and tid in mine:
                    pvp['taken_hits'] += 1
                continue
            t = CH[champs[actor]['type']]
            if kind in (5, 6) and tk == 2 and tid in camp_group and rnd <= 250:
                g = norm_g(camp_group[tid])
                farm[t][g] += 1
                if actor not in first_seen:
                    first_seen.add(actor)
                    open_moves[t][g] += 1
            if kind in (5, 6) and tk == 1:
                pvp['dealt_hits'] += 1
                pvp[f'dealt_{t}'] += 1
            if kind == 11:
                fr = frames.get(rnd)
                if fr and idx[actor] < len(fr) and fr[idx[actor]]:
                    s = fr[idx[actor]]
                    recall_hp[t].append(s[2] / max(1, s[3]))
        for rnd, team, actor, amount in d['deps']:
            if team != side:
                continue
            t = CH[champs[actor]['type']] if actor in champs else '?'
            dep_sizes[t].append(amount)
            fr = frames.get(rnd)
            if fr and actor in idx and fr[idx[actor]]:
                p = (fr[idx[actor]][0], fr[idx[actor]][1])
                if mirror:
                    p = mi.mirror(p)
                best = min(mi.altars, key=lambda q: max(abs(q[0] - p[0]), abs(q[1] - p[1]))) if mi.altars else None
                dep_altar[best] += 1
        per_type_items = collections.defaultdict(list)
        for rnd, cid, i, dlt in d['items']:
            if cid in mine and dlt > 0 and i % 2 == 0:
                per_type_items[CH[champs[cid]['type']]] += [item_name(i)] * dlt
        for t, seqi in per_type_items.items():
            first_items[t].append(seqi[:15])
            for it in seqi:
                builds[t][it] += 1
        for rnd, cid, lost, killer, kind in d['deaths']:
            if cid in mine:
                deaths['ours'] += 1
            else:
                deaths['theirs'] += 1
    n = len(games)
    print(f"win {wins}/{n}  median rounds {statistics.median(rounds)}  captures/game {statistics.mean(captures_total):.1f}  deaths/game ours {deaths['ours']/n:.1f} theirs {deaths['theirs']/n:.1f}")
    print('drafts: ' + '; '.join(f'{k} x{v}' for k, v in drafts.most_common(4)))
    for k in (1, 2, 3):
        c = collections.Counter(g for _, g in cap_first[k])
        rr = sorted(x for x, _ in cap_first[k])
        print(f"capture #{k}: median round {rr[len(rr)//2] if rr else '-'}  groups " + ', '.join(f'{mi.label(g)} x{v}' for g, v in c.most_common(3)))
    print('first 4 captures: ' + ' | '.join(f"{'>'.join(f'g{g}' for g in s)} x{v}" for s, v in cap_seq.most_common(4)))
    print('opening (first camp attacked) by champion:')
    for t, c in open_moves.items():
        print(f'   {t:8s} ' + ', '.join(f'{mi.label(g)} x{v}' for g, v in c.most_common(3)))
    print('camp hits by champion, rounds <= 250 (share):')
    for t, c in farm.items():
        tot = sum(c.values())
        print(f'   {t:8s} ' + ', '.join(f'{mi.label(g)} {v*100//tot}%' for g, v in c.most_common(5)))
    print('captures by champion:')
    for t, c in capt_by.items():
        print(f'   {t:8s} {sum(c.values())/n:.1f}/game: ' + ', '.join(f'g{g} x{v}' for g, v in c.most_common(5)))
    print('deposit sizes: ' + '; '.join(f"{t} n={len(v)/n:.1f}/game median {statistics.median(v)}" for t, v in dep_sizes.items()))
    print('altars used: ' + ', '.join(f'{k} x{v}' for k, v in dep_altar.most_common(4)))
    print('recall health fraction: ' + '; '.join(f"{t} median {statistics.median(v):.2f} (n={len(v)})" for t, v in recall_hp.items() if v))
    print('builds (shard share):')
    for t, c in builds.items():
        tot = sum(c.values())
        common = collections.Counter(tuple(s[:10]) for s in first_items[t]).most_common(1)
        print(f'   {t:8s} ' + ', '.join(f'{k} {v*100//tot}%' for k, v in c.most_common(4)) + f"  | typical first 10: {' '.join(common[0][0]) if common else ''}")
    print(f"PvP hits per game: dealt {pvp['dealt_hits']/n:.0f}, taken {pvp['taken_hits']/n:.0f}")
    if a.json:
        Path(a.json).write_text(json.dumps({'map': a.map, 'team': a.team, 'games': n}, indent=1))


if __name__ == '__main__':
    main()
