#!/usr/bin/env python3
"""Local full-game comparison, all selected maps and both starting positions."""
import argparse, concurrent.futures, csv, datetime, hashlib, json, re, subprocess, time, zipfile, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('candidate');p.add_argument('opponents',nargs='+')
    p.add_argument('--maps',nargs='*');p.add_argument('--jobs',type=int,default=4)
    p.add_argument('--repeat',type=int,default=1);p.add_argument('--timeout',type=int,default=180)
    args=p.parse_args()
    cli=ROOT/'.venv/bin/cambc'
    if not cli.exists():cli=Path('cambc')
    for name in dict.fromkeys([args.candidate]+args.opponents):
        build=subprocess.run([str(cli),'build',name],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        if build.returncode:
            raise SystemExit(build.stdout)
    maps=[ROOT/'maps'/f'{m.removesuffix(".map26a")}.map26a' for m in args.maps] if args.maps else sorted((ROOT/'maps').glob('*.map26a'))
    for m in maps:
        if not m.exists():raise SystemExit(f'Missing map: {m}')
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    out=ROOT/'replays'/'benchmarks'/stamp;out.mkdir(parents=True)
    sources={}
    binaries={}
    for name in dict.fromkeys([args.candidate]+args.opponents):
        shutil.copytree(ROOT/'bots'/name/'src',out/'source_snapshot'/name/'src')
        files=sorted((ROOT/'bots'/name/'src').rglob('*'))
        digest=hashlib.sha256()
        for file in files:
            if file.is_file():
                digest.update(str(file.relative_to(ROOT/'bots'/name)).encode());digest.update(file.read_bytes())
        sources[name]=digest.hexdigest()
        build_dir=ROOT/'bots'/name/'.cambc'/'build'
        binaries[name]={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [build_dir/'bot.wasm',build_dir/'bot-injected.wasm'] if f.exists()}
    git_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    version=subprocess.check_output([str(cli),'--version'],text=True).strip()
    toolchain_sha256={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [ROOT/'sdk/cpp/cambc.h',ROOT/'sdk/cpp/imports.h',ROOT/'cmake/CMakeLists.txt'] if f.exists()}
    jobs=[(opp,m,side,n) for opp in args.opponents for m in maps for side in [0,1] for n in range(args.repeat)]
    def run(job):
        opp,m,side,n=job
        a,b=(args.candidate,opp) if side==0 else (opp,args.candidate)
        d=out/f'{opp}-{m.stem}-{side}-{n}';d.mkdir()
        cmd=[str(cli),'run',a,b,'--map',str(m),'--statistics',str(d/'stats.json'),'--out-dir',str(d)]
        started=time.monotonic()
        try:
            proc=subprocess.run(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=args.timeout)
            log=proc.stdout;code=proc.returncode
        except subprocess.TimeoutExpired as e:
            log=(e.stdout or b'').decode() if isinstance(e.stdout,bytes) else e.stdout or '';code=-1
        (d/'run.log').write_text(log)
        row={'opponent':opp,'map':m.stem,'side':'A' if side==0 else 'B','repeat':n,'map_sha256':hashlib.sha256(m.read_bytes()).hexdigest(),'status':'error','seconds':round(time.monotonic()-started,3),'artifacts':str(d.relative_to(ROOT))}
        if code==0 and (d/'stats.json').exists():
            s=json.loads((d/'stats.json').read_text());teams=s['teams'];champ=s['champions']
            row.update(status='complete',win=s['outcome']==('teamA' if side==0 else 'teamB'),rounds=s['round'],gems=teams[side]['submittedGems'],enemy_gems=teams[1-side]['submittedGems'],faults=s['botFaults'][side],enemy_faults=s['botFaults'][1-side],draft=teams[side]['draftPicks'],deaths=sum(c['deaths'] for c in champ if c['team']==side),gold=sum(c['earnedGold'] for c in champ if c['team']==side))
            errors=[];opponent_errors=[]
            for f in d.glob('*.repl26a'):
                if zipfile.is_zipfile(f):
                    with zipfile.ZipFile(f) as z:
                        for name in z.namelist():
                            if name == ('team-a.stdout' if side == 0 else 'team-b.stdout'):
                                raw=z.read(name);errors.extend(re.findall(rb'bot error:[^\r\n]{0,180}',raw))
                            elif name == ('team-b.stdout' if side == 0 else 'team-a.stdout'):
                                opponent_errors.extend(re.findall(rb'bot error:[^\r\n]{0,180}',z.read(name)))
            own=[c for c in champ if c['team']==side]
            collected=sum(c['collectedGems'] for c in own)
            row.update(collected_gems=collected,carried_gems=sum(c['gems'] for c in own),kills=sum(c['kills'] for c in own),monster_damage=round(sum(c['monsterDamageDone'] for c in own),2),monster_damage_taken=round(sum(c['monsterDamageTaken'] for c in own),2),gems_per_round=round(row['gems']/max(row['rounds'],1),3),conversion=round(row['gems']/max(collected,1),3),stalled=row['rounds']>=2000 and row['gems']==0 and row['enemy_gems']==0)
            row['reached_goal']=row['gems']>=1000
            row['logged_errors']=len(errors)
            row['enemy_logged_errors']=len(opponent_errors)
            if errors:(d/'errors.txt').write_text('\n'.join(x.decode(errors='replace') for x in errors))
        return row
    rows=[]
    def save_results(stable=False):
        (out/'results.json').write_text(json.dumps({'schema_version':2,'candidate':args.candidate,'cli':version,'git_head':git_head,'source_sha256':sources,'binary_sha256':binaries,'toolchain_sha256':toolchain_sha256,'expected_matches':len(jobs),'inputs_stable':stable,'results':rows},indent=2)+'\n')
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for f in concurrent.futures.as_completed([pool.submit(run,j) for j in jobs]):
            row=f.result();rows.append(row)
            print(f"{len(rows)}/{len(jobs)} {row['opponent']} {row['map']} {row['side']}: "+('WIN' if row.get('win') else 'LOSS')+f" {row.get('gems','?')}:{row.get('enemy_gems','?')} faults={row.get('faults','?')} logs={row.get('logged_errors','?')}",flush=True)
            save_results()
    # Other experiments may run concurrently, but each named bot must stay frozen.
    for name in sources:
        digest=hashlib.sha256()
        for file in sorted((ROOT/'bots'/name/'src').rglob('*')):
            if file.is_file():digest.update(str(file.relative_to(ROOT/'bots'/name)).encode());digest.update(file.read_bytes())
        if digest.hexdigest()!=sources[name]:raise SystemExit('Source changed during benchmark: '+name)
        build_dir=ROOT/'bots'/name/'.cambc'/'build'
        for filename,expected in binaries[name].items():
            if hashlib.sha256((build_dir/filename).read_bytes()).hexdigest()!=expected:raise SystemExit('Compiled module changed during benchmark: '+name+'/'+filename)
    save_results(stable=True)
    complete=[x for x in rows if x['status']=='complete']
    wins=sum(x['win'] for x in complete)
    print(f'RESULT {wins}/{len(complete)} wins, {len(rows)-len(complete)} errors. {out}',flush=True)
    lines=[f'# Benchmark {args.candidate}', '',f'CLI: {version}. Full games; {wins}/{len(complete)} wins, {len(rows)-len(complete)} execution errors. Repeated games are not assumed statistically independent.','', '| Opponent | Map | Side | Win | Gems | Enemy gems | Rounds | Faults | Logged errors |','| --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for r in sorted(rows,key=lambda x:(x['opponent'],x['map'],x['side'],x['repeat'])):
        lines.append('| '+' | '.join(str(r.get(k,'?')) for k in ['opponent','map','side','win','gems','enemy_gems','rounds','faults','logged_errors'])+' |')
    (out/'summary.md').write_text('\n'.join(lines)+'\n')

if __name__=='__main__':main()
