#!/usr/bin/env python3
"""Make a one-map variant of a bot: a copy of BASE whose draft and/or Tactics knobs change on one map only.

  python3 scripts/sprint2/variant.py NAME --map 01gold_rush [00rows ...] [--base tune-ref]
         [--draft vesper_vale,marcella,heart_of_ruin] [--set squad=true --set depGems=20 ...]
         [--cycle "13,31 13,26" --spawn-a 11,38 --set sym=2] [--nodense]

With several maps, the same change is made on each of them (one block per map). The map is recognised as the bot does it: width, height and camp-group count, read from docs/maps/v100/<map>.txt.
--draft puts the order first in preferred() (src/draft.cpp) for that map. --set adds `t.KEY = VALUE;` on top of the
map's current Tactics (the existing tactics_<x>() when the bot already recognises the map, else the defaults), in
a block at the head of tactics() (src/tactics.cpp). --nodense turns off the dense rows bot (src/main.cpp).
Writes bots/NAME (git-ignored when NAME starts with tune-), without the .cambc build cache.
"""
import argparse
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def map_key(m):
    txt = (ROOT / 'docs' / 'maps' / 'v100' / f'{m}.txt').read_text().splitlines()
    w, h = map(int, re.match(r'MAP (\d+)x(\d+)', txt[0]).groups())
    return w, h, sum(l.startswith('group ') for l in txt)


def apply(dst, mp, name, draft, sets):
    w, h, g = map_key(mp)
    cond = f'w == {w} && h == {h} && groups == {g}'
    if draft:
        f = dst / 'src' / 'draft.cpp'
        s = f.read_text()
        picks = ', '.join(f'D::{c.strip()}' for c in draft.split(','))
        line = f'    if ({cond}) order = {{{picks}}};  // {mp}: variant {name}\n'
        anchor = '    // General order: two bodies first'
        assert anchor in s
        # Before the general fill, replacing whatever the per-map table chose.
        s = s.replace(anchor, line + anchor, 1)
        f.write_text(s)
    if sets:
        f = dst / 'src' / 'tactics.cpp'
        s = f.read_text()
        m = re.search(r'if \(' + re.escape(cond) + r'\) return (tactics_\w+)\(\);', s)
        base = f'{m.group(1)}()' if m else 'Tactics()'
        body = ' '.join(f't.{kv.split("=", 1)[0].strip()} = {kv.split("=", 1)[1].strip()};' for kv in sets)
        block = (f'    if ({cond}) {{  // {mp}: variant {name}\n'
                 f'        Tactics t = {base}; if (!m_named(t)) t.name = "{mp}"; {body}\n        return t;\n    }}\n')
        anchor = '        const int groups = int(cambc::map::camp_groups().size());\n'
        assert anchor in s
        s = s.replace(anchor, anchor + block, 1)
        if 'm_named' not in s.split('const Tactics& tactics()')[0]:
            s = s.replace('#include "maps/all.h"\n', '#include "maps/all.h"\n#include <cstring>\n'
                          'static bool m_named(const Tactics& t) { return std::strcmp(t.name, "default") != 0; }\n', 1)
        f.write_text(s)
    print(f'{name}: {mp} ({cond})' + (f', draft {draft}' if draft else '') + (f', tactics {sets}' if sets else ''))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('name')
    ap.add_argument('--map', nargs='+', required=True)
    ap.add_argument('--base', default='tune-ref')
    ap.add_argument('--draft')
    ap.add_argument('--set', action='append', default=[])
    ap.add_argument('--cycle', help='group centres "x,y x,y ..." in the frame of spawn A')
    ap.add_argument('--spawn-a')
    ap.add_argument('--nodense', action='store_true')
    a = ap.parse_args()
    src, dst = ROOT / 'bots' / a.base, ROOT / 'bots' / a.name
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns('.cambc'))
    sets = list(a.set)
    if a.cycle:
        pts = ', '.join('{%s}' % p for p in a.cycle.split())
        sets.append(f'cycle={{{pts}}}')
    if a.spawn_a:
        sets.append(f'spawnA={{{a.spawn_a}}}')
    for mp in a.map:
        apply(dst, mp, a.name, a.draft, sets)
    if a.nodense:
        f = dst / 'src' / 'main.cpp'
        s = f.read_text()
        s2 = re.sub(r'const bool denseRows = [^;]*;', 'const bool denseRows = false;', s)
        assert s2 != s
        f.write_text(s2)
        print(f'{a.name}: dense rows bot off')


if __name__ == '__main__':
    main()
