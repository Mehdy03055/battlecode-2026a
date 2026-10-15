#!/usr/bin/env python3
"""Compare offline official-decoder summaries without treating repeated games as independent.

Usage: python3 compare_server_versions.py --v1 OUTPUTS/battlecode-server-v1 \
  --v2 OUTPUTS/battlecode-server-v2 --output OUTPUTS/battlecode-server-v2/comparison
No network access or mutations of the bots, manifests or source archives.
"""
import argparse
import collections
import csv
import hashlib
import json
import statistics
from pathlib import Path


def load_run(root):
    choices = ([root] if root.is_file() else []) + [root / 'analysis' / name / 'summary.json'
               for name in ('validated-turns', 'validated', 'fuel-validated')]
    choices += [root / 'analysis' / 'summary.json']
    source = next((p for p in choices if p.exists()), None)
    if source is None:
        raise SystemExit('No decoded summary found under ' + str(root))
    summary = json.loads(source.read_text())
    matches = summary['matches']
    if not matches:
        raise SystemExit('Decoded summary is empty: ' + str(source))
    indexed = collections.defaultdict(list)
    for match in matches:
        indexed[(match['opponent'], match['map'])].append(match)
    return summary, indexed, source


def canonical(matches):
    """Use earliest recorded batch, retaining repeats separately in provenance."""
    return min(matches, key=lambda m: (m.get('batch') or 0, m['match']))


def detail(match):
    p = Path(match['timeline_path'])
    if not p.exists():
        raise SystemExit('Missing decoded timeline: ' + str(p))
    return json.loads(p.read_text())


def point_at(data, round_number, team=0):
    frames = [r for r in data['rounds'] if r['round'] <= round_number and r['champions']]
    frame = max(frames, key=lambda r: (r['round'], r['input_position']))
    own = [c for c in frame['champions'] if c['team'] == team]
    captures = sum(c['team'] == team and c['round'] <= round_number for c in data['captures'])
    return {
        'round_sampled': frame['round'],
        'gems': frame['submitted_gems'][team],
        'enemy_gems': frame['submitted_gems'][1 - team],
        'captures': captures,
        'enemy_captures': sum(c['team'] == 1 - team and c['round'] <= round_number for c in data['captures']),
        'body_deaths': sum(c.get('deaths') or 0 for c in own),
        'carried_gems': sum(c['gems'] for c in own),
        'gem_losses': frame['observed_gems_lost_on_death'][team],
        'gems_acquired': frame['observed_gems_acquired'][team],
    }


def metric(match, team=0):
    t = match['teams'][team]
    e = match['teams'][1 - team]
    return {
        'win': match['outcome'] == (1 if team == 0 else 2),
        'rounds': match['final_round'],
        'gems': t['submitted_gems'], 'enemy_gems': e['submitted_gems'],
        'first_capture': t['first_capture_round'], 'enemy_first_capture': e['first_capture_round'],
        'captures': t['capture_count'], 'enemy_captures': e['capture_count'],
        'first_deposit': t['first_deposit_round'], 'enemy_first_deposit': e['first_deposit_round'],
        'body_deaths': t['deaths'], 'enemy_body_deaths': e['deaths'],
        'gem_losses': t['observed_gems_lost_on_death'],
        'gems_acquired': t['observed_gems_acquired'], 'carried_gems': t['carried_gems'],
        'earned_gold': t['earned_gold'], 'gold_left': t['gold_left'],
        'fuel_exhausted': t.get('end_turn_reasons', {}).get('FuelExhausted'),
        'turn_rollovers': t.get('turn_rollovers'),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--v1', type=Path, required=True)
    p.add_argument('--v2', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--v2-manifest', type=Path, help='Independent challenge manifest recording frozen opponent selection.')
    args = p.parse_args()
    one, index_one, path_one = load_run(args.v1)
    two, index_two, path_two = load_run(args.v2)
    v2_records = {}
    if args.v2_manifest:
        v2_records = {m['match_id']: m for m in json.loads(args.v2_manifest.read_text()).get('matches', [])}
    rows, pairs, repeat_notes = [], [], []
    for key in sorted(set(index_one) & set(index_two)):
        a, b = canonical(index_one[key]), canonical(index_two[key])
        if a['map_geometry_sha256'] != b['map_geometry_sha256']:
            raise SystemExit('Map geometry differs for ' + str(key))
        da, db = detail(a), detail(b)
        horizon = min(a['final_round'], b['final_round'])
        ma, mb = metric(a), metric(b)
        pa, pb = point_at(da, horizon), point_at(db, horizon)
        row = {'opponent': key[0], 'map': key[1],
               'v1_match': a['match'], 'v2_match': b['match'],
               'opponent_version_frozen_from_v1': v2_records.get(b['match'], {}).get('opponent_version_frozen_from_v1'),
               'comparison_round': horizon}
        for prefix, metrics in [('v1', ma), ('v2', mb), ('common_v1', pa), ('common_v2', pb)]:
            row.update({prefix + '_' + k: v for k, v in metrics.items()})
        for key_metric in ('gems', 'captures', 'body_deaths', 'gem_losses', 'gems_acquired'):
            row['common_delta_' + key_metric] = pb[key_metric] - pa[key_metric]
        row['first_capture_acceleration'] = (ma['first_capture'] - mb['first_capture']
                                             if ma['first_capture'] is not None and mb['first_capture'] is not None else None)
        rows.append(row)
        pairs.append({'opponent': key[0], 'map': key[1], 'v1': a, 'v2': b,
                      'metrics_v1': ma, 'metrics_v2': mb, 'common_round': horizon,
                      'common_v1': pa, 'common_v2': pb})
        for version, values in [('v1', index_one[key]), ('v2', index_two[key])]:
            if len(values) > 1:
                repeat_notes.append({'version': version, 'opponent': key[0], 'map': key[1],
                                     'matches': [m['match'] for m in values],
                                     'same_final_score_round': len(set((m['final_round'], m['teams'][0]['submitted_gems'],
                                                                       m['teams'][1]['submitted_gems']) for m in values)) == 1})
    if not rows:
        raise SystemExit('No common opponent/map pairs.')
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    with (out / 'V1-V2.csv').open('w') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    provenance = {
        'v1_summary': str(path_one), 'v2_summary': str(path_two),
        'v1_source_commit': one.get('source_commit'), 'v2_source_commit': two.get('source_commit'),
        'v1_decoder': one.get('provenance'), 'v2_decoder': two.get('provenance'),
        'comparison_script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'pairing': 'Earliest recorded batch per opponent/map. Geometry must match. Candidate team A (0).',
        'opponent_version_control': 'Previous match frozen from V1, as recorded independently in challenge manifest.' if all(r['opponent_version_frozen_from_v1'] is True for r in rows) else 'Not established for every pair; opponent names alone do not prove identical versions.',
        'limitations': 'Repeats are not independent observations. Final totals have unequal observation durations; common-horizon metrics are also provided. Round snapshots are phase-boundary samples; events have exact rounds.',
    }
    data = {'provenance': provenance, 'common_opponent_map_pairs': len(pairs),
            'unpaired_v1': [list(k) for k in sorted(set(index_one) - set(index_two))],
            'unpaired_v2': [list(k) for k in sorted(set(index_two) - set(index_one))],
            'repeats': repeat_notes, 'rows': rows, 'pairs': pairs}
    (out / 'V1-V2.json').write_text(json.dumps(data, indent=2) + '\n')
    wins_one = sum(r['v1_win'] for r in rows)
    wins_two = sum(r['v2_win'] for r in rows)
    lines = ['# Comparaison serveur V1 / V2', '',
             f'{len(rows)} couples adversaire/carte communs : V1 {wins_one}/{len(rows)} victoires, V2 {wins_two}/{len(rows)}.', '',
             'Les lignes finales peuvent couvrir des durées différentes. Le CSV et le JSON incluent aussi les scores, captures, morts et pertes à la durée commune la plus courte. Les répétitions sont décrites séparément.', '',
             ('Les adversaires ont été sélectionnés via Previous match depuis les défis V1, selon le manifeste indépendant.' if all(r['opponent_version_frozen_from_v1'] is True for r in rows) else 'Les versions adverses ne sont pas établies identiques pour toutes les lignes ; leurs noms seuls ne suffisent pas.'), '',
             '| Adversaire | Carte | Score V1 | Score V2 | Première capture V1/V2 | Captures V1/V2 | Morts de corps V1/V2 | Gemmes perdues V1/V2 |',
             '| --- | --- | --- | --- | --- | --- | --- | --- |']
    for r in rows:
        pair = lambda a, b: f'{a if a is not None else "—"} / {b if b is not None else "—"}'
        lines.append('| ' + ' | '.join([r['opponent'], r['map'],
                     f"{r['v1_gems']}:{r['v1_enemy_gems']}", f"{r['v2_gems']}:{r['v2_enemy_gems']}",
                     pair(r['v1_first_capture'], r['v2_first_capture']), pair(r['v1_captures'], r['v2_captures']),
                     pair(r['v1_body_deaths'], r['v2_body_deaths']), pair(r['v1_gem_losses'], r['v2_gem_losses'])]) + ' |')
    lines += ['', f"Source V1 : `{one.get('source_commit')}` ; source V2 : `{two.get('source_commit')}`.",
              'Les empreintes des archives, cartes, outils officiels et de ce comparateur sont conservées dans V1-V2.json.']
    (out / 'V1-V2.md').write_text('\n'.join(lines) + '\n')
    print(f'Compared {len(rows)} unique pairs; V1 wins={wins_one}, V2 wins={wins_two}; {out}')


if __name__ == '__main__':
    main()
