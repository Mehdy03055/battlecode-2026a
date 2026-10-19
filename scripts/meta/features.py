"""Per-match features extracted from a decoded summary (camstat.decode_raw output, numeric ids).

A feature record is small (a few KB) and is cached in the store, so the raw summaries can be
re-read only when FEATURES_VERSION changes.
"""
from camstat import decode_raw

FEATURES_VERSION = 4
POS_BUCKET = 10   # one position per champion every 10 rounds (from wards and gem events)
POS_UNTIL = 1000
PACE_ROUNDS = [100, 200, 300, 400, 500, 750, 1000, 1500, 2000]

# Body types (roster champions) and draft types (picks): Cassi & Issac are one pick, two bodies.
BODY_NAMES = ['Ryth', 'Vesper Vale', 'Vendetta', 'Cassi', 'Issac', 'Stellar', 'Prism', 'Marcella', 'Willow', 'Ren', 'Varg',
              'Tavi', 'Heart of Ruin']
DRAFT_NAMES = ['Ryth', 'Vesper Vale', 'Vendetta', 'Cassi & Issac', 'Stellar', 'Prism', 'Marcella', 'Willow', 'Ren', 'Varg',
               'Tavi', 'Heart of Ruin']
BODY_TO_DRAFT = [0, 1, 2, 3, 3, 4, 5, 6, 7, 8, 9, 10, 11]
METRICS = ['earnedGold', 'spentGold', 'gold', 'gems', 'collectedGems', 'submittedGems', 'saleRefunds', 'kills', 'deaths',
           'assists', 'monsterDamageDone', 'monsterDamageTaken', 'championDamageDone', 'championDamageTaken', 'healingDone',
           'healingReceived', 'shieldingDone']
# Event kinds (camstat.EVENT_KINDS)
DEATH, KILL, ASSIST, WARD, BUY_ITEM, BUY_CONSUMABLE, SELL_ITEM, CAMP_CLEAR, GEM_SUBMISSION, GEM_COLLECTION, GEM_LOSS, \
    ITEM_COMBINATION, BOT_FAULT, FUEL_EXHAUSTED, RESIGNATION = range(1, 16)
TP_CRYSTAL, CONTROL_WARD, ALTAR_LOCK, TP_SCROLL = range(4)


def _num(v):
    if isinstance(v, str):
        return int(v)
    return v


def _rle_at(runs, index):
    """Value of a run-length encoded timeline at sample `index` (last value when past the end)."""
    pos, value = 0, 0
    for r in runs:
        value = _num(r['value'])
        pos += r['duration']
        if index < pos:
            return value
    return value


def _rle_first_reach(runs, threshold):
    pos = 0
    for r in runs:
        if _num(r['value']) >= threshold:
            return pos
        pos += r['duration']
    return None


def extract(data, raw=None):
    """Features of one match from .camstat bytes (or an already decoded raw dict)."""
    n = raw if raw is not None else decode_raw(data)
    m = n['match']
    packed = m['engineVersionPacked']
    roster = n['roster']['champions']
    team_of = {c['id']: c['team'] for c in roster}
    body = {c['id']: c for c in roster}

    sides = []
    for t in (0, 1):
        sides.append({'bodies': sum(1 for c in roster if c['team'] == t), 'champs': [], 'gems': 0, 'pace': [], 'reach500': None,
                      'caps': [], 'clears': [], 'deps': [], 'kills': [], 'deaths': [], 'wards': 0, 'cwards': 0})
    for tm in n['teams']:
        if tm['id'] in (0, 1):
            sides[tm['id']]['gems'] = _num(tm['submittedGems'])
    for tl in n['teamTimelines']:
        if tl['owner'] in (0, 1) and tl['metric'] == 0:
            s = sides[tl['owner']]
            s['pace'] = [_rle_at(tl['runs'], r) for r in PACE_ROUNDS]
            s['reach500'] = _rle_first_reach(tl['runs'], 500)

    # Per champion: metrics and inventories.
    champs = {}
    for c in n['champions']:
        ident = body.get(c['id'])
        if not ident or ident['team'] not in (0, 1):
            continue
        metrics = {METRICS[x['id']]: x['value'] for x in c['metrics'] if x['id'] < len(METRICS)}
        rec = {
            'id': c['id'], 'type': ident['type'], 'pick': ident['draftPick'],
            'm': {k: round(float(v), 1) if isinstance(v, float) else _num(v) for k, v in metrics.items()},
            'items': {str(x['id']): _num(x['quantity']) for x in c['itemsBought']},
            'cons': {str(x['id']): _num(x['quantity']) for x in c['consumablesBought']},
            'left': {str(x['id']): _num(x['quantity']) for x in c['consumables']},
            'buys': [], 'combos': [], 'wards': 0, 'cwards': 0, 'clears': 0, 'firstDeath': None, 'pos': {},
        }
        champs[c['id']] = rec
        sides[ident['team']]['champs'].append(rec)

    captures = {}
    for stream in n['events']:
        owner, kind = stream['owner'], stream['kind']
        if owner not in team_of:
            continue
        t = team_of[owner]
        s = sides[t]
        rec = champs.get(owner)
        for e in stream['entries']:
            rnd = e['timestamp']['round']
            # Where the champion stands: a ward is placed within 2 tiles, gems are collected on the
            # captured group and submitted next to an altar.
            if rec is not None and kind in (WARD, GEM_COLLECTION, GEM_SUBMISSION) and rnd <= POS_UNTIL:
                rec['pos'].setdefault(str(rnd // POS_BUCKET), [e['x'], e['y']])
            if kind == BUY_ITEM and rec is not None:
                rec['buys'].append([rnd, e['target'], _num(e['value'])])
            elif kind == ITEM_COMBINATION and rec is not None:
                rec['combos'].append([rnd, e['target']])
            elif kind == WARD:
                if e['context'] == '1':
                    s['cwards'] += 1
                    if rec is not None:
                        rec['cwards'] += 1
                else:
                    s['wards'] += 1
                    if rec is not None:
                        rec['wards'] += 1
            elif kind == CAMP_CLEAR:
                s['clears'].append([rnd, e['target'], e['x'], e['y']])
                if rec is not None:
                    rec['clears'] += 1
            elif kind == GEM_COLLECTION and e['context'] == '1':
                key = (rnd, e['target'])
                cap = captures.setdefault((t, key), [rnd, e['target'], 0, 0, e['x'], e['y']])
                cap[2] += 1
                cap[3] += _num(e['value'])
            elif kind == GEM_SUBMISSION:
                s['deps'].append([rnd, _num(e['value']), e['x'], e['y']])
            elif kind == KILL:
                s['kills'].append([rnd, e['x'], e['y']])
            elif kind == DEATH:
                s['deaths'].append([rnd, e['x'], e['y'], 0])
                if rec is not None and rec['firstDeath'] is None:
                    rec['firstDeath'] = rnd
            elif kind == GEM_LOSS and s['deaths']:
                # gem loss happens with the death at the same round: attach the amount to it
                for d in reversed(s['deaths']):
                    if d[0] == rnd:
                        d[3] += _num(e['value'])
                        break
    for (t, _), cap in captures.items():
        sides[t]['caps'].append(cap[:4] + [cap[4], cap[5]])
    for s in sides:
        for key in ('caps', 'clears', 'deps', 'kills', 'deaths'):
            s[key].sort()
        for c in s['champs']:
            c['buys'].sort()
            c['combos'].sort()

    return {
        'v': FEATURES_VERSION,
        'engine': f'{packed & 255}.{packed >> 8 & 255}.{packed >> 16 & 255}',
        'mapHash': m['mapHash'], 'w': m['width'], 'h': m['height'],
        'rounds': m['roundsStarted'], 'outcome': m['outcome'],
        'draft': [[p['team'], p['type']] for p in n['roster']['draft']],
        'sides': sides,
        'faults': n['diagnostics']['botFaults'],
    }
