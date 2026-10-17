#!/bin/bash
# Usage: scripts/pool.sh [SRC]  - refresh work/pool/<name>.map26a links to the current map pool (uuid suffixes dropped).
# SRC defaults to maps/. iCloud may evict files under ~/Documents ("dataless"): pull the pool into a folder outside
# it (mkdir X/maps; cd X; cambc maps pull) and pass X/maps.
P="$(cd "$(dirname "$0")/.." && pwd)"; cd "$P"; SRC="${1:-$P/maps}"
rm -rf work/pool; mkdir -p work/pool
for f in "$SRC"/*.map26a; do n=$(basename "$f" .map26a | sed 's/-[0-9a-f]\{8\}-[0-9a-f-]*$//'); ln -s "$f" "work/pool/$n.map26a"; done
ls work/pool | sed 's/.map26a//' | tr '\n' ' '; echo
