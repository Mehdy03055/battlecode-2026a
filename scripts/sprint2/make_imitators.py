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


def main():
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
