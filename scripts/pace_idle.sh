#!/bin/bash
# Usage: scripts/pace_idle.sh BOT [BOT...]  - rounds to reach 1000 vs idle on every map, both sides
P="$(cd "$(dirname "$0")/.." && pwd)"; cd "$P"
.venv/bin/cambc build --release idle >/dev/null 2>&1
for b in "$@"; do .venv/bin/cambc build $b >/dev/null 2>&1; .venv/bin/cambc build --release $b >/dev/null 2>&1; done
for b in "$@"; do for m in $(ls work/pool | sed "s/.map26a//"); do for s in 0 1; do echo "$b $m $s"; done; done; done | \
xargs -P 8 -n 3 sh -c 'D=/private/tmp/claude-501/bc/pace-$0-$1-$2; rm -rf $D; mkdir -p $D; if [ $2 = 0 ]; then .venv/bin/cambc run $0 idle --map work/pool/$1.map26a --statistics $D/s.json --json --release --out-dir $D >/dev/null 2>&1; else .venv/bin/cambc run idle $0 --map work/pool/$1.map26a --statistics $D/s.json --json --release --out-dir $D >/dev/null 2>&1; fi'
python3 - "$@" <<'PY'
import json,sys
sys.path.insert(0,'scripts')
from statsjson import load
import os
maps=sorted(f[:-7] for f in os.listdir('work/pool'))
print(f"{'bot':14s} "+' '.join(f'{m[:6]:>11s}' for m in maps)+'   total')
for b in sys.argv[1:]:
    row=[];tot=0
    for m in maps:
        rr=[]
        for s in (0,1):
            try: rr.append(load(f'/private/tmp/claude-501/bc/pace-{b}-{m}-{s}/s.json')['round'])
            except Exception: rr.append(9999)
        row.append(f'{rr[0]:5d}/{rr[1]:<5d}'); tot+=sum(rr)
    print(f"{b:14s} "+' '.join(row)+f'   {tot}')
PY
