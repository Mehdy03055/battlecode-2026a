#!/bin/bash
# Usage: scripts/modes.sh BOT OPP MAP [ROUNDS]  - time split per champion of a debug build
P="$(cd "$(dirname "$0")/.." && pwd)"; cd "$P"
B=$1; O=$2; M=$3; R=${4:-2000}
rm -rf bots/$B-dbg && cp -r bots/$B bots/$B-dbg && rm -rf bots/$B-dbg/.cambc
sed -i '' 's/#include "bot.h"/#define WOLVES_DEBUG 1\n#include "bot.h"/' bots/$B-dbg/src/bot.cpp
.venv/bin/cambc build $B-dbg 2>&1 | grep " error"
D=/private/tmp/claude-501/bc/modes-$M; rm -rf $D
.venv/bin/cambc run $B-dbg $O --map maps/$M.map26a --rounds $R --out-dir $D 2>&1 | grep -E "wins|Unfinished"
python3 - "$D" <<'PY'
import zipfile,glob,sys,re
f=glob.glob(sys.argv[1]+'/*.repl26a')[0];s=zipfile.ZipFile(f).read('team-a.stdout').decode(errors='replace').replace('\x00','')
last={}
for l in s.splitlines():
    if l.startswith('M r'):
        parts=l.split(); last[parts[2]]=(parts[1],parts[3:])
tot={}
for k,(r,ms) in sorted(last.items()):
    d=dict(x.split('=') for x in ms); n=sum(int(v) for v in d.values())
    print(k,r,' '.join(f"{a}={int(b)*100//n}%" for a,b in sorted(d.items(),key=lambda x:-int(x[1]))))
    for a,b in d.items(): tot[a]=tot.get(a,0)+int(b)
n=sum(tot.values()); print('ALL',' '.join(f"{a}={b*100//n}%" for a,b in sorted(tot.items(),key=lambda x:-x[1])))
PY
