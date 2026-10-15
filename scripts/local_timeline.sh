#!/bin/bash
# Usage: scripts/local_timeline.sh BOT OPP MAP [SIDE]  - run, decode and list our captures/deposits/recalls
P="$(cd "$(dirname "$0")/.." && pwd)"; cd "$P"
B=$1; O=$2; M=$3; S=${4:-0}
D=/private/tmp/claude-501/bc/lt-$B-$M-$S; rm -rf $D; mkdir -p $D/z
if [ "$S" = "0" ]; then .venv/bin/cambc run $B $O --map maps/$M.map26a --out-dir $D >/dev/null 2>&1; else .venv/bin/cambc run $O $B --map maps/$M.map26a --out-dir $D >/dev/null 2>&1; fi
cp $D/*.repl26a $D/z/game.zip; node scripts/topdb_decode.mjs $D/z --decoded $D/dec >/dev/null 2>&1
python3 - "$D" "$S" <<'PY'
import json,glob,sys
D,S=sys.argv[1],int(sys.argv[2])
d=json.load(open(glob.glob(D+'/dec/*.json')[0]))
CH=['ryth','vesper','vendetta','cassi','issac','stellar','prism','marcella','willow','ren','varg','tavi']
champs={c['id']:c for c in d['champs']}
mine={c for c,v in champs.items() if v['team']==S}
ev=[]
for rnd,team,g in d['caps']:
    if team==S:
        who=[CH[champs[c]['type']] for (gr,c,inc,gold,kind) in d['gains'] if gr==rnd and kind==2 and c in mine]
        ev.append((rnd,f'CAPTURE g{g} by {who}'))
for rnd,team,actor,amount in d['deps']:
    if team==S: ev.append((rnd,f'DEPOSIT {amount} by {CH[champs[actor]["type"]]}'))
for rnd,cid,lost,killer,kind in d['deaths']:
    if cid in mine: ev.append((rnd,f'DEATH {CH[champs[cid]["type"]]}'))
print(' '.join(f"{r}:{e.split()[1] if e.startswith('CAPTURE') else e[:3]}" for r,e in sorted(ev) if e.startswith('CAPTURE'))[:900])
print('final',d['final_round'],d['submitted'])
PY
