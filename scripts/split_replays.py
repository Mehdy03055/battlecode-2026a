#!/usr/bin/env python3
"""Split topreplays-*.bin (scripts/download_top_replays.js) into OUT/<match>.zip.
Usage: python3 scripts/split_replays.py ~/Downloads/topreplays-0.0.3.bin work/topdb2/replays"""
import sys
from pathlib import Path
data = Path(sys.argv[1]).read_bytes(); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
i = n = 0
while i < len(data):
    mid = data[i:i + 36].decode(); size = int(data[i + 36:i + 44], 16); i += 44
    (out / f'{mid}.zip').write_bytes(data[i:i + size]); i += size; n += 1
print(n, 'replays written to', out)
