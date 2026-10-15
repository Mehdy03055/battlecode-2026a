#!/bin/bash
# Usage: scripts/freeze_scan.sh BOT  - count long standstills (>=30 rounds) of BOT's champions over fight maps x opponents x sides
P="$(cd "$(dirname "$0")/.." && pwd)"; cd "$P"
B=$1; .venv/bin/cambc build $B >/dev/null 2>&1
for o in wolves-v14 v5ref league-focus-leashed-3-2 league-economic-3-2; do .venv/bin/cambc build $o >/dev/null 2>&1; done
for m in collision corners elkring interlock lanes monolith packs; do for o in wolves-v14 v5ref league-focus-leashed-3-2 league-economic-3-2; do for s in 0 1; do echo "$B $o $m $s"; done; done; done | \
xargs -P 8 -n 4 sh -c 'D=/private/tmp/claude-501/bc/fs-$0-$1-$2-$3; rm -rf $D; mkdir -p $D/z; if [ $3 = 0 ]; then .venv/bin/cambc run $0 $1 --map maps/$2.map26a --out-dir $D >/dev/null 2>&1; else .venv/bin/cambc run $1 $0 --map maps/$2.map26a --out-dir $D >/dev/null 2>&1; fi; cp $D/*.repl26a $D/z/g.zip; node scripts/topdb_decode.mjs $D/z --decoded $D/dec >/dev/null 2>&1; echo "$2 $1 side$3 $(python3 scripts/find_freezes.py $D/dec/g.json --side $3 --min 30 | tail -1 | cut -d: -f2)"' | sort > /private/tmp/claude-501/bc/fscan-$B.txt
awk '{n+=$NF; if($NF>0) bad++} END{print "runs",NR,"with freezes",bad+0,"total freezes",n}' /private/tmp/claude-501/bc/fscan-$B.txt
awk '$NF>0' /private/tmp/claude-501/bc/fscan-$B.txt | head -20
