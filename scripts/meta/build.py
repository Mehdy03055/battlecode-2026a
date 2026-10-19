"""Build step: features -> per-map dataset, interface (meta.html) and feed for the bot (meta_feed.json/.h)."""
import json
import math
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from features import BODY_NAMES, DRAFT_NAMES, FEATURES_VERSION, PACE_ROUNDS, extract
from store import ROOT, WORK

HERE = Path(__file__).resolve().parent
FAMILIES = ['Monster', 'Power', 'Durability', 'Treasure', 'Jungle', 'Home', 'Bruiser']
STATS = ['Strength', 'Focus', 'Health']
ITEM_NAMES = [f'{f} {k}' for f in FAMILIES for k in ('Shard of Strength', 'Emblem of Strength', 'Shard of Focus',
                                                     'Emblem of Focus', 'Shard of Health', 'Emblem of Health')]
CONSUMABLES = ['Teleport Crystal', 'Control Ward', 'Altar Lock', 'Teleport Scroll']
ENDS = ['gems', 'tiebreak_gems', 'tiebreak_gold', 'tiebreak_kills', 'other']

# Strategy labels. The thresholds are shown in the interface; change them here (see README).
COHESION = ['Groupés', 'Binômes', 'Dispersés']      # champion positions: largest group, champions with an ally near
FIGHT = ['Agressif', 'Opportuniste', 'Farm']        # share of damage dealt to champions, kills
BANK = ['Petits dépôts', 'Dépôts moyens', 'Gros sacs']  # mean gems per deposit
THRESHOLDS = {'squad': 0.7, 'pairs': 0.6, 'near': 5, 'aggroShare': 0.25, 'aggroKills': 10, 'farmShare': 0.08, 'farmKills': 2,
              'smallDeposit': 45, 'bigDeposit': 100}


def cohesion_label(co, pr):
    if co is None:
        return None
    return 0 if co >= THRESHOLDS['squad'] else 1 if pr >= THRESHOLDS['pairs'] else 2


def fight_label(pvp, kills):
    if pvp is None:
        return None
    if pvp >= THRESHOLDS['aggroShare'] or kills >= THRESHOLDS['aggroKills']:
        return 0
    if pvp < THRESHOLDS['farmShare'] and kills <= THRESHOLDS['farmKills']:
        return 2
    return 1


def bank_label(size):
    if size is None:
        return None
    return 0 if size < THRESHOLDS['smallDeposit'] else 1 if size <= THRESHOLDS['bigDeposit'] else 2


def add_arguments(p, defaults_only=False):
    if not defaults_only:
        p.add_argument('--hours', type=float, default=0, help='only matches of the last N hours (default: everything)')
        p.add_argument('--since', help='ISO date instead of --hours')
        p.add_argument('--min-rating', type=float, default=0, help='both teams rated at least this')
        p.add_argument('--kinds', type=lambda s: s.split(','), default=['ranked'])
        p.add_argument('--our-team', default='Hidden Wolves', help='our team (part of its name), for the "Nous" tab')
    p.add_argument('--map-version', choices=['latest', 'all'], default='latest',
                   help='latest (default): only the current version of each map')
    p.add_argument('--out', default=str(WORK / 'meta.html'))
    p.add_argument('--feed-min-rating', type=float, default=1800,
                   help='the feed for the bot learns from teams rated at least this (default 1800)')
    p.add_argument('--feed-out', help='also copy meta_feed.h here, e.g. bots/wolves-alex/src/meta_feed.h')


# ---- map geometry -------------------------------------------------------------------------------

def mirror_point(x, y, w, h, sym):
    if sym == 0:
        return w - 1 - x, y
    if sym == 1:
        return x, h - 1 - y
    return w - 1 - x, h - 1 - y


def load_map_doc(name):
    """docs/maps/new/<name>.txt (current pool) written by the map dumper: size, symmetry, groups."""
    for folder in ('new', ''):
        p = ROOT / 'docs' / 'maps' / folder / f'{name.replace("_", "-")}.txt'
        if p.exists():
            lines = p.read_text().splitlines()
            head = lines[0].split()
            w, h = map(int, head[1].split('x'))
            sym = int(head[2].split('=')[1])
            team = int(head[3].split('=')[1]) if len(head) > 3 and head[3].startswith('teamsize') else None
            groups, fp, idx = [], 0, 1
            grid = [line for line in lines[1:] if not line.startswith('group')][:h]
            for line in lines[1:]:
                if not line.startswith('group'):
                    break
                meta, camps = line.split(':', 1)
                pts = []
                for tok in camps.split():
                    x, y = map(int, tok[2:-1].split(','))
                    pts.append((x, y))
                    fp = (fp + idx * (x * 97 + y + 1)) % 1000000007
                    idx += 1
                fields = dict(kv.split('=') for kv in meta.split()[2:])
                groups.append({'cx': round(sum(p[0] for p in pts) / len(pts), 1), 'cy': round(sum(p[1] for p in pts) / len(pts), 1),
                               'gems': int(fields.get('gems', 0)), 'gold': int(fields.get('gold', 0)),
                               'kinds': ''.join(t[0] for t in camps.split()), 'pts': pts})
            return {'w': w, 'h': h, 'sym': sym, 'teamSize': team, 'groups': groups, 'fp': fp, 'source': str(p.relative_to(ROOT)),
                    'grid': grid if len(grid) == h and all(len(r) == w for r in grid) else None}
    return None


def map_geometry(name, w, h, observed):
    """Group centres and mirror pairs. `observed`: {group: [(x, y), ...]} capture positions from summaries.
    Uses the docs file when it agrees with what the summaries show, else infers everything from the summaries."""
    doc = load_map_doc(name)
    if doc and doc['w'] == w and doc['h'] == h and observed:
        near = total = 0
        for g, pts in observed.items():
            for x, y in pts[:20]:
                total += 1
                if g < len(doc['groups']) and min(max(abs(x - px), abs(y - py)) for px, py in doc['groups'][g]['pts']) <= 2:
                    near += 1
        if total and near / total < 0.9:
            doc = None  # the map was edited since the docs were dumped
    if doc and doc['w'] == w and doc['h'] == h:
        centres = {g: (grp['cx'], grp['cy']) for g, grp in enumerate(doc['groups'])}
        sym = doc['sym']
        geo = {'groups': [[grp['cx'], grp['cy'], grp['gems']] for grp in doc['groups']], 'sym': sym, 'fp': doc['fp'],
               'count': len(doc['groups']), 'teamSize': doc['teamSize'], 'source': doc['source'], 'grid': doc['grid']}
    else:
        if not observed:
            return None
        centres = {g: (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)) for g, pts in observed.items()}
        best = None
        for s in (0, 1, 2):
            err = 0
            for g, (x, y) in centres.items():
                mx, my = mirror_point(x, y, w, h, s)
                err += min(max(abs(mx - cx), abs(my - cy)) for cx, cy in centres.values())
            if best is None or err < best[0]:
                best = (err, s)
        sym = best[1]
        n = max(centres) + 1
        geo = {'groups': [[round(centres[g][0], 1), round(centres[g][1], 1), None] if g in centres else None for g in range(n)],
               'sym': sym, 'fp': 0, 'count': None, 'teamSize': None, 'source': 'summaries', 'grid': None}
    mirror = {}
    for g, (x, y) in centres.items():
        mx, my = mirror_point(x, y, w, h, sym)
        mirror[g] = min(centres, key=lambda k: max(abs(centres[k][0] - mx), abs(centres[k][1] - my)))
    geo['mirror'] = [mirror.get(g, g) for g in range(len(geo['groups']))]
    return geo


def spawn_tile(grid):
    """A tile of spawn A ('S' in docs/maps/new), the reference of the spawn-A frame."""
    if not grid:
        return None
    for y, row in enumerate(grid):
        x = row.find('S')
        if x >= 0:
            return [x, y]
    return None


# ---- dataset ------------------------------------------------------------------------------------

def _f(v, nd=2):
    return None if v is None else round(v, nd)


def cohesion(champs, bodies):
    """From champion positions every 10 rounds (rounds 20 to 1000): mean share of the team in its largest
    group (champions within `near` tiles of one another), and share of champions with an ally that close."""
    near = THRESHOLDS['near']
    buckets = defaultdict(list)
    for c in champs:
        for b, (x, y) in (c.get('pos') or {}).items():
            if int(b) >= 2:
                buckets[int(b)].append((x, y))
    group, paired = [], []
    for pts in buckets.values():
        if len(pts) < max(2, (bodies + 1) // 2):
            continue
        close = [sum(1 for q in pts if q is not p and max(abs(p[0] - q[0]), abs(p[1] - q[1])) <= near) for p in pts]
        group.append((1 + max(close)) / len(pts))
        paired.append(sum(1 for k in close if k) / len(pts))
    if len(group) < 5:
        return None, None
    return statistics.mean(group), statistics.mean(paired)


def side_summary(sd, rounds, mirror):
    """Strategy features of one side from its feature record."""
    champs = sd['champs']
    m = lambda key: sum((c['m'].get(key) or 0) for c in champs)
    gem_caps = [c for c in sd['caps'] if c[3] > 0]
    co, pr = cohesion(champs, sd['bodies'])
    deps = sd['deps']
    cd, md = m('championDamageDone'), m('monsterDamageDone')
    pvp = cd / (cd + md) if cd + md > 0 else None
    kills = len(sd['kills'])
    cons = lambda key, i: sum(c[key].get(str(i), 0) for c in champs)
    tb, tl = cons('cons', 0), cons('left', 0)
    sb, sl = cons('cons', 3), cons('left', 3)
    lb, ll = cons('cons', 2), cons('left', 2)
    opening = []
    for c in gem_caps:
        g = mirror[c[1]] if mirror is not None and c[1] < len(mirror) else c[1]
        if g not in opening:
            opening.append(g)
        if len(opening) == 3:
            break
    ds = statistics.mean(d[1] for d in deps) if deps else None
    x = {
        'b': sd['bodies'], 'cp': len(gem_caps), 'ca': len(sd['caps']),
        'fc': sd['caps'][0][0] if sd['caps'] else None, 'fg': gem_caps[0][0] if gem_caps else None, 'co': _f(co), 'pr': _f(pr),
        'dp': len(deps), 'ds': _f(ds, 1), 'fd': deps[0][0] if deps else None,
        'k': kills, 'de': len(sd['deaths']), 'fk': sd['kills'][0][0] if sd['kills'] else None,
        'gl': sum(d[3] for d in sd['deaths']), 'pv': _f(pvp), 'cd': round(cd), 'md': round(md),
        'tb': tb, 'tu': tb - tl, 'sb': sb, 'su': sb - sl, 'lb': lb, 'lu': lb - ll, 'cw': cons('cons', 1),
        'wd': round(100 * sd['wards'] / max(1, rounds), 1), 'cwd': sd['cwards'],
        'ge': m('earnedGold'), 'gs': m('spentGold'), 'gu': m('gold'),
        'p': sd['pace'], 'r5': sd['reach500'], 'op': opening,
    }
    x['st'] = [cohesion_label(co, pr), fight_label(pvp, kills), bank_label(ds)]
    return x


def champ_rows(sd, side_index):
    rows = []
    for c in sd['champs']:
        mm = c['m']
        shards = {k: v for k, v in c['items'].items() if int(k) % 2 == 0}
        seq = []
        for rnd, item, qty in c['buys']:
            if item % 2 == 0:
                seq += [item] * max(1, qty)
            if len(seq) >= 10:
                break
        cons = lambda i: c['cons'].get(str(i), 0)
        left = lambda i: c['left'].get(str(i), 0)
        rows.append({
            'i': side_index, 'c': c['type'], 'k': mm.get('kills', 0), 'de': mm.get('deaths', 0), 'a': mm.get('assists', 0),
            'eg': mm.get('earnedGold', 0), 'sg': mm.get('spentGold', 0), 'ug': mm.get('gold', 0),
            'cd': round(mm.get('championDamageDone', 0)), 'md': round(mm.get('monsterDamageDone', 0)),
            'ct': round(mm.get('championDamageTaken', 0)), 'he': round(mm.get('healingDone', 0)), 'sh': round(mm.get('shieldingDone', 0)),
            'gs': mm.get('submittedGems', 0), 'gc': mm.get('collectedGems', 0),
            'tb': cons(0), 'tu': cons(0) - left(0), 'sb': cons(3), 'su': cons(3) - left(3), 'lb': cons(2), 'cw': cons(1),
            'it': {k: v for k, v in shards.items()}, 'em': [it for _, it in c['combos']][:6], 'b10': seq[:10],
            'fb': c['buys'][0][0] if c['buys'] else None, 'fdth': c['firstDeath'],
        })
    return rows


def load_features(store, matches):
    feats = store.all_features(FEATURES_VERSION)
    redone = 0
    for m in matches:
        if m['id'] in feats or store.summary_status(m['id']) != 'ok':
            continue
        data = store.load_summary(m['id'])
        if data:
            feats[m['id']] = extract(data)
            store.save_features(m['id'], FEATURES_VERSION, feats[m['id']])
            redone += 1
    if redone:
        store.commit()
        print(f'  re-extracted {redone} summaries (features version {FEATURES_VERSION})')
    return feats


def dataset(store, args):
    since = ''
    if getattr(args, 'since', None):
        since = args.since
    elif getattr(args, 'hours', 0):
        since = (datetime.now(timezone.utc) - timedelta(hours=args.hours)).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    matches = store.matches(since=since, min_rating=args.min_rating, kinds=args.kinds, our_team=args.our_team)
    if not matches:
        raise SystemExit('No match in the local database for these filters: run `meta.py catalog` first.')
    if args.map_version == 'latest':
        latest = {}
        for m in matches:
            if m['map'] not in latest or m['created'] > latest[m['map']][0]:
                latest[m['map']] = (m['created'], m['map_id'])
        matches = [m for m in matches if latest[m['map']][1] == m['map_id']]
    feats = load_features(store, matches)

    map_names = sorted({m['map'] for m in matches})
    map_index = {n: i for i, n in enumerate(map_names)}
    dims, observed = {}, defaultdict(lambda: defaultdict(list))
    for m in matches:
        f = feats.get(m['id'])
        if f:
            dims[m['map']] = (f['w'], f['h'])
            for sd in f['sides']:
                for cap in sd['caps']:
                    if len(observed[m['map']][cap[1]]) < 40:
                        observed[m['map']][cap[1]].append((cap[4], cap[5]))
    maps = []
    for name in map_names:
        doc = load_map_doc(name)
        w, h = dims.get(name) or ((doc['w'], doc['h']) if doc else (None, None))
        geo = map_geometry(name, w, h, observed.get(name)) if w else None
        rows = [m for m in matches if m['map'] == name]
        maps.append({'name': name, 'id': rows[0]['map_id'], 'w': w, 'h': h,
                     'groups': geo['count'] if geo else (len(doc['groups']) if doc else None),
                     'fp': geo['fp'] if geo else (doc['fp'] if doc else 0),
                     'sym': geo['sym'] if geo else (doc['sym'] if doc else None),
                     'teamSize': (geo or {}).get('teamSize') or (doc['teamSize'] if doc else None),
                     'geom': geo['groups'] if geo else None, 'mirror': geo['mirror'] if geo else None,
                     'grid': geo['grid'] if geo else None, 'spawnA': spawn_tile(geo['grid'] if geo else None),
                     'geoSource': geo['source'] if geo else None, 'n': len(rows)})

    teams, team_index = [], {}

    def team(tid, name):
        if tid not in team_index:
            team_index[tid] = len(teams)
            teams.append({'id': tid, 'name': name})
        return team_index[tid]

    out_matches, sides, champs = [], [], []
    t0 = min(m['created'] for m in matches)
    for m in sorted(matches, key=lambda r: r['created']):
        mi = len(out_matches)
        created = datetime.fromisoformat(m['created'].replace('Z', '+00:00'))
        end = m['end_reason'] if m['end_reason'] in ENDS else 'other'
        out_matches.append([map_index[m['map']], int(created.timestamp() // 60), m['rounds'], ENDS.index(end)])
        f = feats.get(m['id'])
        geo = maps[map_index[m['map']]]
        for s, (me, opp) in enumerate((('a', 'b'), ('b', 'a'))):
            result = m[f'{me}_result']
            row = {'m': mi, 's': s, 't': team(m[f'{me}_id'], m[f'{me}_name']), 'r': round(m[f'{me}_rating'] or 0),
                   'o': team(m[f'{opp}_id'], m[f'{opp}_name']), 'or': round(m[f'{opp}_rating'] or 0),
                   'w': 1 if result == 'win' else 0 if result == 'loss' else 0.5, 'g': m[f'{me}_score'] or 0,
                   'og': m[f'{opp}_score'] or 0, 'd': json.loads(m[f'{me}_draft']), 'od': json.loads(m[f'{opp}_draft']), 'x': None}
            if f:
                sd = f['sides'][s]
                mirror = geo['mirror'] if s == 1 else None
                row['x'] = side_summary(sd, f['rounds'], mirror)
                champs += champ_rows(sd, len(sides))
            sides.append(row)
    return {
        'generated': datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),
        'window': [t0, max(m['created'] for m in matches)], 'minRating': args.min_rating, 'kinds': args.kinds,
        'ourTeam': args.our_team,
        'names': {'draft': DRAFT_NAMES, 'body': BODY_NAMES, 'items': ITEM_NAMES, 'families': FAMILIES, 'stats': STATS,
                  'cons': CONSUMABLES, 'ends': ENDS, 'cohesion': COHESION, 'fight': FIGHT, 'bank': BANK, 'pace': PACE_ROUNDS,
                  'thresholds': THRESHOLDS},
        'maps': maps, 'teams': teams, 'matches': out_matches, 'sides': sides, 'champs': champs,
    }


# ---- feed for the bot ---------------------------------------------------------------------------

def expected(r, ro):
    return 1 / (1 + 10 ** ((ro - r) / 400))


def wilson_low(wins, n, z=1.96):
    if n == 0:
        return 0
    p = wins / n
    return (p + z * z / (2 * n) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def feed(data, min_rating):
    out = {'generated': data['generated'], 'minRating': min_rating, 'maps': []}
    champs_by_side = defaultdict(list)
    for c in data['champs']:
        champs_by_side[c['i']].append(c)
    for mi, mp in enumerate(data['maps']):
        top = [(i, s) for i, s in enumerate(data['sides']) if data['matches'][s['m']][0] == mi and s['r'] >= min_rating]
        if not top:
            continue
        comps = defaultdict(list)
        for i, s in top:
            comps[tuple(sorted(s['d']))].append(s)
        # Best composition: wins above what the two ratings predict (Elo), shrunk towards 0 for small samples,
        # so that one strong team playing one composition does not win the vote alone.
        min_n = max(8, len(top) // 50)
        score = lambda v: sum(x['w'] - expected(x['r'], x['or']) for x in v) / (len(v) + 15)
        eligible = [k for k, v in comps.items() if len(v) >= min_n]
        popular = max(comps, key=lambda k: len(comps[k]))
        best = max(eligible, key=lambda k: score(comps[k])) if eligible else popular

        def pick_order(key):
            pos = defaultdict(list)
            for s in comps[key]:
                for k, p in enumerate(s['d']):
                    pos[p].append(k)
            return sorted(key, key=lambda p: statistics.mean(pos[p]))
        games = comps[best]
        order = pick_order(best)
        champ_stats = []
        for p in range(len(DRAFT_NAMES)):
            with_p = [s for _, s in top if p in s['d']]
            if with_p:
                champ_stats.append({'champion': DRAFT_NAMES[p], 'draft': p, 'pick': round(len(with_p) / len(top), 3),
                                    'win': round(statistics.mean(s['w'] for s in with_p), 3),
                                    'vsExpected': round(statistics.mean(s['w'] - expected(s['r'], s['or']) for s in with_p), 3),
                                    'n': len(with_p)})
        champ_stats.sort(key=lambda r: -r['pick'])
        winners = [(i, s) for i, s in top if s['w'] == 1 and s['x']]
        style = {}
        if winners:
            xs = [s['x'] for _, s in winners]
            co = [x['co'] for x in xs if x['co'] is not None]
            ds = [x['ds'] for x in xs if x['ds'] is not None]
            style = {'sample': len(xs), 'squad': _f(statistics.median(co)) if co else None,
                     'depositGems': round(statistics.median(ds)) if ds else None,
                     'tpCrystals': _f(statistics.mean(x['tu'] for x in xs)), 'tpScrolls': _f(statistics.mean(x['su'] for x in xs)),
                     'altarLocks': _f(statistics.mean(x['lb'] for x in xs)),
                     'firstCapture': statistics.median([x['fg'] for x in xs if x['fg'] is not None] or [0]),
                     'pace': [round(statistics.median(x['p'][k] for x in xs if x['p'])) if any(x['p'] for x in xs) else None
                              for k in range(len(PACE_ROUNDS))]}
            openings = Counter(tuple(x['op']) for x in xs if len(x['op']) == 3)
            if openings and mp['geom']:
                route, count = openings.most_common(1)[0]
                style['opening'] = {'groups': list(route), 'share': round(count / len(xs), 2),
                                    'centres': [mp['geom'][g][:2] if g < len(mp['geom']) and mp['geom'][g] else None for g in route]}
            builds = {}
            for i, s in winners:
                for c in champs_by_side[i]:
                    builds.setdefault(c['c'], []).append(c)
            style['builds'] = {}
            for body, rows in builds.items():
                shards = Counter()
                for c in rows:
                    for it, q in c['it'].items():
                        shards[int(it)] += q
                total = sum(shards.values()) or 1
                seqs = Counter(tuple(c['em'][:2]) for c in rows if len(c['em']) >= 2)
                style['builds'][BODY_NAMES[body]] = {
                    'sample': len(rows),
                    'shards': [[ITEM_NAMES[it], round(q / total, 2)] for it, q in shards.most_common(4)],
                    'firstEmblems': [ITEM_NAMES[it] for it in seqs.most_common(1)[0][0]] if seqs else [],
                    'tpCrystals': _f(statistics.mean(c['tu'] for c in rows)),
                }
        out['maps'].append({
            'map': mp['name'], 'mapId': mp['id'], 'w': mp['w'], 'h': mp['h'], 'groups': mp['groups'], 'fp': mp['fp'],
            'sample': len(top), 'spawnA': mp.get('spawnA'),
            'draft': [DRAFT_NAMES[p] for p in order], 'draftIds': list(order),
            'draftGames': len(games), 'draftWin': round(statistics.mean(s['w'] for s in games), 3),
            'draftVsExpected': round(statistics.mean(s['w'] - expected(s['r'], s['or']) for s in games), 3),
            'popular': [DRAFT_NAMES[p] for p in pick_order(popular)], 'popularIds': pick_order(popular),
            'popularGames': len(comps[popular]), 'popularWin': round(statistics.mean(s['w'] for s in comps[popular]), 3),
            'champions': champ_stats, 'style': style,
        })
    return out


def feed_header(fd):
    lines = ['#pragma once',
             f'// Generated by scripts/meta/meta.py build on {fd["generated"]}: what teams rated >= {fd["minRating"]:.0f} draft',
             '// and do on each map (ranked matches). Do not edit by hand: rebuild with meta.py.',
             '// Maps are recognised like maps/tactics.cpp: size, number of camp groups and the camp-layout fingerprint',
             '// of mapfp.h (fp = 0 when docs/maps/new has no dump of the map).',
             '#include <cambc.h>', '', 'namespace meta_feed {', '',
             'struct Point { int x, y; };', '',
             'struct MapFeed {',
             '    const char* name;',
             '    int w, h, groups;',
             '    unsigned fp;',
             '    int sample;                       // team-games of top teams on this map',
             '    int nDraft;',
             '    cambc::champion_draft draft[6];   // most successful composition, in its usual pick order',
             '    float draftWin;                   // its win rate',
             '    float squad;                      // winners: mean share of the team standing on a captured group (-1: unknown)',
             '    int depositGems;                  // winners: median gems per deposit (-1: unknown)',
             '    float tpCrystals;                 // winners: teleport crystals used per game (-1: unknown)',
             '    float altarLocks;                 // winners: altar locks bought per game (-1: unknown)',
             '    int nOpening;',
             '    Point opening[3];                 // winners: usual first three gem captures (group centres, spawn-A frame)',
             '    Point spawnA;                     // a tile of spawn A: on the other spawn, mirror the opening (like tactics.cycle)',
             '    int nPopular;',
             '    cambc::champion_draft popular[6]; // most played composition, in its usual pick order',
             '};', '', 'inline constexpr MapFeed kMaps[] = {']
    enum = ['ryth', 'vesper_vale', 'vendetta', 'cassi_and_issac', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi']
    for m in fd['maps']:
        if m['w'] is None or m['groups'] is None:
            lines.append(f'    // {m["map"]}: size or camp groups unknown (no summary, no docs/maps/new dump)')
            continue
        draft = [d for d in m['draftIds'] if d < len(enum)]
        popular = [d for d in m['popularIds'] if d < len(enum)]
        skipped = sorted({DRAFT_NAMES[d] for d in m['draftIds'] + m['popularIds'] if d >= len(enum)})
        sa = m.get('spawnA') or [0, 0]
        st = m['style']
        op = (st.get('opening') or {}).get('centres') or []
        op = [c for c in op if c]
        pts = ', '.join(f'{{{int(round(c[0]))}, {int(round(c[1]))}}}' for c in op) or '{0, 0}'
        fl = lambda v: f'{v:.2f}f' if v is not None else '-1.0f'
        lines.append(f'    {{"{m["map"]}", {m["w"]}, {m["h"]}, {m["groups"]}, {m["fp"]}u, {m["sample"]}, {len(draft)}, '
                     f'{{{", ".join("cambc::champion_draft::" + enum[d] for d in draft)}}}, {m["draftWin"]:.2f}f, '
                     f'{fl(st.get("squad"))}, {st.get("depositGems") if st.get("depositGems") is not None else -1}, '
                     f'{fl(st.get("tpCrystals"))}, {fl(st.get("altarLocks"))}, {len(op)}, {{{pts}}}, {{{sa[0]}, {sa[1]}}}, '
                     f'{len(popular)}, {{{", ".join("cambc::champion_draft::" + enum[d] for d in popular)}}}}},'
                     + (f'  // not in this SDK: {", ".join(skipped)}' if skipped else ''))
    lines += ['};', '',
              'inline const MapFeed* find(int w, int h, int groups, unsigned fp) {',
              '    for (const auto& m : kMaps)',
              '        if (m.w == w && m.h == h && m.groups == groups && (m.fp == 0 || fp == 0 || m.fp == fp)) return &m;',
              '    return nullptr;',
              '}', '', '}  // namespace meta_feed', '']
    return '\n'.join(lines)


# ---- entry point --------------------------------------------------------------------------------

def build(args, store):
    data = dataset(store, args)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(data, separators=(',', ':'), ensure_ascii=False)
    (out.parent / 'meta_data.json').write_text(payload, encoding='utf-8')
    template = (HERE / 'viewer.html').read_text(encoding='utf-8')
    page = template.replace('/*__DATA__*/null', payload.replace('</', '<\\/'))
    head = ('<!doctype html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n')
    out.write_text(head + page + '\n</html>\n', encoding='utf-8')
    fd = feed(data, args.feed_min_rating)
    (out.parent / 'meta_feed.json').write_text(json.dumps(fd, indent=1, ensure_ascii=False), encoding='utf-8')
    header = feed_header(fd)
    (out.parent / 'meta_feed.h').write_text(header, encoding='utf-8')
    if args.feed_out:
        Path(args.feed_out).write_text(header, encoding='utf-8')
    n_sum = sum(1 for s in data['sides'] if s['x']) // 2
    print(f'build: {len(data["matches"])} matches ({n_sum} with summary) on {len(data["maps"])} maps, '
          f'{len(data["teams"])} teams')
    print(f'  interface: {out}')
    print(f'  feed: {out.parent / "meta_feed.json"}, {out.parent / "meta_feed.h"}' + (f', {args.feed_out}' if args.feed_out else ''))
