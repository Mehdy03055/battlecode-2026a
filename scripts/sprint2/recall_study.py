#!/usr/bin/env python3
"""How the strong teams wear down the elks: when they leave, how soon they recall, how many trips per elk (tune-gems2).

  python3 scripts/sprint2/recall_study.py list --map 00ambush --label ambush-top
      -> docs/sprint2/data/experts/download-summaries-ambush-top.js and download-replays-ambush-top.js (paste each in the
         browser console on https://2026a.battlecode.co.uk while signed in): the summaries (.camstat, enough for the
         study) and the replay bundles (to watch with `cambc view`; cambc 3.0.4 has no replay export and
         scripts/topdb_decode.mjs no longer reads its visualiser, so the measures below come from the summaries).
         The games are the expert games of docs/sprint2/data/experts/games.json.gz on that map (winners >= 1850).
  python3 scripts/sprint2/recall_study.py analyse "~/Downloads/summaries-ambush-top*.bin" --map 00ambush
      [--local work/gauntlet/g2-v2 ...] [--out docs/sprint2/data/experts/RECALL-00ambush.txt]

From the championTimelines of the summaries (cumulative per round): a return home is a jump of healingReceived of 100 or
more in one round (the spawn heals to full at the turn of arrival; checked on our local games against the recall trace),
after a trip in which the champion took damage from camps (monsterDamageTaken). Per return: the health missing at
arrival (= the jump; as a share of the champion's base health, before items, so an upper bound), the rounds between
the last camp hit and the arrival (a recall takes 5 turns, 3 with Home: about 5 to 8 means "out of reach, then recall
at once", much more means walking home or waiting), and per team the returns per elk-group capture, the first
elk-group capture and the elk-group captures before round 300. Experts = the winning side of each listed game; --local
adds our gauntlet games (our side from the file name) for comparison.
"""
import argparse
import gzip
import json
import os
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path
import glob

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts' / 'sprint2'))
sys.path.insert(0, str(ROOT / 'scripts' / 'meta'))
sys.path.append(str(ROOT / 'scripts' / 'api'))  # after sprint2: scripts/api has its own experts.py
from experts import iter_inputs, load_dump, group_at, TL_METRICS  # noqa: E402

EXP = ROOT / 'docs' / 'sprint2' / 'data' / 'experts'
BASE_HP = {'Ryth': 1200, 'Marcella': 1200, 'Vesper Vale': 900, 'Issac': 900, 'Ren': 900, 'Varg': 1000, 'Vendetta': 800,
           'Stellar': 750, 'Tavi': 750, 'Cassi': 700, 'Prism': 700, 'Willow': 700, 'Heart of Ruin': 1000}
BODY_NAMES = ['Ryth', 'Vesper Vale', 'Vendetta', 'Cassi', 'Issac', 'Stellar', 'Prism', 'Marcella', 'Willow', 'Ren', 'Varg',
              'Tavi', 'Heart of Ruin']


def series(runs, n):
    out = []
    for r in runs:
        out += [float(r['value'])] * r['duration']
    return (out + [out[-1] if out else 0.0] * n)[:n]


def champions(doc, team):
    """{champion id: (name, {metric: runs})} for one side of a raw summary (team 0/1) or a local JSON ('teamA')."""
    roster = doc['roster']['champions']
    names, teams = {}, {}
    for c in roster:
        names[c['id']] = c.get('name') or (BODY_NAMES[c['type']] if isinstance(c.get('type'), int) and c['type'] < len(BODY_NAMES) else '?')
        teams[c['id']] = c['team']
    out = defaultdict(dict)
    for tl in doc['championTimelines']:
        o = tl['owner']
        cid = o['id'] if isinstance(o, dict) else o
        if teams.get(cid) != team:
            continue
        m = tl['metric'] if isinstance(tl['metric'], str) else TL_METRICS[tl['metric']]
        out[cid][m] = tl['runs']
    return {cid: (names.get(cid, '?'), M) for cid, M in out.items()}


def returns(M, n):
    """Returns home after a trip with camp damage: (arrival round, missing health, rounds since the last camp hit)."""
    heal = series(M.get('healingReceived', []), n)
    mdt = series(M.get('monsterDamageTaken', []), n)
    out, last_hit, trip_dmg = [], None, 0.0
    for r in range(1, n):
        if mdt[r] > mdt[r - 1]:
            last_hit = r
            trip_dmg += mdt[r] - mdt[r - 1]
        jump = heal[r] - heal[r - 1]
        if jump >= 100 and (last_hit is None or r - last_hit >= 2):
            if trip_dmg > 0 and last_hit is not None:
                out.append((r, jump, r - last_hit))
            last_hit, trip_dmg = None, 0.0
    return out


def elk_caps(caps, d):
    """Rounds of the captures of groups holding an elk."""
    out = []
    for rnd, x, y in caps:
        g = group_at(d, (x, y))
        if g is not None and 'K' in d['groups'][g]['kinds']:
            out.append(rnd)
    return sorted(out)


def study(doc, team, caps, n, d):
    rows = []
    for cid, (name, M) in champions(doc, team).items():
        for r, miss, gap in returns(M, n):
            rows.append(dict(name=name, round=r, miss=miss, frac=miss / BASE_HP.get(name, 900), gap=gap))
    ek = elk_caps(caps, d)
    return dict(rets=rows, elk=ek, first_elk=ek[0] if ek else None, elk300=sum(1 for r in ek if r < 300))


def report(label, games):
    rets = [x for g in games for x in g['rets']]
    if not games:
        return f'{label}: no game'
    k = len(games)
    elk = sum(len(g['elk']) for g in games)
    gaps = [x['gap'] for x in rets]
    lines = [f'{label}: {k} games, {len(rets) / k:.1f} returns after camp damage per game ({sum(1 for x in rets if x["round"] < 600) / k:.1f} before 600), '
             f'{elk / k:.1f} elk-group captures per game, {len(rets) / max(1, elk):.2f} returns per elk capture']
    if rets:
        q = lambda v, p: sorted(v)[int(p * (len(v) - 1))]
        fr = [x['frac'] for x in rets]
        lines.append(f'  missing health at arrival (share of base health): median {st.median(fr):.0%}, quartiles {q(fr, .25):.0%} - {q(fr, .75):.0%}; '
                     f'absolute median {st.median(x["miss"] for x in rets):.0f}')
        lines.append(f'  rounds from the last camp hit to the arrival: median {st.median(gaps):.0f}, quartiles {q(gaps, .25)} - {q(gaps, .75)}; '
                     f'<= 8 (out of reach, recall at once): {sum(1 for g in gaps if g <= 8) / len(gaps):.0%}, > 15: {sum(1 for g in gaps if g > 15) / len(gaps):.0%}')
        by = defaultdict(list)
        for x in rets:
            by[x['name']].append(x)
        lines.append('  per champion (returns per game, median missing share, median gap): ' +
                     '; '.join(f'{nm} {len(v) / k:.1f}, {st.median(y["frac"] for y in v):.0%}, {st.median(y["gap"] for y in v):.0f}'
                               for nm, v in sorted(by.items(), key=lambda kv: -len(kv[1]))))
    fe = [g['first_elk'] for g in games if g['first_elk'] is not None]
    lines.append(f'  first elk-group capture: median {st.median(fe) if fe else "-"}; elk-group captures before 300: {sum(g["elk300"] for g in games) / k:.1f} per game')
    return '\n'.join(lines)


def cmd_list(a):
    from meta import CONSOLE_JS
    from bcapi import JS_TEMPLATE
    import time
    games = json.load(gzip.open(EXP / 'games.json.gz'))[a.map]
    ids = [g['id'] for g in games]
    stem = f'summaries-{a.label}'
    js = (CONSOLE_JS.replace('__IDS__', json.dumps(ids)).replace('__OUT__', stem + '.bin').replace('__STEM__', stem)
          .replace('__DATE__', time.strftime('%Y%m%d-%H%M')))
    (EXP / f'download-summaries-{a.label}.js').write_text(js, encoding='utf-8')
    rjs = JS_TEMPLATE.replace('IDS', json.dumps(ids)).replace('OUTNAME', f'replays-{a.label}.bin')
    (EXP / f'download-replays-{a.label}.js').write_text(rjs, encoding='utf-8')
    print(f'{len(ids)} expert games on {a.map}: wrote download-summaries-{a.label}.js and download-replays-{a.label}.js in {EXP}')


def cmd_analyse(a):
    from camstat import decode_raw
    from features import extract
    d = load_dump(ROOT / 'docs' / 'maps' / 'v100' / f'{a.map}.txt')
    ids = {g['id'] for g in json.load(gzip.open(EXP / 'games.json.gz'))[a.map]}
    expert = []
    for mid, data in iter_inputs(a.inputs):
        if mid not in ids:
            continue
        try:
            raw = decode_raw(data)
            f = extract(data, raw)
        except Exception:
            continue
        g0, g1 = f['sides'][0]['gems'], f['sides'][1]['gems']
        t = 0 if g0 >= g1 else 1
        caps = [(c[0], c[4], c[5]) for c in f['sides'][t]['caps']]
        expert.append(study(raw, t, caps, int(f['rounds']), d))
    out = [f'# {a.map}: returns home after camp damage, from the summaries (scripts/sprint2/recall_study.py)', '',
           report('experts (winners >= 1850)', expert)]
    for run in a.local or []:
        ours = []
        for fpath in sorted(glob.glob(os.path.join(run, 'stats', f'*__{a.map}__*.json'))):
            side = 'team' + fpath[-6]
            s = json.load(open(fpath))
            caps = [(x['timestamp']['round'], x['x'], x['y']) for e in s['events'] if e['kind'] == 'gemCollection'
                    and e['owner'].get('team') == side for x in e['entries']]
            caps = sorted({(r, x, y) for r, x, y in caps})
            # one capture per group and round (every champion on the tiles gets an entry)
            seen, uniq = set(), []
            for r, x, y in caps:
                g = group_at(d, (x, y))
                if (r, g) not in seen:
                    seen.add((r, g))
                    uniq.append((r, x, y))
            ours.append(study(s, side, uniq, int(s['match']['roundsCompleted']), d))
        out.append(report(f'local {run}', ours))
    text = '\n'.join(out) + '\n'
    print(text)
    if a.out:
        Path(a.out).write_text(text, encoding='utf-8')


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('list')
    p.add_argument('--map', required=True)
    p.add_argument('--label', required=True)
    p = sp.add_parser('analyse')
    p.add_argument('inputs', nargs='*')
    p.add_argument('--map', required=True)
    p.add_argument('--local', nargs='*')
    p.add_argument('--out')
    a = ap.parse_args()
    cmd_list(a) if a.cmd == 'list' else cmd_analyse(a)


if __name__ == '__main__':
    main()
