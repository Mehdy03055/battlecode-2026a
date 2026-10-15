#!/usr/bin/env python3
"""Turn the specialists' replays into per-map plans for the bot.

Usage: python3 scripts/topdb_plans.py [--out bots/wolves-v15/src/plans.h] [--json work/topdb/plans.json]

For every map the plan copies the team that wins most often there (SPECIALISTS):
draft order, shard purchase order per champion, opening camp and preferred camps
per champion (in the frame of spawn A), deposit size, favourite altar, recall
health and whether the capturer goes home to shop right after a capture.
"""
import argparse, collections, json, statistics, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from topdb_analyze import MapInfo, CH  # noqa: E402

SPECIALISTS = {'collision': 'Univardisty of Shingtonwash', 'corners': 'Intercontinental Fish', 'elkring': 'PTN Hyperion',
               'expanse': 'Shawn', 'interlock': 'Intercontinental Fish', 'lanes': 'Nyxius', 'monolith': '❤️Quantom❤️',
               'packs': 'Mite', 'rows': 'Shawn'}
DRAFT_ENUM = ['ryth', 'vesper_vale', 'vendetta', 'cassi_and_issac', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi']
CT_ENUM = ['ryth', 'vesper_vale', 'vendetta', 'cassi', 'issac', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi']


def analyse(mp, team, since):
    mi = MapInfo(mp)
    cat = {}
    for line in (ROOT / 'work/topdb/catalog.jsonl').read_text().splitlines():
        r = json.loads(line)
        cat[r['match']] = r
    games = []
    for f in (ROOT / 'work/topdb/decoded').glob('*.json'):
        r = cat.get(f.stem)
        if r and r['map'] == mp and r['created'] >= since and team in (r['teamA'], r['teamB']):
            games.append((r, json.loads(f.read_text())))
    drafts = collections.Counter()
    opening = collections.defaultdict(collections.Counter)
    hits = collections.defaultdict(collections.Counter)
    buys = collections.defaultdict(list)
    dep, altar, recall_hp = [], collections.Counter(), []
    shop_after = [0, 0]
    party_seqs = []
    wins = 0
    for r, d in games:
        side = 0 if r['teamA'] == team else 1
        wins += (r['winner'] == 'A') == (side == 0)
        mirror = side == 1
        norm = (lambda g: mi.mirror_group.get(g, g)) if mirror else (lambda g: g)
        drafts[tuple(r['draftA'] if side == 0 else r['draftB'])] += 1
        champs = {c['id']: c for c in d['champs']}
        idx = {c['id']: i for i, c in enumerate(d['champs'])}
        frames = {fr[0]: fr[1] for fr in d['frames']}
        mine = {cid for cid, c in champs.items() if c['team'] == side}
        camp_group = {cid: mi.tile_group[(x, y)] for cid, t, x, y, hp in d['camps'] if (x, y) in mi.tile_group}
        seen = set()
        first_hits = []  # (round, type, group)
        for rnd, actor, kind, fx, fy, tx, ty, slot, tk, tid in d['acts']:
            if actor not in mine:
                continue
            t = CH[champs[actor]['type']]
            if kind in (5, 6) and tk == 2 and tid in camp_group and rnd <= 300:
                g = norm(camp_group[tid])
                hits[t][g] += 1
                first_hits.append((rnd, t, g))
                if actor not in seen:
                    seen.add(actor)
                    opening[t][g] += 1
            if kind == 11:
                fr = frames.get(rnd)
                if fr and fr[idx[actor]]:
                    recall_hp.append(fr[idx[actor]][2] / max(1, fr[idx[actor]][3]))
        party_seqs.append(first_hits)
        recalls = {(rnd, actor) for rnd, actor, kind, *_ in d['acts'] if kind == 11 and actor in mine}
        for rnd, team_, g in d['caps']:
            if team_ != side:
                continue
            who = [c for (gr, c, inc, gold, kind) in d['gains'] if gr == rnd and kind == 2 and c in mine]
            for c in who:
                shop_after[1] += 1
                if any((rr, c) in recalls for rr in range(rnd, rnd + 4)):
                    shop_after[0] += 1
        for rnd, team_, actor, amount in d['deps']:
            if team_ != side:
                continue
            dep.append(amount)
            fr = frames.get(rnd)
            if fr and actor in idx and fr[idx[actor]]:
                p = (fr[idx[actor]][0], fr[idx[actor]][1])
                if mirror:
                    p = mi.mirror(p)
                if mi.altars:
                    altar[min(mi.altars, key=lambda q: max(abs(q[0] - p[0]), abs(q[1] - p[1])))] += 1
        per = collections.defaultdict(list)
        for rnd, cid, i, dlt in sorted(d['items']):
            if cid in mine and dlt > 0 and i % 2 == 0:
                fam, rest = divmod(i, 6)
                per[CH[champs[cid]['type']]] += [(fam, rest // 2)] * dlt
        for t, seq in per.items():
            buys[t].append(seq)
    n = len(games)
    draft = list(drafts.most_common(1)[0][0]) if drafts else []
    types = {}
    for t in set(hits) | set(buys):
        tot = sum(hits[t].values()) or 1
        prefs = [(g, round(v / tot, 3)) for g, v in hits[t].most_common(8) if v / tot >= 0.04]
        open_g = opening[t].most_common(1)[0][0] if opening[t] else -1
        # Build: per position the most common purchase across games, 30 long.
        seqs = buys.get(t, [])
        build = []
        for k in range(30):
            c = collections.Counter(s[k] for s in seqs if len(s) > k)
            if not c or sum(c.values()) < max(2, len(seqs) // 4):
                break
            build.append(c.most_common(1)[0][0])
        tail = collections.Counter(x for s in seqs for x in s[len(build):]).most_common(1)
        types[t] = {'prefs': prefs, 'open': open_g, 'build': build, 'tail': tail[0][0] if tail else (build[-1] if build else None)}
    # Party cycle: for the champions sharing an opening camp, the order in which
    # they move from camp to camp (consecutive distinct camps hit), majority vote.
    parties = collections.defaultdict(set)
    for t, tp in types.items():
        parties[tp['open']].add(t)
    cycles = {}
    for open_g, members in parties.items():
        seqs = []
        for hits_ in party_seqs:
            seq = []
            for rnd, t, g in hits_:
                if t in members and (not seq or seq[-1] != g):
                    seq.append(g)
            # collapse ping-pong noise: keep a camp only when hit at least twice in a row window
            seqs.append(seq[:12])
        cyc = []
        for k in range(8):
            c = collections.Counter(s_[k] for s_ in seqs if len(s_) > k)
            if not c:
                break
            cyc.append(c.most_common(1)[0][0])
        # keep the repeating core: stop at the first camp already listed twice
        core = []
        for g in cyc:
            if core.count(g) >= 1 and len(core) >= 2 and g == core[0]:
                break
            core.append(g)
        cycles[open_g] = core
    for t, tp in types.items():
        tp['cycle'] = cycles.get(tp['open'], [])
    a_spawn = [(x, y) for y, row in enumerate(mi.grid) for x, c in enumerate(row) if c == 'S']
    return {'map': mp, 'team': team, 'games': n, 'wins': wins, 'w': mi.w, 'h': mi.h, 'groups': len(mi.groups), 'sym': mi.sym,
            'spawnA': [sum(p[0] for p in a_spawn) // len(a_spawn), sum(p[1] for p in a_spawn) // len(a_spawn)],
            'draft': [DRAFT_ENUM[p] for p in draft], 'deposit': int(statistics.median(dep)) if dep else 60,
            'altar': list(altar.most_common(1)[0][0]) if altar else None,
            'recall_hp': round(statistics.median(recall_hp), 2) if recall_hp else 0.35,
            'shop_after_capture': round(shop_after[0] / max(1, shop_after[1]), 2), 'types': types}


def cpp(plans):
    fam = ['MON', 'POW', 'DUR', 'TRE', 'JUN', 'HOM', 'BRU']
    out = ['#pragma once', '// Generated by scripts/topdb_plans.py from top-team replays. Do not edit by hand.',
           '#include "plan_types.h"', '', 'inline const MapPlan* findPlan(int w, int h, int groups) {']
    for p in plans:
        name = p['map']
        out.append(f"    if (w == {p['w']} && h == {p['h']} && groups == {p['groups']}) {{")
        out.append(f"        static const MapPlan plan = [] {{")
        out.append(f"            MapPlan m;")
        out.append(f"            m.name = \"{name}\";")
        out.append(f"            m.spawnA = vec2{{{p['spawnA'][0]}, {p['spawnA'][1]}}};")
        out.append(f"            m.symmetry = {p['sym']};")
        out.append(f"            m.draft = {{{', '.join('bc::champion_draft::' + d for d in p['draft'])}}};")
        out.append(f"            m.deposit = {p['deposit']};")
        if p['altar']:
            out.append(f"            m.altar = vec2{{{p['altar'][0]}, {p['altar'][1]}}};")
        out.append(f"            m.recallHp = {p['recall_hp']:.2f}f;")
        out.append(f"            m.shopAfterCapture = {p['shop_after_capture']:.2f}f;")
        for t, tp in sorted(p['types'].items()):
            ct = CT_ENUM[CH.index(t)]
            prefs = ', '.join(f'{{{g}, {s:.3f}f}}' for g, s in tp['prefs'])
            build = ', '.join(f'{{{fam[f]}, {st}}}' for f, st in tp['build'])
            tail = f"{{{fam[tp['tail'][0]]}, {tp['tail'][1]}}}" if tp['tail'] else '{POW, 0}'
            cyc = ', '.join(str(g) for g in tp.get('cycle', []))
            out.append(f"            m.types.push_back({{bc::champion_type::{ct}, {tp['open']}, {{{prefs}}}, {{{build}}}, {tail}, {{{cyc}}}}});")
        out.append('            return m;')
        out.append('        }();')
        out.append('        return &plan;')
        out.append('    }')
    out.append('    return nullptr;')
    out.append('}')
    return '\n'.join(out) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='bots/wolves-v15/src/plans.h')
    ap.add_argument('--json', default='work/topdb/plans.json')
    ap.add_argument('--since', default='2026-10-15T00:00')
    a = ap.parse_args()
    plans = []
    for mp, team in SPECIALISTS.items():
        p = analyse(mp, team, a.since)
        plans.append(p)
        print(f"{mp:10s} {team:28s} {p['wins']}/{p['games']} draft {'+'.join(p['draft'])} deposit {p['deposit']} altar {p['altar']} "
              f"recall {p['recall_hp']} shopAfterCap {p['shop_after_capture']}")
        for t, tp in sorted(p['types'].items()):
            print(f"     {t:8s} open g{tp['open']} cycle {tp.get('cycle')} prefs {[(g, s) for g, s in tp['prefs'][:4]]} build {len(tp['build'])} tail {tp['tail']}")
    Path(a.json).write_text(json.dumps(plans, indent=1))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(cpp(plans))
    print('wrote', a.out)


if __name__ == '__main__':
    main()
