#!/bin/bash
# Usage: scripts/pace_idle.sh BOT [BOT...]  - rounds to reach 1000 vs idle on every map, both sides
P="$(cd "$(dirname "$0")/.." && pwd)"; cd "$P"
for b in "$@"; do .venv/bin/cambc build $b >/dev/null 2>&1; done
for b in "$@"; do for m in collision corners elkring expanse interlock lanes monolith packs rows; do for s in 0 1; do echo "$b $m $s"; done; done; done | \
xargs -P 8 -n 3 sh -c 'D=/private/tmp/claude-501/bc/pace-$0-$1-$2; rm -rf $D; mkdir -p $D; if [ $2 = 0 ]; then .venv/bin/cambc run $0 idle --map maps/$1.map26a --statistics $D/s.json --out-dir $D >/dev/null 2>&1; else .venv/bin/cambc run idle $0 --map maps/$1.map26a --statistics $D/s.json --out-dir $D >/dev/null 2>&1; fi'
python3 - "$@" <<'PY'
import json,sys
maps=['collision','corners','elkring','expanse','interlock','lanes','monolith','packs','rows']
print(f"{'bot':14s} "+' '.join(f'{m[:6]:>11s}' for m in maps)+'   total')
for b in sys.argv[1:]:
    row=[];tot=0
    for m in maps:
        rr=[]
        for s in (0,1):
            try: rr.append(json.load(open(f'/private/tmp/claude-501/bc/pace-{b}-{m}-{s}/s.json'))['round'])
            except Exception: rr.append(9999)
        row.append(f'{rr[0]:5d}/{rr[1]:<5d}'); tot+=sum(rr)
    print(f"{b:14s} "+' '.join(row)+f'   {tot}')
PY
