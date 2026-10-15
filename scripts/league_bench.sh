#!/bin/bash
# Usage: scripts/league_bench.sh BOT [BOT...]  - fight-map benchmark vs league models (wins, avg gems, deaths, kills)
P="$(cd "$(dirname "$0")/.." && pwd)"; cd "$P"
OPP="league-economic-3-2 league-economic-5-1 league-economic-6-0 league-focus-leashed-3-2 league-focus-leashed-5-1 league-focus-leashed-6-0"
for b in "$@"; do
  python3 scripts/arena.py $b $OPP --maps packs interlock elkring collision lanes monolith --jobs 8 > /private/tmp/claude-501/bc/lb-$b.txt 2>&1
  python3 - "$b" <<'PY'
import json,glob,os,sys
f=sorted(glob.glob('/private/tmp/claude-501/bc/arena-*/results.json'),key=os.path.getmtime)[-1]
r=[x for x in json.load(open(f)) if 'error' not in x]
n=len(r)
print(f"{sys.argv[1]:14s} n={n} wins {sum(x['win'] for x in r)}  gems {sum(x['gems'] for x in r)/n:5.0f} vs {sum(x['egems'] for x in r)/n:5.0f}  deaths {sum(x['deaths'] for x in r)/n:4.1f} kills {sum(x['kills'] for x in r)/n:4.1f}  rounds {sum(x['rounds'] for x in r)/n:4.0f}")
PY
done
