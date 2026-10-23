#!/usr/bin/env python3
"""What the strong teams do on each map, from official match summaries (.camstat) of engine 1.0.x.

  python3 scripts/sprint2/experts.py "work/sprint2/summaries/*.bin" \
      --meta docs/sprint2/data/experts/meta-top.json docs/sprint2/data/experts/meta-unranked.json \
      [--min-winner-rating 1850] [--maps maps/pool-2026-10-21] [--dumps docs/maps/v100] [--out docs/sprint2/data/experts]

Input: summaries-*.bin files (format of the meta console script: 36-char match id, 8 hex digits of length, bytes),
.camstat files or folders. Each summary is matched to its map by mapHash (sha256 of the .map26a file) and decoded with
scripts/meta (camstat.py, features.py). For the WINNING side of each game it reads the captures (group, round, gems),
deposits (round, size), deaths and the draft, and maps every capture to a camp group of docs/maps/v100/<map>.txt.
Positions and groups are given in the frame of spawn A (a game won by side B is mirrored with the map symmetry), so a
loop can be pasted as the `cycle` of a Tactics file (spawnA = a tile of S in the dump).

With --meta (the summaries-*-meta.json written by the download), only games won by a team rated >= --min-winner-rating
count as expert games, and our own games are compared with them (pace table and one line per game).
Writes, per map, to OUT/<map>.txt (readable), OUT/experts.json (for scripts) and OUT/games.json.gz (every expert game:
captures, deposits, draft, team); OUT/TYPES.txt (gems by group type: elk+, wolf+gem clusters, wolf, clusters alone, golem,
monolith; damage taken from camps and champions) and OUT/FARM.txt (farmed time from championTimelines: share of active
rounds, longest idle stretches, interval between two captures), for the experts, their opponents, us and our opponents:
  - games, winner drafts, median win round and gems;
  - per group (A frame): share of games where the winners capture it, captures per game, first capture round,
    gems per capture, whether it is on our half (closer to S than to E);
  - the opening (first 5 gem captures) and the most frequent ordered loops of 2 to 4 groups among captures 3 to 12;
  - deposits: count, median size, median round of the first one; deaths per game of the winners.
Standard library only (plus scripts/meta).
"""
import argparse
import glob
import hashlib
import json
import os
import re
import statistics as st
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts' / 'meta'))
from camstat import decode_raw  # noqa: E402
from features import extract, DRAFT_NAMES  # noqa: E402

UUID_LEN = 36


def iter_inputs(patterns):
    for pat in patterns:
        for p in sorted(glob.glob(os.path.expanduser(pat))) or [pat]:
            p = Path(p)
            if p.is_dir():
                yield from iter_inputs([str(x) for x in sorted(p.rglob('*')) if x.suffix in ('.bin', '.camstat')])
            elif p.suffix == '.bin':
                data, i = p.read_bytes(), 0
                while i + UUID_LEN + 8 <= len(data):
                    mid = data[i:i + UUID_LEN].decode()
                    n = int(data[i + UUID_LEN:i + UUID_LEN + 8], 16)
                    yield mid, data[i + UUID_LEN + 8:i + UUID_LEN + 8 + n]
                    i += UUID_LEN + 8 + n
            elif p.suffix == '.camstat' and p.exists():
                yield p.stem[-UUID_LEN:], p.read_bytes()


def load_dump(path):
    """Groups of a docs/maps/v100 dump: id -> dict(tiles, center, gems, kinds); plus size, symmetry, spawns."""
    lines = open(path, encoding='utf-8').read().splitlines()
    m = re.match(r'MAP (\d+)x(\d+) sym=(\d+)', lines[0])
    W, H, sym = int(m.group(1)), int(m.group(2)), int(m.group(3))
    groups, grid = {}, []
    for l in lines[1:]:
        g = re.match(r'group (\d+) gems=(\d+) gold=(\d+) respawn=(\d+) :(.*)', l)
        if g:
            mem = [(k, int(x), int(y)) for k, x, y in re.findall(r'([A-Za-z])\((\d+),(\d+)\)', g.group(5))]
            groups[int(g.group(1))] = dict(tiles={(x, y) for _, x, y in mem}, gems=int(g.group(2)), gold=int(g.group(3)),
                                           kinds=''.join(sorted(k for k, _, _ in mem)),
                                           center=(sum(x for _, x, _ in mem) // len(mem), sum(y for _, _, y in mem) // len(mem)))
        elif len(l) == W and len(grid) < H and not l.startswith(('CAMP', 'SETTINGS', 'CHAMP')):
            grid.append(l)
    S = [(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c == 'S']
    E = [(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c == 'E']
    return dict(W=W, H=H, sym=sym, groups=groups, S=S, E=E)


def flip(d, p):
    x, y = p
    return (x if d['sym'] == 1 else d['W'] - 1 - x, y if d['sym'] == 0 else d['H'] - 1 - y)


def group_at(d, p):
    best, bd = None, 99
    for gi, g in d['groups'].items():
        for t in g['tiles']:
            dist = max(abs(t[0] - p[0]), abs(t[1] - p[1]))
            if dist < bd:
                bd, best = dist, gi
    return best if bd <= 2 else None


# Group types, from the camp letters of a docs/maps/v100 dump (W wolf, K elk, G gem cluster, g gold cluster, L golem,
# M monolith): the strongest monster decides, gem clusters only matter next to wolves or alone.
TYPES = ['elk', 'wolf_gems', 'wolf', 'clusters', 'golem', 'monolith', 'other']


def group_type(kinds):
    if 'M' in kinds:
        return 'monolith'
    if 'L' in kinds:
        return 'golem'
    if 'K' in kinds:
        return 'elk'
    if 'W' in kinds:
        return 'wolf_gems' if 'G' in kinds else 'wolf'
    return 'clusters' if kinds else 'other'


# Farmed time (championTimelines: cumulative metrics per champion, one sample per round, run-length encoded). A round
# is active for a champion when it damages camps or champions, heals, collects gems (plus the 5 rounds of the capture
# timer before) or tributes (plus the ceil(gems / 10) rounds of the channel before). Accepts the raw decoded summary
# (metric index, owner = champion id) and the local --statistics JSON (metric name, owner = dict).
TL_METRICS = ['earnedGold', 'spentGold', 'gold', 'gems', 'collectedGems', 'submittedGems', 'saleRefunds', 'kills', 'deaths',
              'assists', 'monsterDamageDone', 'monsterDamageTaken', 'championDamageDone', 'championDamageTaken', 'healingDone',
              'healingReceived', 'shieldingDone']
ACTIVE = ('monsterDamageDone', 'championDamageDone', 'healingDone')


def _series(runs, n):
    out, pos = [], 0
    for r in runs:
        v = float(r['value'])
        out += [v] * r['duration']
        pos += r['duration']
    return (out + [out[-1] if out else 0.0] * n)[:n]


def farm_time(raw, team, rounds):
    """Per side: share of the rounds each champion is active (mean over champions), longest idle stretch (median over
    champions), idle stretches of 30 rounds or more per champion, median interval between two gem captures of a champion,
    and the same share for rounds 0-600. `team`: 0/1 (raw) or 'teamA'/'teamB' (local JSON)."""
    tls = raw.get('championTimelines') or []
    if raw.get('roster') and isinstance(raw['roster'].get('champions', [None])[0], dict) and 'id' in raw['roster']['champions'][0]:
        team_of = {c['id']: c['team'] for c in raw['roster']['champions']}
    else:
        team_of = {}
    per = defaultdict(dict)
    for tl in tls:
        o = tl['owner']
        cid, tm = (o.get('id'), o.get('team')) if isinstance(o, dict) else (o, team_of.get(o))
        if tm != team:
            continue
        m = tl['metric'] if isinstance(tl['metric'], str) else TL_METRICS[tl['metric']]
        per[cid][m] = tl['runs']
    n = max(1, int(rounds))
    shares, shares600, idle_max, idle30, gaps = [], [], [], [], []
    for cid, M in per.items():
        act = [False] * n
        for m in ACTIVE:
            if m in M:
                v = _series(M[m], n)
                for r in range(1, n):
                    if v[r] > v[r - 1]:
                        act[r] = True
        caps = []
        for m, lead in (('collectedGems', None), ('submittedGems', None)):
            if m not in M:
                continue
            v = _series(M[m], n)
            for r in range(1, n):
                if v[r] > v[r - 1]:
                    k = 5 if m == 'collectedGems' else max(1, -(-int(v[r] - v[r - 1]) // 10))
                    for q in range(max(0, r - k), r + 1):
                        act[q] = True
                    if m == 'collectedGems':
                        caps.append(r)
        shares.append(sum(act) / n)
        shares600.append(sum(act[:600]) / min(n, 600))
        longest, cur, long30 = 0, 0, 0
        for a in act[10:]:
            cur = 0 if a else cur + 1
            if cur == 30:
                long30 += 1
            longest = max(longest, cur)
        idle_max.append(longest)
        idle30.append(long30)
        gaps += [b - a for a, b in zip(caps, caps[1:])]
    if not shares:
        return dict(farm=None, farm600=None, idle_max=None, idle30=None, cap_gap=None)
    return dict(farm=round(sum(shares) / len(shares), 3), farm600=round(sum(shares600) / len(shares600), 3),
                idle_max=int(st.median(idle_max)), idle30=round(sum(idle30) / len(idle30), 1),
                cap_gap=int(st.median(gaps)) if gaps else None)


def summarise(d, f, t):
    """Pace of one side of a game: first gem capture, gem captures and deaths before rounds 300/600, deposits; gems and
    gem captures per group type (g_<type>, c_<type>, and before round 600: g600_<type>); damage taken from camps (mdmg)
    and from champions (cdmg), summed over the side's champions."""
    s = f['sides'][t]
    gem = [c for c in s['caps'] if c[3] > 0]
    out = dict(gems=s['gems'], first_cap=gem[0][0] if gem else None,
               caps300=sum(1 for c in gem if c[0] < 300), caps600=sum(1 for c in gem if c[0] < 600), caps=len(gem),
               gems600=sum(c[3] for c in gem if c[0] < 600),
               deaths300=sum(1 for x in s['deaths'] if x[0] < 300), deaths=len(s['deaths']),
               deposits=len(s['deps']), dep_median=int(st.median([v for _, v, _, _ in s['deps']])) if s['deps'] else 0)
    for k in TYPES:
        out[f'g_{k}'] = out[f'c_{k}'] = out[f'g600_{k}'] = 0
    for rnd, target, n, gems, x, y in gem:
        gi = target if target in d['groups'] else group_at(d, (x, y))
        k = group_type(d['groups'][gi]['kinds']) if gi is not None else 'other'
        out[f'g_{k}'] += gems
        out[f'c_{k}'] += 1
        if rnd < 600:
            out[f'g600_{k}'] += gems
    out.update(f.get('farm', {}).get(t) or dict(farm=None, farm600=None, idle_max=None, idle30=None, cap_gap=None))
    out['mdmg'] = int(sum(c['m'].get('monsterDamageTaken', 0) or 0 for c in s['champs']))
    out['cdmg'] = int(sum(c['m'].get('championDamageTaken', 0) or 0 for c in s['champs']))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inputs', nargs='+')
    ap.add_argument('--maps', default=str(ROOT / 'maps' / 'pool-2026-10-21'))
    ap.add_argument('--dumps', default=str(ROOT / 'docs' / 'maps' / 'v100'))
    ap.add_argument('--out', default=str(ROOT / 'docs' / 'sprint2' / 'data' / 'experts'))
    ap.add_argument('--meta', nargs='*', default=[], help='summaries-*-meta.json of the downloads (team names, ratings, our games; optional "label")')
    ap.add_argument('--min-winner-rating', type=float, default=1850)
    a = ap.parse_args()
    US = 'ESILV - Hidden Wolves'
    meta = {}
    for mf in a.meta:
        for m in json.load(open(mf, encoding='utf-8')):
            meta[m['id']] = m
    ours = defaultdict(list)
    by_hash = {hashlib.sha256(p.read_bytes()).hexdigest(): p.stem for p in Path(a.maps).glob('*.map26a')}
    dumps = {}
    games = defaultdict(list)
    seen, bad, unknown = set(), 0, 0
    for mid, data in iter_inputs(a.inputs):
        if mid in seen:
            continue
        seen.add(mid)
        try:
            raw = decode_raw(data)
            f = extract(data, raw)
            f['farm'] = {t: farm_time(raw, t, f['rounds']) for t in (0, 1)}
        except Exception:
            bad += 1
            continue
        name = by_hash.get(f['mapHash'])
        if not name:
            unknown += 1
            continue
        if name not in dumps:
            dumps[name] = load_dump(Path(a.dumps) / f'{name}.txt')
        d = dumps[name]
        g0, g1 = f['sides'][0]['gems'], f['sides'][1]['gems']
        win = 0 if g0 > g1 else 1 if g1 > g0 else None
        mm = meta.get(mid)
        teams = {x['side']: x for x in mm['sides']} if mm else {}
        if mm and mm.get('ours'):
            us_side = 0 if teams.get('a', {}).get('team') == US else 1
            opp = teams.get('ba'[us_side], {})
            ours[name].append(dict(id=mid, label=mm.get('label', 'ranked'), side='ab'[us_side], won=win == us_side, opp=opp.get('team', '?'),
                                   opp_rating=round(opp.get('rating') or 0), rounds=f['rounds'],
                                   us=summarise(d, f, us_side), them=summarise(d, f, 1 - us_side)))
            continue
        if win is None:
            continue
        if mm and (teams.get('ab'[win], {}).get('rating') or 0) < a.min_winner_rating:
            continue
        winner = teams.get('ab'[win], {}).get('team', '?')
        s = f['sides'][win]
        mirror = win == 1
        caps = []
        for rnd, target, n, gems, x, y in s['caps']:
            # target is the camp group id of the dump; mirror it through the group centre for side B
            gi = target if target in d['groups'] else group_at(d, (x, y))
            if mirror and gi is not None:
                gi = group_at(d, flip(d, d['groups'][gi]['center']))
            caps.append((rnd, gi, gems))
        draft = [DRAFT_NAMES[t] for team, t in f['draft'] if team == win]
        games[name].append(dict(id=mid, team=winner, rounds=f['rounds'], gems=s['gems'], opp=f['sides'][1 - win]['gems'], caps=caps,
                                deps=[(r, v) for r, v, _, _ in s['deps']], deaths=len(s['deaths']), draft=draft,
                                pace=summarise(d, f, win), lpace=summarise(d, f, 1 - win)))
    os.makedirs(a.out, exist_ok=True)
    report = {}
    print(f'{len(seen)} summaries, {bad} undecodable, {unknown} on maps outside the pool')
    for name in sorted(games):
        G, d = games[name], dumps[name]
        S0 = d['S'][0] if d['S'] else (0, 0)

        def dist(p, Q):
            return min(max(abs(p[0] - q[0]), abs(p[1] - q[1])) for q in Q) if Q else 0
        per = defaultdict(lambda: dict(games=0, caps=0, first=[], gems=[]))
        openings, loops = Counter(), Counter()
        for g in G:
            gem_caps = [(r, gi, v) for r, gi, v in g['caps'] if gi is not None and v > 0]
            for gi in {gi for _, gi, _ in gem_caps}:
                per[gi]['games'] += 1
            for r, gi, v in gem_caps:
                per[gi]['caps'] += 1
                per[gi]['gems'].append(v)
            firsts = {}
            for r, gi, v in gem_caps:
                firsts.setdefault(gi, r)
            for gi, r in firsts.items():
                per[gi]['first'].append(r)
            seq = [gi for _, gi, _ in gem_caps]
            order = []
            for gi in seq:
                if gi not in order:
                    order.append(gi)
            openings[tuple(order[:5])] += 1
            mid = seq[2:12]
            for L in (2, 3, 4):
                seen_l = set()
                for i in range(len(mid) - L + 1):
                    w = tuple(mid[i:i + L])
                    if len(set(w)) == L and w not in seen_l:
                        seen_l.add(w)
                        loops[w] += 1
        n = len(G)
        rows = []
        for gi, p in sorted(per.items(), key=lambda kv: -kv[1]['caps']):
            grp = d['groups'][gi]
            near = dist(grp['center'], d['S']) <= dist(grp['center'], d['E'])
            rows.append(dict(group=gi, center=grp['center'], kinds=grp['kinds'], gems=grp['gems'], ours=near,
                             share=round(p['games'] / n, 2), caps_per_game=round(p['caps'] / n, 2),
                             first_round=int(st.median(p['first'])) if p['first'] else None,
                             gems_per_cap=int(st.median(p['gems'])) if p['gems'] else 0))
        deps = [v for g in G for _, v in g['deps']]
        first_dep = [g['deps'][0][0] for g in G if g['deps']]
        drafts = Counter(', '.join(g['draft']) for g in G)
        teams = Counter(g['team'] for g in G)
        keys = ['first_cap', 'caps300', 'caps600', 'gems600', 'caps', 'deaths300', 'deaths', 'deposits', 'dep_median', 'gems']

        def med(rows, k):
            v = [r[k] for r in rows if r[k] is not None]
            return round(st.median(v)) if v else None
        pace = {'experts (winners)': {k: med([g['pace'] for g in G], k) for k in keys},
                'their opponents': {k: med([g['lpace'] for g in G], k) for k in keys}}
        O = ours.get(name, [])
        for lab in sorted({o['label'] for o in O}):
            for label, rr in (('won', [o['us'] for o in O if o['won'] and o['label'] == lab]),
                              ('lost', [o['us'] for o in O if not o['won'] and o['label'] == lab])):
                if rr:
                    pace[f'us {lab} {label} ({len(rr)})'] = {k: med(rr, k) for k in keys}
        # Gems per group type: experts, their opponents, and our games by label (us and our opponents).
        def type_row(rows):
            tot = sum(r['gems600'] for r in rows) or 1
            allg = sum(sum(r[f'g_{k}'] for k in TYPES) for r in rows) or 1
            return dict(n=len(rows), share={k: round(sum(r[f'g_{k}'] for r in rows) / allg, 3) for k in TYPES},
                        share600={k: round(sum(r[f'g600_{k}'] for r in rows) / tot, 3) for k in TYPES},
                        caps_per_game={k: round(sum(r[f'c_{k}'] for r in rows) / max(1, len(rows)), 2) for k in TYPES},
                        gems_per_game={k: round(sum(r[f'g_{k}'] for r in rows) / max(1, len(rows)), 1) for k in TYPES},
                        mdmg=int(st.median([r['mdmg'] for r in rows])) if rows else 0,
                        cdmg=int(st.median([r['cdmg'] for r in rows])) if rows else 0)
        # Farmed time: medians over games (each game: mean share over the side's champions, see farm_time).
        def farm_row(rows):
            def m(k, r=3):
                v = [x[k] for x in rows if x.get(k) is not None]
                return round(st.median(v), r) if v else None
            return dict(n=len(rows), farm=m('farm'), farm600=m('farm600'), idle_max=m('idle_max', 0), idle30=m('idle30', 1),
                        cap_gap=m('cap_gap', 0))
        farm = {'experts (winners)': farm_row([g['pace'] for g in G]), 'their opponents': farm_row([g['lpace'] for g in G])}
        for lab in sorted({o['label'] for o in O}):
            farm[f'us {lab}'] = farm_row([o['us'] for o in O if o['label'] == lab])
            farm[f'opp of us {lab}'] = farm_row([o['them'] for o in O if o['label'] == lab])
        types = {'experts (winners)': type_row([g['pace'] for g in G]), 'their opponents': type_row([g['lpace'] for g in G])}
        for lab in sorted({o['label'] for o in O}):
            types[f'us {lab}'] = type_row([o['us'] for o in O if o['label'] == lab])
            types[f'opp of us {lab}'] = type_row([o['them'] for o in O if o['label'] == lab])
        info = dict(map=name, games=n, spawnA=list(S0), sym=d['sym'], types=types, farm=farm,
                    median_round=int(st.median(g['rounds'] for g in G)), median_gems=int(st.median(g['gems'] for g in G)),
                    median_opp=int(st.median(g['opp'] for g in G)), deaths_per_game=round(sum(g['deaths'] for g in G) / n, 2),
                    deposits_per_game=round(len(deps) / n, 1), deposit_median=int(st.median(deps)) if deps else 0,
                    first_deposit_round=int(st.median(first_dep)) if first_dep else None,
                    drafts=drafts.most_common(5), teams=teams.most_common(8), pace=pace, ours=O, groups=rows,
                    openings=[(list(k), v) for k, v in openings.most_common(5)],
                    loops=[(list(k), v) for k, v in loops.most_common(8)])
        report[name] = info
        out = [f'# {name}: {n} games won by teams rated >= {a.min_winner_rating:.0f} (patch 1.0.2), frame of spawn A {tuple(S0)}, sym {d["sym"]}',
               f'median win round {info["median_round"]}, gems {info["median_gems"]} vs {info["median_opp"]}, '
               f'winner deaths/game {info["deaths_per_game"]}, deposits/game {info["deposits_per_game"]} '
               f'(median {info["deposit_median"]} gems, first at round {info["first_deposit_round"]})',
               'teams: ' + ', '.join(f'{k} ({v})' for k, v in info['teams']),
               'drafts: ' + ' | '.join(f'{k} ({v})' for k, v in info['drafts']), '',
               'pace (medians)                 ' + ' '.join(f'{k:>10}' for k in keys)]
        for label, row in pace.items():
            out.append(f'{label[:30]:30} ' + ' '.join(f'{str(row[k]):>10}' for k in keys))
        for o in O:
            u = o['us']
            out.append(f"  {o['label']:12} {o['id'][:8]} side {o['side']} {'WIN ' if o['won'] else 'LOSS'} vs {o['opp']}{' (%d)' % o['opp_rating'] if o['opp_rating'] else ''}: "
                       f"{u['gems']}-{o['them']['gems']} in {o['rounds']} rounds, first cap {u['first_cap']} (them {o['them']['first_cap']}), "
                       f"caps<600 {u['caps600']} (them {o['them']['caps600']}), deaths {u['deaths']} (them {o['them']['deaths']})")
        out += ['', 'gems by group type (share of all gem captures; per game: gems and captures; median damage taken from camps '
                    'and from champions)',
                f"{'':30} " + ' '.join(f'{k:>16}' for k in TYPES) + f"{'camp dmg':>10}{'champ dmg':>10}"]
        for label, r in types.items():
            out.append(f'{label[:24] + " (" + str(r["n"]) + ")":30} ' +
                       ' '.join(f"{100 * r['share'][k]:4.0f}% {r['gems_per_game'][k]:5.0f}/{r['caps_per_game'][k]:4.1f}" for k in TYPES) +
                       f"{r['mdmg']:>10}{r['cdmg']:>10}")
        out += ['', 'farmed time (medians over games; active = damaging camps or champions, healing, capturing, tributing)',
                f"{'':30} {'active':>7} {'act<600':>8} {'longest idle':>13} {'idle>=30/champ':>15} {'capture gap':>12}"]
        for label, r in farm.items():
            out.append(f'{label[:24] + " (" + str(r["n"]) + ")":30} ' + (f"{100 * r['farm']:6.0f}% {100 * r['farm600']:7.0f}% {r['idle_max']:13} "
                       f"{r['idle30']:15} {str(r['cap_gap']):>12}" if r['farm'] is not None else '   -'))
        out += ['',
               'group  center     kinds        gems  side   share  caps/game  first  gems/cap']
        for r in rows[:14]:
            out.append(f"g{r['group']:<5} {str(tuple(r['center'])):10} {r['kinds'][:12]:12} {r['gems']:5}  {'ours ' if r['ours'] else 'their'}  "
                       f"{r['share']:5.2f}  {r['caps_per_game']:9.2f}  {str(r['first_round']):>5}  {r['gems_per_cap']:8}")
        out.append('')
        out.append('openings (order of the first 5 groups taken): ' + ' | '.join(f"{'-'.join('g' + str(x) for x in k)} ({v})" for k, v in info['openings']))
        out.append('loops (captures 3-12): ' + ' | '.join(f"{'-'.join('g' + str(x) for x in k)} ({v})" for k, v in info['loops']))
        out.append('cycle for a Tactics file (group centres, frame of spawn A): ' +
                   (', '.join('{%d, %d}' % tuple(d['groups'][x]['center']) for x in info['loops'][0][0]) if info['loops'] else '-'))
        open(Path(a.out) / f'{name}.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
        print(f'{name:24} {n:3} games, opening {info["openings"][0] if info["openings"] else "-"}')
    json.dump(report, open(Path(a.out) / 'experts.json', 'w', encoding='utf-8'), indent=1)
    # One line per map: expert pace against ours (all our games of the map, the last label first).
    lines = ['# Pace of the winners rated >= %.0f against ours, per map (medians; gems600 = gems captured before round 600)'
             % a.min_winner_rating, '',
             f"{'map':22} {'games':>5}  {'who':24} {'n':>3} {'first':>5} {'caps600':>7} {'gems600':>7} {'caps':>5} "
             f"{'deaths':>6} {'deps':>5} {'dep_sz':>6} {'gems':>5}"]
    for name, info in sorted(report.items(), key=lambda kv: kv[0]):
        rows = [('experts', info['games'], info['pace']['experts (winners)'])]
        for lab in sorted({o['label'] for o in info['ours']}, reverse=True):
            rr = [o['us'] for o in info['ours'] if o['label'] == lab]
            keys = rr[0].keys() if rr else []
            med = {k: (round(st.median([r[k] for r in rr if r[k] is not None])) if any(r[k] is not None for r in rr) else None)
                   for k in keys}
            won = sum(o['won'] for o in info['ours'] if o['label'] == lab)
            rows.append((f'us {lab} ({won}/{len(rr)} won)', len(rr), med))
        for i, (who, n, r) in enumerate(rows):
            lines.append(f"{name if i == 0 else '':22} {info['games'] if i == 0 else '':>5}  {who:24} {n:>3} {str(r['first_cap']):>5} "
                         f"{r['caps600']:>7} {r['gems600']:>7} {r['caps']:>5} {r['deaths']:>6} {r['deposits']:>5} {r['dep_median']:>6} {r['gems']:>5}")
    open(Path(a.out) / 'OVERVIEW.txt', 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    # One line per map and side: share of the gems from elk groups (and the other types), camp damage taken.
    lines = ['# Gems by group type per map: experts (winners >= %.0f), their opponents, us and our opponents per label.' % a.min_winner_rating,
             '# Shares of all captured gems; damage = median per game, summed over the side\'s champions.', '',
             f"{'map':22} {'who':30} {'n':>3} " + ' '.join(f'{k:>9}' for k in TYPES) + f"{'gems/g':>8}{'camp dmg':>9}{'champ dmg':>10}"]
    for name, info in sorted(report.items()):
        for i, (who, r) in enumerate(info['types'].items()):
            lines.append(f"{name if i == 0 else '':22} {who[:30]:30} {r['n']:>3} " + ' '.join(f"{100 * r['share'][k]:8.0f}%" for k in TYPES) +
                         f"{sum(r['gems_per_game'].values()):8.0f}{r['mdmg']:9}{r['cdmg']:10}")
    open(Path(a.out) / 'TYPES.txt', 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    # Farmed time per map: experts, their opponents, us and our opponents per label (our good server maps marked *).
    good = {'00swirl', '00eight', '00pilgrimage', '00expanse', '01boss_battle', '01elk_arena'}
    lines = ['# Farmed time per map (medians over games). active = share of the rounds a champion damages camps or champions,',
             '# heals, captures (with the 5 timer rounds) or tributes (with the channel rounds), mean over the side\'s champions;',
             '# longest idle = longest stretch without any of that (median over champions); idle>=30 = such stretches of 30',
             '# rounds or more per champion; capture gap = median rounds between two gem captures of the same champion.',
             '# * = one of our good maps on the server.', '',
             f"{'map':22} {'who':30} {'n':>3} {'active':>7} {'act<600':>8} {'longest idle':>13} {'idle>=30':>9} {'cap gap':>8}"]
    for name, info in sorted(report.items()):
        for i, (who, r) in enumerate(info['farm'].items()):
            if r['farm'] is None:
                continue
            lines.append(f"{(name + (' *' if name in good else '')) if i == 0 else '':22} {who[:30]:30} {r['n']:>3} {100 * r['farm']:6.0f}% "
                         f"{100 * r['farm600']:7.0f}% {r['idle_max']:13} {r['idle30']:9} {str(r['cap_gap']):>8}")
    open(Path(a.out) / 'FARM.txt', 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    # Every game, for imitators and calibration: captures (round, group in the A frame, gems), deposits (round, gems).
    import gzip
    with gzip.open(Path(a.out) / 'games.json.gz', 'wt', encoding='utf-8') as fh:
        json.dump({m: [{k: g[k] for k in ('id', 'team', 'draft', 'rounds', 'gems', 'opp', 'caps', 'deps', 'deaths')} for g in G]
                   for m, G in games.items()}, fh)


if __name__ == '__main__':
    main()
