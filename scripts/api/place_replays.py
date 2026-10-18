"""Split the experts-6-9.bin downloaded by download_experts.js into replays/experts/<map>/<team>_<W|L>_<side>_<id>.repl26a.
Usage: python place_replays.py [PATH_TO_BIN=~/Downloads/experts-6-9.bin]"""
import json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
HERE = os.path.join(ROOT, 'work', 'api')
src = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/Downloads/experts-6-9.bin')
ids = json.load(open(os.path.join(HERE, 'replay_ids.json'), encoding='utf-8'))
data = open(src, 'rb').read()
i = n = 0
while i < len(data):
    mid = data[i:i + 36].decode(); size = int(data[i + 36:i + 44], 16); i += 44
    out = os.path.join(ROOT, ids[mid]['file'] if mid in ids else f'replays/experts/other/{mid}.repl26a')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    blob = data[i:i + size]; i += size
    if blob[:2] != b'PK':
        print('not ready (pending), skipped:', mid); continue
    open(out, 'wb').write(blob); n += 1
print(n, 'replays written (see work/api/replay_ids.json for their paths)')
