#!/bin/bash
# Usage: scripts/camper_scan.sh BOT  - BOT vs the altar camper on every fight map, both sides
P="$(cd "$(dirname "$0")/.." && pwd)"; cd "$P"
B=$1; .venv/bin/cambc build $B >/dev/null 2>&1; .venv/bin/cambc build camper >/dev/null 2>&1
for m in collision corners elkring interlock lanes monolith packs; do for s in 0 1; do echo "$B $m $s"; done; done | \
xargs -P 8 -n 3 sh -c 'D=/private/tmp/claude-501/bc/cs-$0-$1-$2; rm -rf $D; mkdir -p $D/z; if [ $2 = 0 ]; then .venv/bin/cambc run $0 camper --map maps/$1.map26a --out-dir $D >/dev/null 2>&1; else .venv/bin/cambc run camper $0 --map maps/$1.map26a --out-dir $D >/dev/null 2>&1; fi; cp $D/*.repl26a $D/z/g.zip; node scripts/topdb_decode.mjs $D/z --decoded $D/dec >/dev/null 2>&1; python3 scripts/scan_report.py $1 $2 $D/dec/g.json' | sort
