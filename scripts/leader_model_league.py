#!/usr/bin/env python3
"""Reproducible stress league against public-replay-inspired models, NOT private leader bots.

Default: 2 candidates x 56 models x 9 official maps x 2 sides = 2016 full games.
Every model combines an observed draft with one of two local policy families and
four behaviour profiles. No repeated deterministic fixture is counted as new evidence.
"""
import argparse
import concurrent.futures as cf
import hashlib
import json
import re
import shutil
import subprocess
import time
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / '.venv/bin/cambc'
DRAFT = ['ryth', 'vesper_vale', 'vendetta', 'cassi_and_issac', 'stellar',
         'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi']
MAPS = {'collision': (41, 41, 20), 'corners': (71, 71, 30),
        'elkring': (30, 30, 10), 'expanse': (80, 80, 30),
        'interlock': (40, 40, 16), 'lanes': (90, 30, 42),
        'monolith': (50, 50, 22), 'packs': (31, 31, 8), 'rows': (50, 50, 9)}
GROUPS = ['6a46b568-4855-40e8-b856-23770b934469', '5b58ac5b-1bf1-4638-9169-d69f5a166e66',
          '4a8b4760-6ba6-4e29-84d3-9cd8de9b9140', '9cf6bdfb-c29d-4677-b994-ff073f0150ea',
          '048e7afb-73e1-4c4b-8e87-78046a614ee9', '4c194fd7-b345-4793-b2cd-de7a448c0ad6',
          '044804f1-025b-486a-8ddb-08730d989463', '77611d65-7c2d-409c-b89a-f264ef14e230',
          '4158a2da-12ef-43ec-a77c-9cf4ddd939cf', 'b5202c7c-337c-431a-aa7a-e192154f17b2',
          'a7d658e1-c21d-4d29-a053-1a0ecf3016e0', 'f569e29a-dc0a-4fd8-acbd-ebc13ae554a3']


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_sha(name):
    base = ROOT / 'bots' / name
    h = hashlib.sha256()
    for p in sorted((base / 'src').rglob('*')):
        if p.is_file():
            h.update(str(p.relative_to(base)).encode())
            h.update(p.read_bytes())
    return h.hexdigest()


def observed_drafts(out):
    drafts = {}
    for gid in GROUPS:
        cache = ROOT / 'work/recovery' / (gid + '.json')
        if cache.exists():
            data = json.loads(cache.read_text())
        else:
            with urllib.request.urlopen('https://2026a.battlecode.co.uk/api/v1/match-groups/' + gid, timeout=30) as r:
                data = json.load(r)
        (out / (gid + '.json')).write_text(json.dumps(data, indent=2))
        sides = data['group']['sides']
        opponent = next(i for i, s in enumerate(sides) if s['teamName'] != 'Hidden Wolves ESILV')
        name = sides[opponent]['teamName']
        for m in data['matches']:
            # Published labels are official map names.
            mp = (m.get('label') or '').lower()
            if mp not in MAPS:
                published_map = m.get('map')
                mp = (published_map if isinstance(published_map, str) else (published_map or {}).get('name', '')).lower()
            if mp not in MAPS:
                raise ValueError('Unrecognised map in public match: ' + str(m['label']))
            picks = m['statistics']['teams'][opponent]['draftPicks']
            drafts.setdefault(name, {})[mp] = picks
    for name, maps in drafts.items():
        if set(maps) != set(MAPS):
            raise ValueError('Incomplete public draft evidence for ' + name)
    drafts['caster-reference'] = {m: [0, 4, 5, 8, 10] for m in MAPS}
    return drafts


def draft_source(picks):
    cases = []
    for mp, (w, h, groups) in MAPS.items():
        order = picks[mp] + [p for p in range(11) if p not in picks[mp]]
        names = ','.join('D::' + DRAFT[p] for p in order)
        cases.append(f'if(w=={w} && h=={h} && n=={groups}) order={{{names}}};')
    return '''#include <cambc.h>
#include <algorithm>
#include <vector>
#include "draft.h"
void play_draft() {
 using D=cambc::champion_draft;
 const int w=cambc::map::width(), h=cambc::map::height(), n=cambc::map::camp_groups().size();
 std::vector<D> order;
 ''' + '\n '.join(cases) + '''
 if(order.empty()) order={D::cassi_and_issac,D::stellar,D::ren,D::ryth,D::varg,D::tavi,D::prism,D::vendetta,D::willow,D::marcella,D::vesper_vale};
 const auto mine=cambc::draft::current_draft(cambc::team::ally);
 for(auto p:order) if(std::find(mine.begin(),mine.end(),p)==mine.end()) {cambc::draft::pick(p);return;}
}
'''


def generate_models(drafts, prefix='league'):
    models = []
    for family, base in [('economic', 'wolves-v4'), ('focus-leashed', 'wolves-leashed-burst-v5')]:
        for leader_idx, (leader, picks) in enumerate(sorted(drafts.items())):
            for profile in range(4):
                name = f'{prefix}-{family}-{leader_idx}-{profile}'
                dest = ROOT / 'bots' / name
                if dest.exists():
                    raise FileExistsError('Preserving existing model; use its existing league: ' + name)
                shutil.copytree(ROOT / 'bots' / base / 'src', dest / 'src')
                (dest / '.gitignore').write_text('.cambc/\ncompile_commands.json\n')
                (dest / 'src/draft.cpp').write_text(draft_source(picks))
                if family == 'economic':
                    heal = [0.35, 0.55, 0.35, 0.55][profile]
                    squad = int(profile >= 2)
                    (dest / 'src/tune.h').write_text(f'''#pragma once
#define P_LOW_HP {heal}f
#define P_LOW_HP_VARG {heal}f
#define P_SQUAD {squad}
#define P_ENGAGE {0.9 if squad else 1.4}f
#define P_CASSI_FOLLOW 0
#define P_FIGHT_LOG 0
''')
                else:
                    p = dest / 'src/bot.cpp'
                    text = p.read_text()
                    radius, duration = [6, 8, 10, 12][profile], [8, 12, 18, 24][profile]
                    text = text.replace('pursuit_deadline=round+12;', f'pursuit_deadline=round+{duration};')
                    text = text.replace('dist(p,pursuit_origin)<=8', f'dist(p,pursuit_origin)<={radius}')
                    text = text.replace('dist(pos,pursuit_origin)>8', f'dist(pos,pursuit_origin)>{radius}')
                    text = text.replace('around(pursuit_origin,8)', f'around(pursuit_origin,{radius})')
                    text = text.replace('me.max_health()*0.16f', f'me.max_health()*{[0.16,0.25,0.35,0.45][profile]}f')
                    p.write_text(text)
                models.append(dict(name=name, family=family, observed_draft_team=leader,
                                   profile=profile, split='validation' if profile == 3 else 'training',
                                   base=base, base_source_sha256=source_sha(base),
                                   source_sha256=source_sha(name), draft_picks_by_map=picks))
    return models


def build(name):
    r = subprocess.run([str(CLI), 'build', name], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(name + ': ' + r.stdout + r.stderr)
    return name, sha(ROOT / 'bots' / name / '.cambc/build/bot-injected.wasm')


def match(job):
    candidate, model, mp, side, out = job
    a, b = (candidate, model['name']) if side == 0 else (model['name'], candidate)
    dest = out / 'matches' / candidate / model['name'] / f'{mp}-{side}'
    dest.mkdir(parents=True)
    stats = dest / 'stats.json'
    r = subprocess.run([str(CLI), 'run', a, b, '--map', str(ROOT / 'maps' / (mp + '.map26a')),
                        '--statistics', str(stats), '--out-dir', str(dest)],
                       cwd=ROOT, capture_output=True, text=True, timeout=180)
    (dest / 'run.log').write_text(r.stdout + r.stderr)
    row = dict(candidate=candidate, model=model['name'], map=mp, side='AB'[side],
               split=model['split'], status='error', artifacts=str(dest.relative_to(ROOT)))
    if r.returncode or not stats.exists():
        return row
    s = json.loads(stats.read_text())
    own, other = s['teams'][side], s['teams'][1-side]
    champs = [c for c in s['champions'] if c['team'] == side]
    logs = [0, 0]
    for p in dest.glob('*.repl26a'):
        with zipfile.ZipFile(p) as z:
            for i, name in enumerate(['team-a.stdout', 'team-b.stdout']):
                if name in z.namelist():
                    logs[i] += len(re.findall(rb'bot error:[^\r\n]*', z.read(name)))
    row.update(status='complete', win=s['outcome'] == ['teamA', 'teamB'][side],
               rounds=s['round'], gems=own['submittedGems'], enemy_gems=other['submittedGems'],
               faults=s['botFaults'][side], enemy_faults=s['botFaults'][1-side],
               logged_errors=logs[side], enemy_logged_errors=logs[1-side],
               draft=own['draftPicks'], enemy_draft=other['draftPicks'],
               deaths=sum(c['deaths'] for c in champs), kills=sum(c['kills'] for c in champs),
               carried_gems=sum(c['gems'] for c in champs),
               clean=not any(s['botFaults']) and not any(logs))
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--candidates', nargs='+', default=['wolves-v4', 'wolves-v12'])
    ap.add_argument('--out', required=True)
    ap.add_argument('--jobs', type=int, default=6)
    ap.add_argument('--model-prefix', default='league', help='Use a new prefix to preserve models from an earlier campaign')
    a = ap.parse_args()
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=False)
    evidence = out / 'public-evidence'
    evidence.mkdir()
    if not re.fullmatch(r'[a-z0-9-]+', a.model_prefix):
        raise ValueError('Model prefix must contain lowercase letters, digits or hyphens')
    models = generate_models(observed_drafts(evidence), a.model_prefix)
    names = a.candidates + [m['name'] for m in models]
    sources = {n: source_sha(n) for n in names}
    snapshot = out / 'source_snapshot'
    for n in names:
        shutil.copytree(ROOT / 'bots' / n / 'src', snapshot / n / 'src')
    started = time.monotonic()
    with cf.ThreadPoolExecutor(min(a.jobs, 4)) as pool:
        binaries = dict(pool.map(build, names))
    jobs = [(c, m, mp, side, out) for c in a.candidates for m in models for mp in MAPS for side in (0, 1)]
    manifest = dict(schema_version=1, warning='Synthetic local policies using public observed drafts. NOT private leader code; NOT evidence of wins against actual leaders.',
                    candidates=a.candidates, models=models, source_sha256=sources,
                    injected_wasm_sha256=binaries, map_sha256={m: sha(ROOT/'maps'/(m+'.map26a')) for m in MAPS},
                    expected_matches=len(jobs), deterministic_repeats=0,
                    git_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                    cli=subprocess.check_output([str(CLI),'--version'],text=True).strip(),
                    validation_rule='Profile 3 withheld from tuning; drafts are observations, behaviours are local hypotheses. No candidate changes during this run.')
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2))
    rows = []
    with (out / 'results.jsonl').open('w') as f, cf.ThreadPoolExecutor(a.jobs) as pool:
        for future in cf.as_completed([pool.submit(match, j) for j in jobs]):
            row = future.result()
            rows.append(row)
            f.write(json.dumps(row) + '\n'); f.flush()
            if len(rows) % 100 == 0 or len(rows) == len(jobs):
                print(f'{len(rows)}/{len(jobs)} full fixtures, elapsed {time.monotonic()-started:.0f}s', flush=True)
    for name, expected in sources.items():
        if source_sha(name) != expected:
            raise RuntimeError('Source changed during league: ' + name)
        if sha(ROOT/'bots'/name/'.cambc/build/bot-injected.wasm') != binaries[name]:
            raise RuntimeError('Binary changed during league: ' + name)
    summary = dict(inputs_stable=True, executed=len(rows), expected=len(jobs), candidates={})
    for c in a.candidates:
        rs = [r for r in rows if r['candidate'] == c]
        summary['candidates'][c] = {}
        for split in ['all', 'training', 'validation']:
            subset = [r for r in rs if r['status'] == 'complete' and (split == 'all' or r['split'] == split)]
            clean = [r for r in subset if r['clean']]
            summary['candidates'][c][split] = dict(wins=sum(r['win'] for r in subset), games=len(subset),
                clean_wins=sum(r['win'] for r in clean), clean_games=len(clean),
                faults=sum(r['faults'] for r in subset), logged_errors=sum(r['logged_errors'] for r in subset),
                per_map={mp:dict(wins=sum(r['win'] for r in subset if r['map']==mp),games=sum(r['map']==mp for r in subset)) for mp in MAPS})
    (out / 'summary.json').write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == '__main__':
    main()
