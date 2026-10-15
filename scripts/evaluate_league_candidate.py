#!/usr/bin/env python3
"""Evaluate one frozen candidate against an existing frozen model league."""
import argparse
import concurrent.futures as cf
import json
import shutil
import time
from pathlib import Path
from leader_model_league import ROOT, build, match, sha, source_sha


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('candidate')
    ap.add_argument('league',type=Path)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--jobs',type=int,default=6)
    a=ap.parse_args()
    original=json.loads((a.league/'manifest.json').read_text())
    models=original['models']
    for m in models:
        if source_sha(m['name'])!=original['source_sha256'][m['name']]:
            raise ValueError('Model source changed: '+m['name'])
        if sha(ROOT/'bots'/m['name']/'.cambc/build/bot-injected.wasm')!=original['injected_wasm_sha256'][m['name']]:
            raise ValueError('Model binary changed: '+m['name'])
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    source=source_sha(a.candidate);_,binary=build(a.candidate)
    shutil.copytree(ROOT/'bots'/a.candidate/'src',out/'source_snapshot'/a.candidate/'src')
    jobs=[(a.candidate,m,mp,side,out) for m in models for mp in original['map_sha256'] for side in (0,1)]
    manifest=dict(candidate=a.candidate,source_sha256=source,injected_wasm_sha256=binary,
        original_league_manifest_sha256=sha(a.league/'manifest.json'),expected_matches=len(jobs),
        warning=original['warning'],models=models,map_sha256=original['map_sha256'])
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2))
    rows=[];start=time.monotonic()
    with (out/'results.jsonl').open('w') as f,cf.ThreadPoolExecutor(a.jobs) as pool:
        for future in cf.as_completed([pool.submit(match,j) for j in jobs]):
            r=future.result();rows.append(r);f.write(json.dumps(r)+'\n');f.flush()
            if len(rows)%100==0 or len(rows)==len(jobs):
                print(f'{len(rows)}/{len(jobs)} full fixtures, elapsed {time.monotonic()-start:.0f}s',flush=True)
    if source_sha(a.candidate)!=source or sha(ROOT/'bots'/a.candidate/'.cambc/build/bot-injected.wasm')!=binary:
        raise ValueError('Candidate changed during league')
    for m in models:
        if source_sha(m['name'])!=original['source_sha256'][m['name']]:raise ValueError('Model changed')
        if sha(ROOT/'bots'/m['name']/'.cambc/build/bot-injected.wasm')!=original['injected_wasm_sha256'][m['name']]:raise ValueError('Model binary changed')
    for mp,digest in original['map_sha256'].items():
        if sha(ROOT/'maps'/(mp+'.map26a'))!=digest:raise ValueError('Map changed')
    summary=dict(inputs_stable=True,executed=len(rows),expected=len(jobs),candidate=a.candidate,splits={})
    for split in ['all','training','validation']:
        rs=[r for r in rows if r['status']=='complete' and (split=='all' or r['split']==split)]
        clean=[r for r in rs if r['clean']]
        summary['splits'][split]=dict(wins=sum(r['win'] for r in rs),games=len(rs),
            clean_wins=sum(r['win'] for r in clean),clean_games=len(clean),
            faults=sum(r['faults'] for r in rs),logged_errors=sum(r['logged_errors'] for r in rs),
            per_map={mp:dict(wins=sum(r['win'] for r in rs if r['map']==mp),games=sum(r['map']==mp for r in rs)) for mp in original['map_sha256']})
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2),flush=True)


if __name__=='__main__':main()
