#!/usr/bin/env python3
"""Arena run plus PvP balance: wins, deaths and damage dealt/taken for BOT vs OPPS."""
import glob, json, subprocess, sys, os, collections
bot, opps = sys.argv[1], sys.argv[2:]
r = subprocess.run(['python3', 'scripts/arena.py', bot] + opps + ['--jobs', '8'], capture_output=True, text=True)
out = [l for l in r.stdout.splitlines() if l.startswith('out=')][0].split()[0][4:]
tot = collections.defaultdict(collections.Counter)
for sub in sorted(glob.glob(out + '/*-*-[01]')):
    opp = os.path.basename(sub).rsplit('-', 2)[0]
    side = int(sub[-1])
    o = sub + '/insp'
    subprocess.run(['node', 'scripts/inspect_replay.mjs', sub, '--out-dir', o], capture_output=True)
    fs = [x for x in glob.glob(o + '/*.json') if 'summary' not in x]
    if not fs:
        continue
    d = json.load(open(fs[0]))
    t = d['teams']
    c = tot[opp]
    c['games'] += 1
    c['win'] += d['outcome'] == side + 1
    c['dealt'] += sum(e['damage'] for e in d['champion_damage'] if e['actor_team'] == side)
    c['taken'] += sum(e['damage'] for e in d['champion_damage'] if e['actor_team'] != side)
    c['deaths'] += t[side]['deaths']
    c['kills'] += t[1 - side]['deaths']
    c['gems'] += t[side]['submitted_gems']
for opp, c in tot.items():
    n = c['games']
    print(f"{bot} vs {opp:24s} wins {c['win']}/{n} dmg ratio {c['dealt']/max(1,c['taken']):.2f} deaths {c['deaths']/n:.1f} vs {c['kills']/n:.1f} gems {c['gems']/n:.0f}")
