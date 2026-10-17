"""Read a `cambc run --statistics X --json` summary in the old flat layout (round, outcome, teams, champions).
cambc 2.2 (engine 0.0.3) nests these under match/teams/champions[].metrics with string numbers."""
import json


def load(path):
    d = json.load(open(path))
    if 'round' in d:
        return d
    num = lambda v: float(v) if isinstance(v, str) and '.' in v else int(v) if isinstance(v, str) else v
    side = lambda t: 0 if t == 'teamA' else 1
    champs = []
    for c in d['champions']:
        m = {k: num(v) for k, v in c['metrics'].items()}
        m.update(team=side(c['team']), name=c['name'], id=c['id'])
        champs.append(m)
    teams = sorted(({'submittedGems': int(t['submittedGems']), 'team': side(t['team'])} for t in d['teams']), key=lambda t: t['team'])
    return {'round': d['match']['roundsCompleted'], 'outcome': d['match']['outcome'], 'teams': teams,
            'champions': champs, 'botFaults': [0, 0], 'winner': d['match']['outcome']}
