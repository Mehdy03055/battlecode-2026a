"""Decoder for Cambridge Battlecode 2026a match summaries (.camstat).

Port of the site's own decoder (/service/assets/summary.worker-*.js, format 1.0): same checks, same
field names, same JSON shape as the "Download JSON" button of a match page. Standard library only.

    from camstat import decode
    summary = decode(open('match.camstat', 'rb').read())
"""
import hashlib
import struct

FORMAT_VERSION = '1.0'

# Section id -> (json key, type). A [x] type is a list of x.
SECTIONS = [
    (1, 'match', 'Match'),
    (2, 'roster', 'Roster'),
    (3, 'teams', ['Team']),
    (4, 'champions', ['Champion']),
    (5, 'teamTimelines', ['Timeline']),
    (6, 'championTimelines', ['Timeline']),
    (7, 'heatmaps', ['Heatmap']),
    (8, 'events', ['Stream']),
    (9, 'diagnostics', 'Diagnostics'),
]

# Field codes: n uint32, v varint (string), i zigzag int, b bool, f float64 >= 0, h 32-byte hash,
# q numeric (varint string or float), anything else a length-prefixed struct.
TYPES = {
    'Match': [('engineVersionPacked', 'n'), ('engineBuildHash', 'h'), ('metricSemanticsVersion', 'n'), ('mapHash', 'h'),
              ('width', 'n'), ('height', 'n'), ('seed', 'v'), ('outcome', 'n'), ('roundsStarted', 'n'),
              ('roundsCompleted', 'n'), ('finalRoundPartial', 'b'), ('finalInput', 'n'), ('finalSubstep', 'n')],
    'Roster': [('draft', ['Pick']), ('champions', ['Identity'])],
    'Pick': [('team', 'n'), ('type', 'n')],
    'Identity': [('id', 'n'), ('team', 'n'), ('type', 'n'), ('draftPick', 'n')],
    'Team': [('id', 'n'), ('submittedGems', 'v')],
    'Champion': [('id', 'n'), ('metrics', ['Metric']), ('itemsBought', ['Inventory']), ('consumablesBought', ['Inventory']),
                 ('items', ['Inventory']), ('consumables', ['Inventory'])],
    'Metric': [('id', 'n'), ('value', 'q')],
    'Inventory': [('id', 'n'), ('quantity', 'v')],
    'Timeline': [('owner', 'n'), ('metric', 'n'), ('sampleCount', 'n'), ('runs', ['Run'])],
    'Run': [('value', 'q'), ('duration', 'n')],
    'Heatmap': [('owner', 'n'), ('kind', 'n'), ('runs', ['Run'])],
    'Timestamp': [('inputDelta', 'n'), ('substep', 'n'), ('ordinal', 'n'), ('phase', 'n'), ('round', 'n')],
    'Stream': [('owner', 'n'), ('kind', 'n'), ('entries', ['Event'])],
    'Event': [('value', 'v'), ('timestamp', 'Timestamp'), ('target', 'n'), ('x', 'i'), ('y', 'i'), ('amount', 'f'),
              ('context', 'v')],
    'Diagnostics': [('detailedCaptureComplete', 'b'), ('botFaults', ['n']), ('codes', ['n'])],
}

METRICS = ['earnedGold', 'spentGold', 'gold', 'gems', 'collectedGems', 'submittedGems', 'saleRefunds', 'kills', 'deaths',
           'assists', 'monsterDamageDone', 'monsterDamageTaken', 'championDamageDone', 'championDamageTaken', 'healingDone',
           'healingReceived', 'shieldingDone']
EVENT_KINDS = {1: 'death', 2: 'kill', 3: 'assist', 4: 'wardPlacement', 5: 'buyItem', 6: 'buyConsumable', 7: 'sellItem',
               8: 'campClear', 9: 'gemSubmission', 10: 'gemCollection', 11: 'gemLoss', 12: 'itemCombination', 13: 'botFault',
               14: 'fuelExhausted', 15: 'resignation'}
DRAFT_CHAMPIONS = ['Ryth', 'Vesper Vale', 'Vendetta', 'Cassi & Issac', 'Stellar', 'Prism', 'Marcella', 'Willow', 'Ren', 'Varg',
                   'Tavi', 'Heart of Ruin']
CHAMPIONS = DRAFT_CHAMPIONS[:3] + ['Cassi', 'Issac'] + DRAFT_CHAMPIONS[4:]
FAMILIES = ['Monster', 'Power', 'Durability', 'Treasure', 'Jungle', 'Home', 'Bruiser']
ITEM_KINDS = ['Shard of Strength', 'Emblem of Strength', 'Shard of Focus', 'Emblem of Focus', 'Shard of Health',
              'Emblem of Health']
CONSUMABLES = ['Teleport Crystal', 'Control Ward', 'Altar Lock', 'Teleport Scroll']
ENTITY_KINDS = ['none', 'champion', 'camp', 'ward', 'spell', 'controlWard', 'altarLock']
PHASES = {0: 'initial', 1: 'campRespawns', 4: 'spells', 7: 'campCaptures', 9: 'camps', 10: 'champions', 11: 'finished',
          12: 'draft', 13: 'championEndTurn', 14: 'championStartTurn'}
TEAMS = ['teamA', 'teamB', 'neutral']
OUTCOMES = ['none', 'teamA', 'teamB', 'draw']
KNOWN_ENGINES = (65536, 131072, 196608)  # 0.0.1, 0.0.2, 0.0.3: the versions the official names apply to

MAX_SIZE = 64 * 1024 * 1024


class SummaryError(ValueError):
    pass


class _Reader:
    def __init__(self, data, budget):
        self.b = data
        self.pos = 0
        self.budget = budget  # shared one-element list: allocation limit, as in the official decoder

    def take(self, n):
        if n < 0 or n > len(self.b) - self.pos:
            raise SummaryError('Truncated summary')
        out = self.b[self.pos:self.pos + n]
        self.pos += n
        return out

    def var(self):
        result = 0
        for i in range(10):
            byte = self.take(1)[0]
            if i == 9 and byte > 1:
                raise SummaryError('Varint overflow')
            result |= (byte & 127) << (7 * i)
            if byte < 128:
                if i and byte == 0:
                    raise SummaryError('Noncanonical varint')
                return result
        raise SummaryError('Invalid varint')

    def value(self, kind):
        self.budget[0] -= 1
        if self.budget[0] < 0:
            raise SummaryError('Summary allocation limit')
        if isinstance(kind, list):
            count = self.var()
            if count > self.budget[0] or count > len(self.b) - self.pos:
                raise SummaryError('Array limit')
            return [self.value(kind[0]) for _ in range(count)]
        if kind == 'n':
            v = self.var()
            if v > 0xFFFFFFFF:
                raise SummaryError('Integer overflow')
            return v
        if kind == 'v':
            return str(self.var())
        if kind == 'i':
            v = self.var()
            v = (v >> 1) ^ -(v & 1)
            if abs(v) > 2 ** 53 - 1:
                raise SummaryError('Coordinate overflow')
            return v
        if kind == 'b':
            v = self.take(1)[0]
            if v > 1:
                raise SummaryError('Invalid boolean')
            return v == 1
        if kind == 'f':
            v = struct.unpack('<d', self.take(8))[0]
            if v != v or v in (float('inf'), float('-inf')) or v < 0:
                raise SummaryError('Invalid amount')
            return v
        if kind == 'h':
            return self.take(32).hex()
        if kind == 'q':
            flag = self.take(1)[0]
            if flag > 1:
                raise SummaryError('Invalid numeric type')
            return self.value('f' if flag else 'v')
        # Struct: length-prefixed, fields in order. Trailing bytes are ignored (newer fields).
        sub = _Reader(self.take(self.var()), self.budget)
        return {name: sub.value(t) for name, t in TYPES[kind]}


def decode_raw(data):
    """Check the container and decode every section with numeric ids (no names yet)."""
    data = bytes(data)
    if len(data) < 64 or len(data) > MAX_SIZE or data[:8] != b'CAMSTAT\0':
        raise SummaryError('Invalid match summary')
    version, = struct.unpack_from('<H', data, 8)
    codec, = struct.unpack_from('<I', data, 12)
    if version != 1 or codec != 0:
        raise SummaryError('Unsupported summary version or codec')
    a, b = struct.unpack_from('<QQ', data, 16)
    if a != len(data) - 64 or b != len(data) - 64:
        raise SummaryError('Invalid summary size')
    if hashlib.sha256(data[64:]).digest() != data[32:64]:
        raise SummaryError('Summary checksum mismatch')
    budget = [8_000_000]
    reader = _Reader(data[64:], budget)
    out = {'formatVersion': FORMAT_VERSION}
    by_id = {sid: (key, t) for sid, key, t in SECTIONS}
    while reader.pos < len(reader.b):
        sid, sversion = reader.var(), reader.var()
        payload = reader.take(reader.var())
        if sid not in by_id:
            continue
        key, t = by_id[sid]
        if sversion != 1 or key in out:
            raise SummaryError('Duplicate or unsupported summary section')
        sub = _Reader(payload, budget)
        out[key] = sub.value(t)
        if sub.pos != len(payload):
            raise SummaryError('Trailing section bytes')
    missing = [key for _, key, _ in SECTIONS if key not in out]
    if missing:
        raise SummaryError('Missing summary section: ' + ', '.join(missing))
    return out


def _pick(table, i, what):
    if isinstance(table, dict):
        return table[i] if i in table else f'Unknown {what} ({i})'
    return table[i] if 0 <= i < len(table) else f'Unknown {what} ({i})'


def decode(data, raw=None):
    """Decode a .camstat file into the same JSON structure as the site's 'Download JSON'."""
    n = raw if raw is not None else decode_raw(data)
    match = dict(n['match'])
    packed = match.pop('engineVersionPacked')
    outcome = match.pop('outcome')
    known = packed in KNOWN_ENGINES

    def named(table, i, what):
        return _pick(table if known else [], i, what)

    def item(i):
        return f'{FAMILIES[i // 6]} {ITEM_KINDS[i % 6]}' if known and i < 42 else f'Unknown item ({i})'

    def team(i):
        return _pick(TEAMS, i, 'team')

    champions = [{**{k: v for k, v in c.items() if k not in ('type', 'team')}, 'team': team(c['team']),
                  'name': named(CHAMPIONS, c['type'], 'champion')} for c in n['roster']['champions']]
    by_id = {c['id']: {'kind': 'champion', 'id': c['id'], 'team': c['team'], 'name': c['name']} for c in champions}

    def owner(i):
        if i in by_id:
            return by_id[i]
        if i in (16, 17):
            return {'kind': 'draft', 'team': team(i - 16)}
        return {'kind': 'unknown', 'id': i}

    def inventory(rows, consumable=False):
        return [{**{k: v for k, v in r.items() if k != 'id'},
                 ('consumable' if consumable else 'item'): named(CONSUMABLES, r['id'], 'consumable') if consumable else item(r['id'])}
                for r in rows]

    def metric(i, team_metric=False):
        return _pick(['submittedGems'] if team_metric else METRICS, i, 'team metric' if team_metric else 'metric')

    def timelines(rows, team_owned):
        return [{**r, 'owner': team(r['owner']) if team_owned else owner(r['owner']), 'metric': metric(r['metric'], team_owned)}
                for r in rows]

    out_champions = []
    for c in n['champions']:
        metrics = {}
        for m in c['metrics']:
            name = metric(m['id'])
            if name in metrics:
                raise SummaryError('Duplicate champion metric')
            metrics[name] = m['value']
        ident = by_id.get(c['id'])
        out_champions.append({**c, **({'name': ident['name'], 'team': ident['team']} if ident else {}), 'metrics': metrics,
                              'items': inventory(c['items']), 'itemsBought': inventory(c['itemsBought']),
                              'consumables': inventory(c['consumables'], True),
                              'consumablesBought': inventory(c['consumablesBought'], True)})

    events = []
    for stream in n['events']:
        kind = stream['kind']
        pos = 0
        entries = []
        for e in stream['entries']:
            ts = dict(e['timestamp'])
            pos += ts.pop('inputDelta')
            phase = ts.pop('phase')
            target, context = e['target'], e['context']
            extra = {}
            if kind in (1, 11):
                ctx = named(ENTITY_KINDS, int(context), 'entity kind')
                extra = {'context': ctx, 'target': owner(target) if known and context == '1' else {'kind': ctx, 'id': target}}
            elif kind in (2, 3):
                extra = {'target': owner(target)}
            elif kind == 4:
                ctx = _pick(['ward', 'controlWard'], int(context), 'ward kind')
                extra = {'context': ctx, 'target': {'kind': ctx, 'id': target}}
            elif kind in (5, 7, 12):
                extra = {'target': {'kind': 'item', 'name': item(target)}}
            elif kind == 6:
                extra = {'target': {'kind': 'consumable', 'name': named(CONSUMABLES, target, 'consumable')}}
            elif kind == 8:
                extra = {'target': {'kind': 'campGroup', 'id': target}}
            elif kind == 10:
                ctx = _pick(['unknown', 'campGroup', 'champion'], int(context), 'gem source')
                extra = {'context': ctx, 'target': {'kind': 'campGroup', 'id': target} if context == '1'
                         else owner(target) if context == '2' else {'kind': 'unknown', 'id': target}}
            entries.append({**e, **extra, 'timestamp': {**ts, 'input': pos, 'phase': named(PHASES, phase, 'phase')}})
        events.append({**stream, 'owner': owner(stream['owner']), 'kind': _pick(EVENT_KINDS, kind, 'event kind'),
                       'entries': entries})

    diag = n['diagnostics']
    return {
        **n,
        'jsonFormatVersion': '1.0',
        'match': {**match, 'engineVersion': f'{packed & 255}.{packed >> 8 & 255}.{packed >> 16 & 255}',
                  'outcome': _pick(OUTCOMES, outcome, 'outcome')},
        'roster': {'draft': [{**{k: v for k, v in p.items() if k not in ('type', 'team')}, 'team': team(p['team']),
                              'champion': named(DRAFT_CHAMPIONS, p['type'], 'draft champion')} for p in n['roster']['draft']],
                   'champions': champions},
        'teams': [{**{k: v for k, v in t.items() if k != 'id'}, 'team': team(t['id'])} for t in n['teams']],
        'champions': out_champions,
        'teamTimelines': timelines(n['teamTimelines'], True),
        'championTimelines': timelines(n['championTimelines'], False),
        'heatmaps': [{**h, 'owner': owner(h['owner']), 'kind': _pick(EVENT_KINDS, h['kind'], 'event kind')} for h in n['heatmaps']],
        'events': events,
        'diagnostics': {**diag, 'botFaults': {team(i): f for i, f in enumerate(diag['botFaults'])},
                        'codes': [{1: 'detailedCaptureLimitExceeded'}.get(c, f'Unknown diagnostic ({c})') for c in diag['codes']]},
    }


if __name__ == '__main__':
    import json
    import sys
    for path in sys.argv[1:]:
        with open(path, 'rb') as fh:
            print(json.dumps(decode(fh.read()), indent=1))
