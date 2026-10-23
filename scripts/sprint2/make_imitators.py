#!/usr/bin/env python3
"""Expert imitators: copies of a bot that play, map by map, like the teams rated >= 1850 (docs/sprint2/data/experts).

  python3 scripts/sprint2/make_imitators.py [--base tune-ref] [--maps 00corners 00elkring ...] [--name tune-exp]

Writes two bots (git-ignored, under bots/):
  NAME-1: on each map, the experts' most frequent draft (as a set; champions ordered by how often the experts pick them on
          the map), squad on, a cycleRing route over the groups the experts capture at least 4 times per game (ordered by
          their first capture round, at most 6), and deposits at the experts' median size (depMidGems at half);
  NAME-2: the same draft and deposits, squad off, no route.
Both turn off the dense rows bot (it ignores the Tactics), so the expert settings apply on 00rows too.
Maps not listed keep the base bot's behaviour. Prints the settings used per map.

  python3 scripts/sprint2/make_imitators.py --fiches tune-gems
      One fiche per pool map (37) in bots/BOT/src/maps/s2_<map>.h and the dispatcher maps/fiches.h (tune-gems, 21/10):
      cycle (cycleRing) over our-half groups holding a gem cluster or an elk that the experts capture at least once a
      game with a first capture before round 450 (hand review: the later groups sent the team across the map),
      in the order of the experts' most played opening then of their first capture; wolf and
      gold groups only when the opening takes them between two such groups; deposits at the experts' median
      (depMidGems at half); draft = the experts' most played composition without Heart of Ruin, then their other
      champions by frequency (the general order completes it), except on our 8 good server maps (current draft kept)
      and on the two new maps (E21 drafts). HAND holds the hand review. Prints the table for the journal.
"""
import argparse
import gzip
import json
import shutil
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts' / 'sprint2'))
from variant import apply  # noqa: E402

WEAK = ['00rushbait_v2', '00rows', '01gold_rush', '01corridors', '01big_world', '00ambush', '00corners', '00elkring',
        '01shortcut', '01fracture']
ENUM = {'Heart of Ruin': 'heart_of_ruin', 'Vesper Vale': 'vesper_vale', 'Cassi & Issac': 'cassi_and_issac'}


def settings(mp, experts, games):
    e = experts[mp]
    G = games[mp]
    sets = Counter(frozenset(g['draft']) for g in G)
    top = sets.most_common(1)[0][0]
    freq = Counter(c for g in G for c in set(g['draft']))
    draft = sorted(top, key=lambda c: (-freq[c], c))
    route = sorted((g for g in e['groups'] if g['caps_per_game'] >= 4), key=lambda g: g['first_round'])[:6]
    dep = int(e['deposit_median'])
    return dict(draft=[ENUM.get(c, c.lower()) for c in draft], draft_n=sets[top], games=len(G),
                cycle=[tuple(g['center']) for g in route], route=[g['group'] for g in route],
                spawn=tuple(e['spawnA']), sym=int(e['sym']), dep=dep)


GOOD = ['00swirl', '00eight', '00pilgrimage', '00expanse', '00fragment', '00interlock', '01boss_battle', '01elk_arena']
E21 = {'00gemfight': ['ryth', 'cassi_and_issac', 'stellar', 'tavi'],
       '00gem_fields': ['ryth', 'cassi_and_issac', 'stellar', 'varg', 'tavi']}
HAND = {}  # map -> dict of overrides after the hand review (cycle groups, dep, draft)
# Heart of Ruin first on the maps rich in gem clusters (Dorian, 21/10 21h30): its dash destroys every cluster around
# the landing tile. Elsewhere only after a server validation.
HOR_FIRST = ['00gem_fields', '00gemfight', '00packs', '01shortcut', '00reverse_spiral']


def gk(kinds):
    return 'G' in kinds or 'K' in kinds


def fiche(mp, experts, games):
    e, G = experts[mp], games[mp]
    ours = {g['group']: g for g in e['groups'] if g['ours']}
    opening = e['openings'][0][0] if e['openings'] else []
    keep = [g for g in ours.values() if gk(g['kinds']) and g['caps_per_game'] >= 1 and g['first_round'] <= 450]
    keepIds = {g['group'] for g in keep}
    # wolves / gold clusters the opening takes between two G/K groups
    pos = [i for i, x in enumerate(opening) if x in keepIds]
    if len(pos) >= 2:
        for i in range(pos[0] + 1, pos[-1]):
            x = opening[i]
            if x in ours and x not in keepIds and ours[x]['caps_per_game'] >= 1:
                keep.append(ours[x])
                keepIds.add(x)
    order = {x: i for i, x in enumerate(opening)}
    keep.sort(key=lambda g: (order.get(g['group'], 99), g['first_round']))
    keep = keep[:8]
    h = HAND.get(mp, {})
    if 'route' in h:
        keep = [ours[x] for x in h['route']]
    dep = int(h.get('dep', e['deposit_median']))
    freq = Counter(c for g in G for c in set(g['draft']))
    sets = Counter(frozenset(g['draft']) for g in G)
    top = max(sets, key=lambda k: (sets[k], sorted(k)))  # ties broken by name: the output must not depend on hashing
    draft = sorted((c for c in top if c != 'Heart of Ruin'), key=lambda c: (-freq[c], c))
    src = f'experts ({sets[top]}/{len(G)} games)'
    if sets[top] < 3:  # hand review: a composition seen twice says little, take the champions the experts pick most
        draft, src = [], f'experts, champions by pick count ({len(G)} games, no composition seen 3 times)'
    draft += [c for c, _ in sorted(freq.items(), key=lambda x: (-x[1], x[0])) if c not in draft and c != 'Heart of Ruin']
    draft = [ENUM.get(c, c.lower()) for c in draft]
    if mp in GOOD:
        draft, src = [], 'current (good map)'
    elif mp in E21:
        draft, src = E21[mp], 'E21 (server >= 1500)'
    if 'draft' in h:
        draft, src = h['draft'], 'hand'
    if mp in HOR_FIRST:
        draft, src = ['heart_of_ruin'] + [c for c in draft if c != 'heart_of_ruin'], 'Heart of Ruin first, then ' + src
    return dict(route=[g['group'] for g in keep], kinds=[g['kinds'] for g in keep], cycle=[tuple(g['center']) for g in keep],
                spawn=tuple(e['spawnA']), sym=int(e['sym']), dep=dep, draft=draft, draft_src=src, games=len(G))


def write_fiches(bot, experts, games):
    from variant import map_key
    src = ROOT / 'bots' / bot / 'src' / 'maps'
    disp_t, disp_d, rows = [], [], []
    for mp in sorted(experts):
        f = fiche(mp, experts, games)
        w, h, n = map_key(mp)
        ident = 'm' + mp
        pts = ', '.join('{%d, %d}' % c for c in f['cycle'])
        body = [f'    t.name = "{mp}";']
        if f['cycle']:
            body += [f'    t.cycle = {{{pts}}};  // ' + ' '.join(f'g{r}:{k}' for r, k in zip(f['route'], f['kinds'])),
                     f'    t.spawnA = {{{f["spawn"][0]}, {f["spawn"][1]}}};', f'    t.sym = {f["sym"]};', '    t.cycleRing = true;']
        else:
            body += ['    // no group with a gem cluster or an elk taken at least once a game before round 600: cycle unchanged']
        body += [f'    t.depGems = {f["dep"]};', f'    t.depMidGems = {max(1, f["dep"] // 2)};']
        picks = ', '.join(f'D::{c}' for c in f['draft'])
        (src / f's2_{mp}.h').write_text(
            '#pragma once\n#include "tactics.h"\n#include <vector>\n\n'
            f'// {mp} ({w}x{h}, {n} groups). Generated by scripts/sprint2/make_imitators.py --fiches from {f["games"]} expert\n'
            f'// games (docs/sprint2/data/experts, winners >= 1850), then reviewed by hand (HAND in the script). Sprint 2, tune-gems.\n'
            f'inline void fiche_{ident}(Tactics& t) {{\n' + '\n'.join(body) + '\n}\n\n'
            f'// Draft: {f["draft_src"]}; empty = the current order.\n'
            f'inline std::vector<cambc::champion_draft> draft_{ident}() {{\n    using D = cambc::champion_draft;\n'
            f'    return {{{picks}}};\n}}\n', encoding='utf-8')
        disp_t.append(f'    if (w == {w} && h == {h} && g == {n}) {{ fiche_{ident}(t); return true; }}')
        disp_d.append(f'    if (w == {w} && h == {h} && g == {n}) return draft_{ident}();')
        rows.append((mp, f))
    inc = '\n'.join(f'#include "s2_{mp}.h"' for mp, _ in rows)
    (src / 'fiches.h').write_text(
        '#pragma once\n// Sprint 2 fiches (tune-gems): one per pool map, recognised by width, height and group count (37 unique keys).\n'
        '// Generated by scripts/sprint2/make_imitators.py --fiches.\n#include "tactics.h"\n#include <vector>\n' + inc + '\n\n'
        'inline bool applyFiche(Tactics& t, int w, int h, int g) {\n' + '\n'.join(disp_t) + '\n    return false;\n}\n\n'
        'inline std::vector<cambc::champion_draft> ficheDraft(int w, int h, int g) {\n' + '\n'.join(disp_d) + '\n    return {};\n}\n',
        encoding='utf-8')
    print('| Carte | Boucle (groupes, types) | Dépôt | Draft | Source du draft (parties expertes) |')
    print('|---|---|---|---|---|')
    for mp, f in rows:
        loop = ', '.join(f'g{r} {k}' for r, k in zip(f['route'], f['kinds'])) or '(inchangée)'
        print(f"| {mp} | {loop} | {f['dep']}/{max(1, f['dep'] // 2)} | {', '.join(f['draft']) or 'actuel'} | {f['draft_src']} |")


def main():
    if '--fiches' in sys.argv:
        bot = sys.argv[sys.argv.index('--fiches') + 1]
        experts = json.load(open(ROOT / 'docs/sprint2/data/experts/experts.json', encoding='utf-8'))
        games = json.load(gzip.open(ROOT / 'docs/sprint2/data/experts/games.json.gz'))
        write_fiches(bot, experts, games)
        return
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', default='tune-ref')
    ap.add_argument('--maps', nargs='+', default=WEAK)
    ap.add_argument('--name', default='tune-exp')
    a = ap.parse_args()
    experts = json.load(open(ROOT / 'docs/sprint2/data/experts/experts.json', encoding='utf-8'))
    games = json.load(gzip.open(ROOT / 'docs/sprint2/data/experts/games.json.gz'))
    for k in (1, 2):
        dst = ROOT / 'bots' / f'{a.name}-{k}'
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(ROOT / 'bots' / a.base, dst, ignore=shutil.ignore_patterns('.cambc'))
        for mp in a.maps:
            s = settings(mp, experts, games)
            sets = [f'depGems={s["dep"]}', f'depMidGems={max(1, s["dep"] // 2)}']
            if k == 1:
                pts = ', '.join('{%d,%d}' % c for c in s['cycle'])
                sets += ['squad=true', 'cycleRing=true', f'cycle={{{pts}}}', f'spawnA={{{s["spawn"][0]},{s["spawn"][1]}}}',
                         f'sym={s["sym"]}']
            else:
                sets += ['squad=false']
            apply(dst, mp, dst.name, ','.join(s['draft']), sets)
            if k == 1:
                print(f'  {mp}: draft {s["draft"]} ({s["draft_n"]}/{s["games"]} games), route g' +
                      ' g'.join(map(str, s['route'])) + f', deposits {s["dep"]}')
        f = dst / 'src' / 'main.cpp'
        t = f.read_text()
        import re
        f.write_text(re.sub(r'const bool denseRows = [^;]*;', 'const bool denseRows = false;', t))


if __name__ == '__main__':
    main()
