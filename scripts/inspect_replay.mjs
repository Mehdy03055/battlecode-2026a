#!/usr/bin/env node
/**
 * Offline analysis using the official visualiser shipped with an installed cambc CLI.
 * No engine/visualiser code is distributed here and no binary replay format is reimplemented.
 * The adapter copies the user's installed JavaScript assets into a temporary ES module
 * directory and extracts the matching engine wrapper at runtime. Node.js and Python 3
 * (standard-library ZIP reader only) are required. No network requests are made.
 */
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {pathToFileURL,fileURLToPath} from 'node:url';

const ownFile=fileURLToPath(import.meta.url);
const repo=path.resolve(path.dirname(ownFile),'..');
const args=process.argv.slice(2);
const budgetOnly=args.includes('--budget-only');
if(budgetOnly)args.splice(args.indexOf('--budget-only'),1);
function option(name,fallback){const i=args.indexOf(name);if(i<0)return fallback;if(i+1>=args.length)throw Error('Missing value for '+name);return args.splice(i,2)[1];}
const outDir=path.resolve(option('--out-dir',path.join(repo,'replays','inspected')));
const manifestPath=option('--manifest',null);
const requestedAssets=option('--asset-dir',process.env.CAMBC_ASSETS??null);
const mapDir=path.resolve(option('--map-dir',path.join(repo,'maps')));
const cliPath=option('--cli-bin',path.join(repo,'.venv','bin','cambc'));
const damageUntil=Number(option('--damage-rounds','200'));
if(args.includes('--help')||args.length!==1){
 console.log('Usage: node scripts/inspect_replay.mjs REPLAY_OR_DIRECTORY [--out-dir DIR] [--manifest SERVER_MANIFEST.json] [--asset-dir CLI_ASSET_DIRECTORY] [--map-dir DIR] [--cli-bin CAMBC] [--damage-rounds 200] [--budget-only]');
 console.log('--budget-only retains official turn accounting when gem accounting fails; records the discrepancy explicitly. Gem-derived metrics in such a replay are not validated.');
 console.log('Reads local ZIP/.repl26a files only. A server manifest validates map, score and final round against the independently recorded results.');
 process.exit(args.includes('--help')?0:2);
}
const input=path.resolve(args[0]);
const shaBytes=b=>crypto.createHash('sha256').update(b).digest('hex');
const shaFile=p=>shaBytes(fs.readFileSync(p));
const stringify=x=>JSON.stringify(x,(k,v)=>typeof v==='bigint'?v.toString():v,2)+'\n';
const num=x=>Number(x??0);
const dist=(a,b)=>Math.max(Math.abs(a.x-b.x),Math.abs(a.y-b.y));
function walk(p){if(!fs.statSync(p).isDirectory())return[p];return fs.readdirSync(p,{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(path.join(p,e.name)):[path.join(p,e.name)]);}
function assetDirectory(){
 const roots=requestedAssets?[path.resolve(requestedAssets)]:[
  process.env.CAMBC_CACHE,
  process.platform==='darwin'?path.join(os.homedir(),'Library','Caches','cambc'):null,
  path.join(process.env.XDG_CACHE_HOME??path.join(os.homedir(),'.cache'),'cambc'),
  process.env.LOCALAPPDATA?path.join(process.env.LOCALAPPDATA,'cambc'):null
 ].filter(Boolean);
 const candidates=[];
 for(const root of roots){
  if(!fs.existsSync(root))continue;
  const direct=[root,path.join(root,'visualiser','assets')];
  const pools=[path.join(root,'assets'),root];
  for(const pool of pools)if(fs.existsSync(pool))for(const e of fs.readdirSync(pool,{withFileTypes:true}))if(e.isDirectory())direct.push(path.join(pool,e.name,'visualiser','assets'));
  for(const d of direct)if(fs.existsSync(d)&&fs.statSync(d).isDirectory()){
   const names=fs.readdirSync(d);if(names.some(n=>/^index-.*\.js$/.test(n))&&names.some(n=>/^v0_0_1-.*\.wasm$/.test(n)))candidates.push(d);
  }
 }
 if(!candidates.length)throw Error('No installed official visualiser assets found. Run cambc locally once, or pass --asset-dir /path/to/visualiser/assets.');
 return candidates.sort((a,b)=>fs.statSync(b).mtimeMs-fs.statSync(a).mtimeMs)[0];
}
function unpack(file){
 const code='import sys,zipfile\np=sys.argv[1]\nif zipfile.is_zipfile(p):\n with zipfile.ZipFile(p) as z:\n  info=z.getinfo("replay.repl26a")\n  if info.file_size>134217728: raise ValueError("Replay too large")\n  sys.stdout.buffer.write(z.read(info))\nelse:\n sys.stdout.buffer.write(open(p,"rb").read())\n';
 const r=spawnSync(process.env.PYTHON??'python3',['-c',code,file],{maxBuffer:134217728});
 if(r.status!==0)throw Error('Cannot read local replay '+file+': '+r.stderr?.toString().trim());return r.stdout;
}
const summarizeChamp=c=>({id:c.entity.index,team:c.team,type:c.type,alive:c.alive,health:c.health,max_health:c.maxHealth,position:c.position,gold:num(c.gold),earned_gold:num(c.earnedGold),gems:num(c.gems),kills:c.kda?.[0]??c.kills,deaths:c.kda?.[1],items:c.items,channel_type:c.channelType,channel_timer:c.channelTimer,respawn_timer:c.respawnTimer,strength:c.strength?.effective,focus:c.focus?.effective});
function geometry(g){
 const terrain=[];for(let y=0;y<g.height;y++)for(let x=0;x<g.width;x++){
  const b=g.isBush(x,y),w=g.isWall(x,y),h=g.isHole(x,y),a=g.isAltar(x,y);
  if(b||w||h||a)terrain.push([x,y,+b,+w,+h,+a]);
 }
 return {width:g.width,height:g.height,symmetry:g.symmetry,champs_per_team:g.champsPerTeam,terrain,
  camps:Array.from({length:g.numCamps},(_,i)=>g.getCamp(g.getCampHandle(i))),
  groups:Array.from({length:g.numCampGroups},(_,i)=>g.getCampGroup(g.getCampGroupHandle(i)))};
}
let temp;
try{
 const assets=assetDirectory(),names=fs.readdirSync(assets);
 const index=path.join(assets,names.find(n=>/^index-.*\.js$/.test(n))),source=fs.readFileSync(index,'utf8');
 const panelName=source.match(/from"\.\/(PanelChrome-[^"]+\.js)"/)?.[1];
 if(!panelName)throw Error('Unsupported official visualiser import layout.');
 const panel=path.join(assets,panelName),panelText=fs.readFileSync(panel,'utf8');
 const imports=source.match(/import\{[^;]+\}from"\.\/PanelChrome-[^"]+\.js";/)?.[0];
 const start=source.indexOf('var Es='),end=source.indexOf('},Hs=[',start)+1;
 if(!imports||start<0||end<=start||!source.slice(start,end).includes('Game_FromReplayFileBytes'))throw Error('Unsupported official engine wrapper layout. Update the adapter for this CLI asset revision.');
 const wasm=path.join(assets,names.find(n=>/^v0_0_1-.*\.wasm$/.test(n)));
 temp=fs.mkdtempSync(path.join(os.tmpdir(),'cambc-inspect-'));
 fs.writeFileSync(path.join(temp,'package.json'),' {"type":"module"}\n');
 fs.copyFileSync(panel,path.join(temp,panelName));
 for(const m of panelText.matchAll(/from"\.\/([^"/]+\.js)"/g))fs.copyFileSync(path.join(assets,m[1]),path.join(temp,m[1]));
 const prelude=`${imports}\nconst xr=(ok,code,msg)=>{if(!ok)throw Error(code+": "+msg)};const yr={};class br extends Error{constructor(code,msg){super(code+": "+msg)}};const Sr=s=>["HORIZONTAL","VERTICAL","ROTATIONAL180"].indexOf(s);const Cr=i=>["HORIZONTAL","VERTICAL","ROTATIONAL180"][i];const Dr=i=>["NONE","WOLF","ELK","GEM_CLUSTER","GOLD_CLUSTER","MONOLITH"][i+1];\n`;
 fs.writeFileSync(path.join(temp,'engine.mjs'),prelude+source.slice(start,end)+';export {Vs as Engine};\n');
 const {Engine}=await import(pathToFileURL(path.join(temp,'engine.mjs')));
 const {P:decodeSnapshot,w:host,S:endTurnReason,I:stepLabels}=await import(pathToFileURL(path.join(temp,panelName)));
 // These values come from this exact installed official decoder, not inferred flags.
 // Fail closed if a future asset revision changes its public timeline layout.
 if(endTurnReason?.Yielded!==0||endTurnReason?.FuelExhausted!==1||
    endTurnReason?.[0]!=='Yielded'||endTurnReason?.[1]!=='FuelExhausted'||
    stepLabels?.[8]!=='End turn'||stepLabels?.[26]!=='Turn rollover')
  throw Error('Unsupported official end-turn/timeline enum layout. Update the adapter before interpreting fuel events.');
 Engine.modules.set('v0_0_1',WebAssembly.compile(fs.readFileSync(wasm)));
 const cliExists=fs.existsSync(cliPath),version=cliExists?spawnSync(cliPath,['--version'],{encoding:'utf8'}).stdout?.trim():null;
 const provenance={method:'Installed official Cambridge Battlecode visualiser WASM and JS snapshot decoders, invoked offline; binary replay format not reimplemented.',engine_version:'v0_0_1',cli_version:version,cli_sha256:cliExists?shaFile(cliPath):null,engine_sha256:shaFile(wasm),wrapper_source_sha256:shaFile(index),snapshot_decoder_sha256:shaFile(panel),adapter_sha256:shaFile(ownFile),asset_directory:assets,end_turn_decoding:{official_reason_enum:{Yielded:endTurnReason.Yielded,FuelExhausted:endTurnReason.FuelExhausted},official_step_kinds:{end_turn:8,turn_rollover:26},guard:'Named and reverse enum mappings and step labels checked against installed official decoder; unknown/missing end-turn reasons rejected.'},licence_notice:'No general engine/visualiser licence was found in this installed CLI asset bundle. This helper does not redistribute those assets. The bundled SDK LICENSE-LLVM.txt concerns LLVM material; it is not treated as a licence for the game engine.',round_sampling:'Last sampled phase boundary in each game round. Death/deposit/capture/end-turn events observed at every official replayNext microstep. Deaths count bodies, including linked Cassi/Issac.'};
 fs.mkdirSync(outDir,{recursive:true});
 const engine=new Engine();await engine.init('v0_0_1');const maps=new Map;
 if(fs.existsSync(mapDir))for(const file of fs.readdirSync(mapDir).filter(f=>f.endsWith('.map26a'))){const g=engine.Game_FromMapFileBytes(fs.readFileSync(path.join(mapDir,file))),digest=shaBytes(JSON.stringify(geometry(g)));maps.set(digest,file.replace('.map26a',''));g.destroy();}
 const files=walk(input).filter(p=>/\.(zip|repl26a)$/.test(p));
 const manifest=manifestPath?JSON.parse(fs.readFileSync(manifestPath,'utf8')):null;
 const expected=new Map((manifest?.matches??[]).map(m=>[m.match_id,m]));
 const chosen=manifest?files.filter(p=>expected.has(path.basename(p).replace(/\.(zip|repl26a)$/,''))):files;
 if(manifest&&chosen.length!==expected.size)throw Error(`Manifest has ${expected.size} unique matches, but ${chosen.length} local archives found.`);
 const all=[];
 for(const file of chosen){
  const match=path.basename(file).replace(/\.(zip|repl26a)$/,''),record=expected.get(match)??{};
  const game=engine.Game_FromReplayFileBytes(unpack(file));
  const mapHash=shaBytes(JSON.stringify(geometry(game))),map=maps.get(mapHash)??null;
  if(record.map&&map!==record.map)throw Error('Replay geometry does not match manifest map: '+match);
  const entry={opponent:record.opponent??path.basename(path.dirname(file)),map,batch:record.batch??null,match,archive_path:file,archive_sha256:shaFile(file),map_geometry_sha256:mapHash,map_geometry_matches_official_pool:!!map,source_commit:manifest?.source_commit??null};
  const size=game.timelineInfo().size,rounds=[],deaths=[],deposits=[],gains=[],captures=[],campDamage=[];
  const turnChampions=new Map,turnEvents=[],unattributedRollovers=[],nonChampionEndTurns=[];
  let prev=game.timelineState(),lastRound=prev.round,steps=0;const champDamage=[];
  const acquired=[0,0],bagLost=[0,0],captureCount=[0,0],deathCount=[0,0],firstDeposit=[null,null],firstCapture=[null,null];
  function fullSummary(){game.read(host);const s=decodeSnapshot(engine.memory,game.snapshotPtr);return {round:s.round,input_position:s.inputPosition,submitted_gems:s.submittedGems.map(num),champions:s.champions.map(summarizeChamp),observed_gems_acquired:[...acquired],observed_gems_lost_on_death:[...bagLost],capture_count:[...captureCount],deaths:[...deathCount]};}
  let lastSummary=fullSummary();const initialCamps=prev.camps.map(c=>({id:c.entity.index,type:c.type,position:c.position,health:c.health}));
  while(!prev.outcome){
   if(++steps>2000000)throw Error('Microstep limit exceeded: '+match);
   game.replayNext();const now=game.timelineState(),oldById=new Map(prev.champions.map(c=>[c.entity.index,c]));
   for(const c of now.champions)if(!turnChampions.has(c.entity.index))turnChampions.set(c.entity.index,{id:c.entity.index,team:c.team,type:c.type,end_turn_reasons:{Yielded:0,FuelExhausted:0},turn_rollovers:0});
   if(now.step.kind===8||now.step.kind===26){
    const actor=now.step.actor,account=actor.kind===1?turnChampions.get(actor.index):null;
    const event={round:now.round,input_position:now.inputPosition,substep:now.step.substep,kind:stepLabels[now.step.kind],actor,team:account?.team};
    if(now.step.kind===8){
     const code=now.step.endTurnReason,reason=endTurnReason[code];
     if(actor.kind!==1){nonChampionEndTurns.push(event);}
     else{
      if(!Number.isInteger(code)||!['Yielded','FuelExhausted'].includes(reason)||!account)throw Error('Unsupported/missing official champion end-turn reason or actor in '+match+': '+JSON.stringify(now.step));
      event.reason_code=code;event.reason=reason;account.end_turn_reasons[reason]++;
     }
    }else if(account)account.turn_rollovers++;else unattributedRollovers.push(event);
    turnEvents.push(event);
   }
   if(now.step.actor.kind===1){const actor=oldById.get(now.step.actor.index);if(actor){const oldCh=new Map(prev.champions.map(c=>[c.entity.index,c]));for(const c of now.champions){const old=oldCh.get(c.entity.index);if(old&&c.team!==actor.team&&old.alive&&num(c.health)<num(old.health))champDamage.push({round:now.round,actor:actor.entity.index,actor_team:actor.team,actor_type:actor.type,actor_pos:actor.position,target:c.entity.index,target_type:c.type,target_pos:old.position,damage:num(old.health)-num(c.health),before:num(old.health),died:!c.alive,kind:now.step.kind,slot:now.step.abilitySlot??null,ability:now.step.abilityType??null});}}}
   if(now.step.actor.kind===1&&now.round<=damageUntil){const actor=oldById.get(now.step.actor.index);if(actor){const oldCamps=new Map(prev.camps.map(c=>[c.entity.index,c]));for(const c of now.camps){const old=oldCamps.get(c.entity.index);if(old&&c.health<old.health)campDamage.push({round:now.round,input_position:now.inputPosition,champion:actor.entity.index,team:actor.team,type:actor.type,champion_position:actor.position,camp:c.entity.index,camp_type:c.type,camp_position:old.position,damage:old.health-c.health,before_health:old.health,after_health:c.health,step:now.step});}}}
   for(const c of now.champions){
    const old=oldById.get(c.entity.index);if(!old)continue;const increase=num(c.gems)-num(old.gems);
    if(increase>0){acquired[c.team]+=increase;gains.push({round:now.round,step:now.step,champion:c.entity.index,team:c.team,amount:increase,gold_increase:num(c.gold)-num(old.gold)});}
    if(old.alive&&!c.alive){const lost=num(old.gems);bagLost[c.team]+=lost;deathCount[c.team]++;deaths.push({round:now.round,input_position:now.inputPosition,step:now.step,champion:c.entity.index,team:c.team,type:c.type,carried_before:lost,position:old.position,health_before:old.health,nearby_enemies:prev.champions.filter(e=>e.team!==c.team&&e.alive&&old.position&&e.position&&dist(old.position,e.position)<=5).map(summarizeChamp),nearby_camps:prev.camps.filter(e=>e.health>0&&old.position&&e.position&&dist(old.position,e.position)<=4)});}
   }
   for(const team of[0,1]){const amount=num(now.submittedGems[team])-num(prev.submittedGems[team]);if(amount>0){if(firstDeposit[team]===null)firstDeposit[team]=now.round;deposits.push({round:now.round,team,amount,total:num(now.submittedGems[team]),step:now.step});}}
   for(let i=0;i<now.groups.length;i++){const before=prev.groups[i],after=now.groups[i];if(before?.rewardAvailable&&!after.rewardAvailable&&before.captureTeam<2&&now.phase===7){const team=before.captureTeam;captureCount[team]++;if(firstCapture[team]===null)firstCapture[team]=now.round;captures.push({round:now.round,team,group:i,step:now.step});}}
   if(now.round!==lastRound){rounds.push(lastSummary);lastRound=now.round;}
   if(now.round!==prev.round||now.phase!==prev.phase||now.outcome)lastSummary=fullSummary();prev=now;
  }
  lastSummary=fullSummary();rounds.push(lastSummary);const final=lastSummary;
  const teams=[0,1].map(team=>{const cs=final.champions.filter(c=>c.team===team),turns=[...turnChampions.values()].filter(c=>c.team===team);return {team,submitted_gems:final.submitted_gems[team],earned_gold:cs.reduce((s,c)=>s+c.earned_gold,0),gold_left:cs.reduce((s,c)=>s+c.gold,0),carried_gems:cs.reduce((s,c)=>s+c.gems,0),kills:cs.reduce((s,c)=>s+c.kills,0),deaths:cs.reduce((s,c)=>s+c.deaths,0),observed_deaths:deathCount[team],observed_gems_acquired:acquired[team],observed_gems_lost_on_death:bagLost[team],capture_count:captureCount[team],first_capture_round:firstCapture[team],first_deposit_round:firstDeposit[team],end_turn_reasons:{Yielded:turns.reduce((s,c)=>s+c.end_turn_reasons.Yielded,0),FuelExhausted:turns.reduce((s,c)=>s+c.end_turn_reasons.FuelExhausted,0)},turn_rollovers:turns.reduce((s,c)=>s+c.turn_rollovers,0)};});
  const accountingChecks=teams.map(t=>({team:t.team,deaths_verified:t.deaths===t.observed_deaths,gem_difference:t.observed_gems_acquired-t.submitted_gems-t.carried_gems-t.observed_gems_lost_on_death}));
  for(const check of accountingChecks){if(!check.deaths_verified)throw Error('Death conservation check failed: '+match);if(check.gem_difference!==0&&!budgetOnly)throw Error('Gem conservation check failed: '+match);}
  if(record.rounds!==undefined&&(prev.round!==record.rounds||final.submitted_gems[0]!==record.gems||final.submitted_gems[1]!==record.enemy_gems))throw Error('Decoded final result differs from independent server manifest: '+match);
  const turnAccounting={champions:[...turnChampions.values()],unattributed_rollovers:unattributedRollovers,non_champion_end_turns:nonChampionEndTurns,events:turnEvents};
  const data={...entry,provenance,analysis_scope:budgetOnly?'turn_budget_only':'full_accounting',accounting_checks:accountingChecks,timeline_inputs:size,microsteps:steps,outcome:prev.outcome,final_round:prev.round,drafts:prev.drafts,teams,initial_camps:initialCamps,rounds,deaths,deposits,captures,gains,turn_accounting:turnAccounting,camp_damage_first_rounds_limit:damageUntil,camp_damage_first_rounds:campDamage,champion_damage:champDamage};
  const filename=[entry.opponent,map??'unknown','b'+(entry.batch??'unknown'),match].join('-').replace(/[^a-zA-Z0-9_.-]/g,'_')+'.json',destination=path.join(outDir,filename);
  fs.writeFileSync(destination,stringify(data));all.push({...entry,timeline_path:destination,final_round:prev.round,outcome:prev.outcome,drafts:prev.drafts,teams});
  console.log(entry.opponent,map,'batch',entry.batch,'round',prev.round,'score',final.submitted_gems.join(':'),'deaths',teams.map(t=>t.deaths).join(':'));game.destroy();
 }
 engine.destroy();fs.writeFileSync(path.join(outDir,'summary.json'),stringify({provenance,source_commit:manifest?.source_commit??null,matches:all}));
}catch(error){console.error('Replay inspection failed:',error.message);process.exitCode=1;}
finally{if(temp)fs.rmSync(temp,{recursive:true,force:true});}
