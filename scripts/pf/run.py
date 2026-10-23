#!/usr/bin/env python3
"""Run BOT vs OPP on maps, both sides; keep per-game stdout of BOT + result. Usage: run.py BOT OPP TAG [maps...]"""
import subprocess, sys, os, zipfile, json, re, concurrent.futures as cf
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; POOL = ROOT/'work/pool'
bot, opp, tag = sys.argv[1:4]; maps = sys.argv[4:] or sorted(p.stem for p in POOL.glob('*.map26a'))
out = ROOT/'work/pf'/tag; out.mkdir(parents=True, exist_ok=True)
env = dict(os.environ, PATH=os.path.expanduser('~/.local/bin')+':'+os.environ['PATH'], CAMBC_NO_UPDATE_CHECK='1')
for b in {bot, opp}:
    subprocess.run(['cambc','build',b,'--release'],cwd=ROOT,env=env,check=True,capture_output=True)
def one(job):
    m, side = job
    a, b = (bot, opp) if side == 'A' else (opp, bot)
    d = out/f'{m}-{side}'; d.mkdir(exist_ok=True)
    r = subprocess.run(['cambc','run',a,b,'--map',str(POOL/f'{m}.map26a'),'--release','--out-dir',str(d)],cwd=ROOT,env=env,capture_output=True,text=True)
    txt = r.stdout + r.stderr
    rep = next(d.glob('*.repl26a'), None)
    res = {'map': m, 'side': side}
    mm = re.search(r'Team (A|B) \((\S+)\) wins: (.*)', txt)
    res['winner'] = mm.group(2) if mm else None; res['why'] = mm.group(3) if mm else txt[-300:]
    for line in txt.splitlines():
        t = line.split()
        if len(t) >= 4 and t[0] in ('A', 'B') and t[1] in (bot, opp) and t[2].isdigit():
            res[('me' if t[1] == bot and t[0] == side else 'op') + '_gems'] = int(t[2])
            res[('me' if t[1] == bot and t[0] == side else 'op') + '_deaths'] = int(t[4])
    if rep:
        z = zipfile.ZipFile(rep)
        log = z.read('team-a.stdout' if side == 'A' else 'team-b.stdout').decode('utf-8', 'replace').replace('\x00', '')
        (d/'me.log').write_text(log)
        rep.unlink()  # keep disk small
    return res
jobs = [(m, s) for m in maps for s in 'AB']
with cf.ThreadPoolExecutor(int(os.environ.get('JOBS', '2'))) as ex:
    results = list(ex.map(one, jobs))
(out/'results.jsonl').write_text('\n'.join(json.dumps(r) for r in results))
w = sum(r['winner'] == bot for r in results); print(f'{tag}: {w}/{len(results)} wins')
