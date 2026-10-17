#!/bin/bash
# Usage: scripts/pace_one.sh BOT MAP [OPP]  - rounds to 1000 vs OPP (default idle) on one pool map, both sides
P="$(cd "$(dirname "$0")/.." && pwd)"; cd "$P"; B=$1; M=$2; O=${3:-idle}
.venv/bin/cambc build $B >/dev/null 2>&1; .venv/bin/cambc build --release $B >/dev/null 2>&1; .venv/bin/cambc build --release $O >/dev/null 2>&1
for s in 0 1; do echo $s; done | xargs -P 2 -n 1 sh -c 'D=/private/tmp/claude-501/bc/pace-'$B'-'$M'-$0; [ '$O' != idle ] && D=$D-'$O'; rm -rf $D; mkdir -p $D; if [ $0 = 0 ]; then .venv/bin/cambc run '$B' '$O' --map work/pool/'$M'.map26a --statistics $D/s.json --json --release --out-dir $D >/dev/null 2>&1; else .venv/bin/cambc run '$O' '$B' --map work/pool/'$M'.map26a --statistics $D/s.json --json --release --out-dir $D >/dev/null 2>&1; fi'
python3 - $B $M $O <<'PY'
import json,sys
sys.path.insert(0,'scripts')
from statsjson import load
b,m,o=sys.argv[1:]
out=[]
for s in (0,1):
    D=f'/private/tmp/claude-501/bc/pace-{b}-{m}-{s}'+('' if o=='idle' else f'-{o}')
    try:
        d=load(D+'/s.json'); out.append(f"{d['round']}({d.get('winner','?')})")
    except Exception as e: out.append('ERR')
print(b,m,'vs',o,' '.join(out))
PY
