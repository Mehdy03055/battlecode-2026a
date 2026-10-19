"""Local storage: one SQLite file (catalog, summary index, extracted features) under work/meta/."""
import json
import os
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WORK = Path(os.environ.get('META_WORK', ROOT / 'work' / 'meta'))

SCHEMA = """
CREATE TABLE IF NOT EXISTS groups (
    id TEXT PRIMARY KEY, kind TEXT, created TEXT,
    a_id TEXT, a_name TEXT, a_rating REAL, b_id TEXT, b_name TEXT, b_rating REAL,
    winner TEXT, detail INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS matches (
    id TEXT PRIMARY KEY, group_id TEXT, kind TEXT, created TEXT, map TEXT, map_id TEXT, patch TEXT,
    rounds INTEGER, end_reason TEXT, summary_available INTEGER,
    a_id TEXT, a_name TEXT, a_rating REAL, a_result TEXT, a_score INTEGER, a_draft TEXT,
    b_id TEXT, b_name TEXT, b_rating REAL, b_result TEXT, b_score INTEGER, b_draft TEXT);
CREATE INDEX IF NOT EXISTS matches_created ON matches(created);
CREATE INDEX IF NOT EXISTS matches_map ON matches(map);
CREATE TABLE IF NOT EXISTS summaries (
    match_id TEXT PRIMARY KEY, status TEXT, size INTEGER, fetched TEXT);
CREATE TABLE IF NOT EXISTS features (
    match_id TEXT PRIMARY KEY, version INTEGER, data TEXT);
CREATE TABLE IF NOT EXISTS kv (key TEXT PRIMARY KEY, value TEXT);
"""


class Store:
    def __init__(self, path=None):
        WORK.mkdir(parents=True, exist_ok=True)
        self.path = Path(path) if path else WORK / 'meta.sqlite'
        self.db = sqlite3.connect(self.path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    # ---- catalog ------------------------------------------------------------------------------
    def has_group(self, gid):
        return self.db.execute('SELECT detail FROM groups WHERE id=?', (gid,)).fetchone()

    def add_group(self, g):
        a, b = _sides(g['sides'])
        self.db.execute('INSERT OR IGNORE INTO groups VALUES (?,?,?,?,?,?,?,?,?,?,0)',
                        (g['id'], g.get('kind'), g.get('createdAt'), a.get('teamId'), a.get('teamName'), a.get('ratingBefore'),
                         b.get('teamId'), b.get('teamName'), b.get('ratingBefore'), g.get('winnerTeamId')))

    def add_detail(self, d):
        g = d['group']
        self.add_group(g)
        ga, gb = _sides(g['sides'])
        rating = {ga.get('teamId'): ga.get('ratingBefore'), gb.get('teamId'): gb.get('ratingBefore')}
        for m in d.get('matches', []):
            if m.get('status') != 'finished' or len(m.get('sides') or []) != 2:
                continue
            a, b = _sides(m['sides'])
            self.db.execute('INSERT OR REPLACE INTO matches VALUES (?,?,?,?,?,?,?,?,?,?, ?,?,?,?,?,?, ?,?,?,?,?,?)', (
                m['id'], g['id'], m.get('kind') or g.get('kind'), m.get('createdAt') or g.get('createdAt'), m.get('map'),
                m.get('mapId'), (m.get('patchId') or '').split(':')[0], m.get('rounds'), m.get('endReason'),
                1 if m.get('summaryAvailable') else 0,
                a.get('teamId'), a.get('teamName'), rating.get(a.get('teamId')), a.get('result'), a.get('score'),
                json.dumps([int(x) for x in a.get('draft') or []]),
                b.get('teamId'), b.get('teamName'), rating.get(b.get('teamId')), b.get('result'), b.get('score'),
                json.dumps([int(x) for x in b.get('draft') or []])))
        self.db.execute('UPDATE groups SET detail=1 WHERE id=?', (g['id'],))

    def groups_without_detail(self, min_rating, since, our_team=None):
        like = f'%{our_team}%' if our_team else '\x00'
        return [r['id'] for r in self.db.execute(
            'SELECT id FROM groups WHERE detail=0 AND created>=? AND (MIN(COALESCE(a_rating,0), COALESCE(b_rating,0))>=? '
            'OR a_name LIKE ? OR b_name LIKE ?) ORDER BY MIN(COALESCE(a_rating,0), COALESCE(b_rating,0)) DESC',
            (since, min_rating, like, like))]

    def matches(self, since='', min_rating=0, kinds=None, our_team=None):
        like = f'%{our_team}%' if our_team else '\x00'
        q = ('SELECT * FROM matches WHERE created>=? AND (MIN(COALESCE(a_rating,0), COALESCE(b_rating,0))>=? '
             'OR a_name LIKE ? OR b_name LIKE ?)')
        args = [since, min_rating, like, like]
        if kinds:
            q += ' AND kind IN (%s)' % ','.join('?' * len(kinds))
            args += list(kinds)
        return [dict(r) for r in self.db.execute(q + ' ORDER BY created DESC', args)]

    def match(self, mid):
        r = self.db.execute('SELECT * FROM matches WHERE id=?', (mid,)).fetchone()
        return dict(r) if r else None

    # ---- summaries ----------------------------------------------------------------------------
    @staticmethod
    def summary_path(mid):
        return WORK / 'summaries' / mid[:2] / f'{mid}.camstat'

    def summary_status(self, mid):
        r = self.db.execute('SELECT status FROM summaries WHERE match_id=?', (mid,)).fetchone()
        return r['status'] if r else None

    def save_summary(self, mid, data, keep_raw=True):
        if data is not None and keep_raw:
            p = self.summary_path(mid)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
        self.db.execute("INSERT OR REPLACE INTO summaries VALUES (?,?,?,datetime('now'))",
                        (mid, 'ok' if data is not None else 'missing', len(data) if data else 0))

    def load_summary(self, mid):
        p = self.summary_path(mid)
        return p.read_bytes() if p.exists() else None

    def missing_summaries(self, since='', min_rating=0, kinds=('ranked',), limit=None, our_team=None):
        """Matches without a summary yet: ours first, then the best rated, the most recent first."""
        like = f'%{our_team}%' if our_team else '\x00'
        q = ('SELECT m.id FROM matches m LEFT JOIN summaries s ON s.match_id=m.id WHERE s.match_id IS NULL '
             'AND m.summary_available=1 AND m.created>=? AND (MIN(COALESCE(m.a_rating,0), COALESCE(m.b_rating,0))>=? '
             'OR m.a_name LIKE ? OR m.b_name LIKE ?)')
        args = [since, min_rating, like, like]
        if kinds:
            q += ' AND m.kind IN (%s)' % ','.join('?' * len(kinds))
            args += list(kinds)
        q += (' ORDER BY (m.a_name LIKE ? OR m.b_name LIKE ?) DESC, '
              'MIN(COALESCE(m.a_rating,0), COALESCE(m.b_rating,0)) DESC, m.created DESC')
        args += [like, like]
        if limit:
            q += f' LIMIT {int(limit)}'
        return [r['id'] for r in self.db.execute(q, args)]

    # ---- features -----------------------------------------------------------------------------
    def features(self, mid, version):
        r = self.db.execute('SELECT version, data FROM features WHERE match_id=?', (mid,)).fetchone()
        return json.loads(r['data']) if r and r['version'] == version else None

    def save_features(self, mid, version, data):
        self.db.execute('INSERT OR REPLACE INTO features VALUES (?,?,?)', (mid, version, json.dumps(data, separators=(',', ':'))))

    def all_features(self, version):
        return {r['match_id']: json.loads(r['data']) for r in
                self.db.execute('SELECT match_id, data FROM features WHERE version=?', (version,))}

    # ---- sharing (meta.py sync) ---------------------------------------------------------------
    def shareable_summaries(self):
        """Matches whose raw summary is on disk, so it can go into a shared bundle."""
        return [r['match_id'] for r in self.db.execute("SELECT match_id FROM summaries WHERE status='ok' ORDER BY match_id")
                if self.summary_path(r['match_id']).exists()]

    def _columns(self, table):
        return [r['name'] for r in self.db.execute(f'PRAGMA table_info({table})')]

    def export_rows(self, match_ids):
        """Catalog rows needed to use these summaries elsewhere: their groups and every match of those groups."""
        ids = list(match_ids)
        groups = set()
        for k in range(0, len(ids), 500):
            chunk = ids[k:k + 500]
            groups |= {r['group_id'] for r in self.db.execute(
                'SELECT group_id FROM matches WHERE id IN (%s)' % ','.join('?' * len(chunk)), chunk)}
        groups = sorted(g for g in groups if g)
        out = {'groups': [], 'matches': []}
        for k in range(0, len(groups), 500):
            chunk = groups[k:k + 500]
            marks = ','.join('?' * len(chunk))
            out['groups'] += [dict(r) for r in self.db.execute(f'SELECT * FROM groups WHERE id IN ({marks})', chunk)]
            out['matches'] += [dict(r) for r in self.db.execute(f'SELECT * FROM matches WHERE group_id IN ({marks})', chunk)]
        return out

    def export_all_rows(self):
        return {'groups': [dict(r) for r in self.db.execute('SELECT * FROM groups')],
                'matches': [dict(r) for r in self.db.execute('SELECT * FROM matches')]}

    def import_rows(self, rows):
        """Add catalog rows from a shared bundle; rows already known locally are kept as they are."""
        for table in ('groups', 'matches'):
            cols = self._columns(table)
            for row in rows.get(table, []):
                values = [row.get(c) for c in cols]
                self.db.execute(f'INSERT OR IGNORE INTO {table} ({",".join(cols)}) VALUES ({",".join("?" * len(cols))})',
                                values)

    # ---- misc ---------------------------------------------------------------------------------
    def get(self, key, default=None):
        r = self.db.execute('SELECT value FROM kv WHERE key=?', (key,)).fetchone()
        return json.loads(r['value']) if r else default

    def put(self, key, value):
        self.db.execute('INSERT OR REPLACE INTO kv VALUES (?,?)', (key, json.dumps(value)))

    def commit(self):
        self.db.commit()

    def counts(self):
        one = lambda q: self.db.execute(q).fetchone()[0]
        return {'groups': one('SELECT COUNT(*) FROM groups'), 'detailed': one('SELECT COUNT(*) FROM groups WHERE detail=1'),
                'matches': one('SELECT COUNT(*) FROM matches'),
                'summaries': one("SELECT COUNT(*) FROM summaries WHERE status='ok'"),
                'features': one('SELECT COUNT(*) FROM features')}


def _sides(sides):
    a = next((s for s in sides if s.get('side') == 'a'), sides[0] if sides else {})
    b = next((s for s in sides if s.get('side') == 'b'), sides[1] if len(sides) > 1 else {})
    return a, b
