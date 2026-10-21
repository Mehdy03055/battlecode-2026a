#!/usr/bin/env python3
"""Our ranked games per version window: wins against the Elo expectation, per map and overall (public API).

  python3 scripts/sprint2/ranked_window.py --window v65=2026-10-21T21:41:00Z --window v62=2026-10-21T11:29:00Z,2026-10-21T20:00:00Z \
      [--same-hours] [--label v65-night] [--out docs/sprint2/data/server]

Each --window is LABEL=START[,END] (ISO, UTC; END defaults to now): the ranked groups of our team created in it. Per
game the expectation is the Elo formula on the two ratings before the group (1 / (1 + 10^((Ropp - Rus) / 400))); "vs
expected" is (wins - expected) per 100 games. Two standard deviations:
  - binomial: games taken as independent, sqrt(sum e(1 - e)) / n;
  - by team: the five games of a group, and all the groups against the same team, share the matchup, so they are not
    independent; the clustered estimate sums the residuals (win - e) per opponent team and takes
    sqrt(T / (T - 1) * sum over teams of (sum of residuals)^2) / n (T teams). This is the one to judge by.
The first window is compared with each other one: difference of vs expected and its sd (clustered, independent windows).
--same-hours keeps, in every window, only the games played at UTC hours present in all windows (a night of v65 against
the same hours of v62's day, when the opponents online differ by the hour).
Writes OUT/ranked-<label>.txt (table) and OUT/ranked-<label>.json (one row per game). Standard library only.
"""
import argparse
import json
import math
import sys
import urllib.parse
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts' / 'sprint2'))
from our_summaries import get, US  # noqa: E402


def expected(r, ro):
    return 1 / (1 + 10 ** ((ro - r) / 400))


def fetch(start, end):
    rows, cursor = [], None
    while True:
        d = get(f'/match-groups?scope=all&team={US}' + ('&before=' + urllib.parse.quote(cursor) if cursor else ''))
        stop = False
        for g in d['groups']:
            if g['createdAt'] < start:
                stop = True
                break
            if g['kind'] != 'ranked' or g['status'] != 'finished' or g['createdAt'] >= end:
                continue
            rating = {s['teamId']: s.get('ratingBefore') or 0 for s in g['sides']}
            for m in get(f'/match-groups/{g["id"]}')['matches']:
                if m.get('status') != 'finished' or len(m.get('sides') or []) != 2:
                    continue
                me = next(s for s in m['sides'] if s['teamId'] == US)
                op = next(s for s in m['sides'] if s['teamId'] != US)
                rows.append(dict(id=m['id'], group=g['id'], at=g['createdAt'], map=m['map'], opp=op['teamName'], oppId=op['teamId'],
                                 r=rating.get(US, 0), ro=rating.get(op['teamId'], 0), win=me.get('result') == 'win',
                                 gems=me.get('score'), oppGems=op.get('score')))
        if stop or not d.get('more') or not d['groups']:
            break
        cursor = d['next']
    return rows


def stats(rows):
    n = len(rows)
    if not n:
        return dict(n=0, w=0, e=0.0, v=0.0, sdb=0.0, sdt=0.0, teams=0)
    w = sum(r['win'] for r in rows)
    e = sum(expected(r['r'], r['ro']) for r in rows)
    sdb = 100 * math.sqrt(sum(expected(r['r'], r['ro']) * (1 - expected(r['r'], r['ro'])) for r in rows)) / n
    res = defaultdict(float)
    for r in rows:
        res[r['oppId']] += r['win'] - expected(r['r'], r['ro'])
    t = len(res)
    sdt = 100 * math.sqrt(t / (t - 1) * sum(v * v for v in res.values())) / n if t > 1 else float('nan')
    return dict(n=n, w=w, e=e, v=100 * (w - e) / n, sdb=sdb, sdt=sdt, teams=t)


def fmt(s):
    if not s['n']:
        return f"{'-':>4}"
    return f"{s['n']:4} {s['w']:4} {s['e']:6.1f} {s['v']:+6.1f} ±{s['sdb']:4.1f} ±{s['sdt']:4.1f} ({s['teams']:3} teams)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--window', action='append', required=True, help='LABEL=START[,END]')
    ap.add_argument('--same-hours', action='store_true')
    ap.add_argument('--label', default='windows')
    ap.add_argument('--out', default=str(ROOT / 'docs' / 'sprint2' / 'data' / 'server'))
    a = ap.parse_args()
    now = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    wins = []
    for w in a.window:
        label, rng = w.split('=', 1)
        start, end = (rng.split(',') + [now])[:2]
        rows = fetch(start, end)
        wins.append((label, start, end, rows))
        print(f'{label}: {len(rows)} ranked games from {start} to {end}')
    if a.same_hours:
        common = set.intersection(*[{int(r['at'][11:13]) for r in rows} for _, _, _, rows in wins])
        wins = [(l, s, e, [r for r in rows if int(r['at'][11:13]) in common]) for l, s, e, rows in wins]
        print(f'same hours (UTC): {sorted(common)}')
    maps = sorted({r['map'] for _, _, _, rows in wins for r in rows})
    head = 'n wins expected vs-exp/100 ±sd binomial ±sd by team'
    lines = [f'# Our ranked games against the Elo expectation (scripts/sprint2/ranked_window.py, {now})',
             '# windows: ' + '; '.join(f'{l} {s} -> {e} ({len(rows)} games)' for l, s, e, rows in wins),
             f'# per window: {head}; then the first window minus each other one (± sd by team, windows independent)', '']
    labels = [l for l, *_ in wins]
    lines.append(f"{'map':24} " + ' | '.join(f'{l:^52}' for l in labels) + ' | ' + ' | '.join(f'{labels[0]} - {l}' for l in labels[1:]))
    for mp in maps + ['ALL']:
        per = [stats([r for r in rows if mp == 'ALL' or r['map'] == mp]) for _, _, _, rows in wins]
        diffs = []
        for s in per[1:]:
            if per[0]['n'] and s['n']:
                sd = math.sqrt((per[0]['sdt'] if per[0]['sdt'] == per[0]['sdt'] else per[0]['sdb']) ** 2 +
                               (s['sdt'] if s['sdt'] == s['sdt'] else s['sdb']) ** 2)
                diffs.append(f"{per[0]['v'] - s['v']:+6.1f} ±{sd:4.1f}")
            else:
                diffs.append(f"{'-':>12}")
        lines.append(f'{mp:24} ' + ' | '.join(f'{fmt(s):52}' for s in per) + ' | ' + ' | '.join(diffs))
    text = '\n'.join(lines) + '\n'
    print(text)
    out = Path(a.out)
    (out / f'ranked-{a.label}.txt').write_text(text, encoding='utf-8')
    (out / f'ranked-{a.label}.json').write_text(json.dumps({l: rows for l, _, _, rows in wins}), encoding='utf-8')
    print(f'wrote {out / f"ranked-{a.label}.txt"} and ranked-{a.label}.json')


if __name__ == '__main__':
    main()
