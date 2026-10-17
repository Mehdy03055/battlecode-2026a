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
const decodedOpt=option('--decoded',null);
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
   const names=fs.readdirSync(d);if(names.some(n=>/^index-.*\.js$/.test(n))&&names.some(n=>/^v\d+_\d+_\d+-.*\.wasm$/.test(n)))candidates.push(d);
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
 // The engine wrapper runs from the first WASM URL declaration to the end of the class
 // that defines Game_FromReplayFileBytes. Minified names change between CLI revisions,
 // so the wrapper class and the helpers it needs are located by their code, not their names.
 const start=source.search(/var [\w$]+=``\+new URL\(`v\d+_\d+_\d+-[^`]+\.wasm`/);
 const replayAt=start<0?-1:source.indexOf('Game_FromReplayFileBytes(e){',start),end=replayAt<0?-1:source.indexOf('}}',replayAt)+2;
 const wrapper=end>start&&start>=0?source.slice(start,end):'';
 const classes=[...source.slice(start,replayAt).matchAll(/([\w$]+)=class\b/g)],engineName=classes.at(-1)?.[1];
 const helper=re=>wrapper.match(re)?.[1];
 const helpers={assert:helper(/readCString\(t\)\{if\(([\w$]+)\(this\.memory,`NO_MEMORY_EXPORT`/),
  codes:helper(/if\(([\w$]+)\[t\]===`e_ErrorCode_api_notFound`/),
  error:helper(/throw new ([\w$]+)\(`INVALID_ENUM_VALUE`/),
  symmetryIn:helper(/MapBuilder_Create\(e,t,([\w$]+)\(n\)/),
  symmetryOut:helper(/Game_GetSymmetry\(this\.state\.handle,this\.engine\.outBuf\)\),([\w$]+)\(/),
  camp:helper(/\{camp:([\w$]+)\(/)};
 if(!imports||!wrapper||!engineName||Object.values(helpers).some(v=>!v))throw Error('Unsupported official engine wrapper layout. Update the adapter for this CLI asset revision.');
 const wasmFiles=new Map(names.map(n=>[n.match(/^(v\d+_\d+_\d+)-.*\.wasm$/)?.[1],n]).filter(([v])=>v));
 const defaultVersion=wrapper.match(/,[\w$]+=`(v\d+_\d+_\d+)`,[\w$]+=class/)?.[1]??[...wasmFiles.keys()].sort().at(-1);
 temp=fs.mkdtempSync(path.join(os.tmpdir(),'cambc-inspect-'));
 fs.writeFileSync(path.join(temp,'package.json'),' {"type":"module"}\n');
 fs.copyFileSync(panel,path.join(temp,panelName));
 for(const m of panelText.matchAll(/from"\.\/([^"/]+\.js)"/g))fs.copyFileSync(path.join(assets,m[1]),path.join(temp,m[1]));
 const h=helpers;
 const prelude=`${imports}\nconst ${h.assert}=(ok,code,msg)=>{if(!ok)throw Error(code+": "+msg)};const ${h.codes}={};class ${h.error} extends Error{constructor(code,msg){super(code+": "+msg);this.code=code}};const ${h.symmetryIn}=s=>["HORIZONTAL","VERTICAL","ROTATIONAL180"].indexOf(s);const ${h.symmetryOut}=i=>["HORIZONTAL","VERTICAL","ROTATIONAL180"][i];const ${h.camp}=i=>["NONE","WOLF","ELK","GEM_CLUSTER","GOLD_CLUSTER","MONOLITH"][i+1];\n`;
 fs.writeFileSync(path.join(temp,'engine.mjs'),prelude+wrapper+`;export {${engineName} as Engine};\n`);
 const {Engine}=await import(pathToFileURL(path.join(temp,'engine.mjs')));
 const exported=await import(pathToFileURL(path.join(temp,panelName)));
 // Snapshot decoder, host perspective and timeline enums are identified by content as well.
 const pick=test=>Object.values(exported).filter(v=>{try{return test(v)}catch{return false}});
 const [decodeSnapshot]=pick(v=>typeof v==='function'&&/^function [\w$]+\(e,t,n\)\{let r=n=>e\.getUint32\(t\+n,!0\),i=n=>e\.getInt32\(t\+n,!0\),a=n=>e\.getFloat32\(/.test(String(v)));
 const [host]=pick(v=>v&&typeof v==='object'&&Object.keys(v).join()==='team,champion');
 const [endTurnReason]=pick(v=>v&&typeof v==='object'&&'Yielded' in v&&'FuelExhausted' in v);
 const [stepLabels]=pick(v=>Array.isArray(v)&&v[8]==='End turn');
 if(!decodeSnapshot||!host)throw Error('Unsupported official snapshot decoder layout. Update the adapter for this CLI asset revision.');
 // These values come from this exact installed official decoder, not inferred flags.
 // Fail closed if a future asset revision changes its public timeline layout.
 if(endTurnReason?.Yielded!==0||endTurnReason?.FuelExhausted!==1||
    endTurnReason?.[0]!=='Yielded'||endTurnReason?.[1]!=='FuelExhausted'||
    stepLabels?.[8]!=='End turn'||stepLabels?.[26]!=='Turn rollover')
  throw Error('Unsupported official end-turn/timeline enum layout. Update the adapter before interpreting fuel events.');
 for(const [v,n] of wasmFiles)Engine.modules.set(v,WebAssembly.compile(fs.readFileSync(path.join(assets,n))));
 const cliExists=fs.existsSync(cliPath),version=cliExists?spawnSync(cliPath,['--version'],{encoding:'utf8'}).stdout?.trim():null;
 const provenance={method:'Installed official Cambridge Battlecode visualiser WASM and JS snapshot decoders, invoked offline; binary replay format not reimplemented.',engine_versions:Object.fromEntries([...wasmFiles].map(([v,n])=>[v,shaFile(path.join(assets,n))])),cli_version:version,cli_sha256:cliExists?shaFile(cliPath):null,wrapper_source_sha256:shaFile(index),snapshot_decoder_sha256:shaFile(panel),adapter_sha256:shaFile(ownFile),asset_directory:assets,end_turn_decoding:{official_reason_enum:{Yielded:endTurnReason.Yielded,FuelExhausted:endTurnReason.FuelExhausted},official_step_kinds:{end_turn:8,turn_rollover:26},guard:'Named and reverse enum mappings and step labels checked against installed official decoder; unknown/missing end-turn reasons rejected.'},licence_notice:'No general engine/visualiser licence was found in this installed CLI asset bundle. This helper does not redistribute those assets. The bundled SDK LICENSE-LLVM.txt concerns LLVM material; it is not treated as a licence for the game engine.',round_sampling:'Last sampled phase boundary in each game round. Death/deposit/capture/end-turn events observed at every official replayNext microstep. Deaths count bodies, including linked Cassi/Issac.'};
 fs.mkdirSync(outDir,{recursive:true});
 // One engine per release: a replay names its engine release in its header (bytes 8-10).
 const engines=new Map;
 const engineFor=async v=>{if(!engines.has(v)){if(!wasmFiles.has(v))throw Error('replay requires engine '+v+', not in the installed assets');const e=new Engine();await e.init(v);engines.set(v,e);}return engines.get(v);};
 const replayVersion=b=>b.length>=11&&b.readBigUInt64LE(0)===125779999602273n?`v${b[8]}_${b[9]}_${b[10]}`:defaultVersion;
 const engine=await engineFor(defaultVersion);const maps=new Map;
 if(fs.existsSync(mapDir))for(const file of fs.readdirSync(mapDir).filter(f=>f.endsWith('.map26a'))){try{const g=engine.Game_FromMapFileBytes(fs.readFileSync(path.join(mapDir,file))),digest=shaBytes(JSON.stringify(geometry(g)));maps.set(digest,file.replace('.map26a',''));g.destroy();}catch{}}
 const decodedDir=path.resolve(decodedOpt??path.join(repo,'work','topdb','decoded'));
 fs.mkdirSync(decodedDir,{recursive:true});
 const files=walk(input).filter(p=>/\.zip$/.test(p)).filter(p=>!fs.existsSync(path.join(decodedDir,path.basename(p).replace('.zip','.json'))));
 let done=0;
 for(const file of files){
  const match=path.basename(file).replace('.zip','');
  let game;
  let engine;
  try{const bytes=unpack(file);engine=await engineFor(replayVersion(bytes));game=engine.Game_FromReplayFileBytes(bytes);}catch(e){console.error('bad replay',match,e.message);continue;}
  let prev=game.timelineState();
  const champs=[];const order=new Map();
  const register=list=>{for(const c of list){if(!order.has(c.entity.index)){order.set(c.entity.index,champs.length);champs.push({id:c.entity.index,team:c.team,type:c.type});}}};
  const camps=prev.camps.map(c=>[c.entity.index,c.type,c.position.x,c.position.y,c.health]);
  const frames=[],items=[],acts=[],caps=[],deps=[],deaths=[],gains=[];
  let lastRound=prev.round,steps=0;
  const full=()=>{game.read(host);return decodeSnapshot(engine.memory,game.snapshotPtr);};
  const snap=s0=>{const s=full();register(s.champions);const f=new Array(champs.length);for(const c of s.champions){const i=order.get(c.entity.index);if(i===undefined)continue;f[i]=[c.position?c.position.x:-1,c.position?c.position.y:-1,Math.round(num(c.health)),Math.round(num(c.maxHealth)),c.alive?1:0,num(c.gems),num(c.gold),Math.round(num(c.strength?.effective)),Math.round(num(c.focus?.effective)),num(c.channelType),num(c.channelTimer)];}return f;};
  const itemsPrev=new Map(prev.champions.map(c=>[c.entity.index,[...c.items]]));
  while(!prev.outcome){
   if(++steps>3000000)break;
   game.replayNext();const now=game.timelineState();const st=now.step;
   if(st.actor.kind===1&&[4,5,6,11,12,13,14,15,16,20,21,23,25].includes(st.kind)){
    let tk=0,tid=-1;
    if(st.kind===5||st.kind===6){
     const tx=st.to.x,ty=st.to.y;
     const ch=prev.champions.find(c=>c.alive&&c.position&&c.position.x===tx&&c.position.y===ty);
     if(ch){tk=1;tid=ch.entity.index;}else{const cp=prev.camps.find(c=>c.health>0&&c.position&&c.position.x===tx&&c.position.y===ty);if(cp){tk=2;tid=cp.entity.index;}}
    }
    acts.push([now.round,st.actor.index,st.kind,st.from.x,st.from.y,st.to.x,st.to.y,st.abilitySlot??-1,tk,tid]);
   }
   if(st.kind===13||st.kind===25){for(const c of now.champions){const before=itemsPrev.get(c.entity.index)||[];for(let i=0;i<c.items.length;i++){const dlt=c.items[i]-(before[i]||0);if(dlt)items.push([now.round,c.entity.index,i,dlt]);}itemsPrev.set(c.entity.index,[...c.items]);}}
   const oldById=new Map(prev.champions.map(c=>[c.entity.index,c]));
   for(const c of now.champions){const old=oldById.get(c.entity.index);if(!old)continue;
    const inc=num(c.gems)-num(old.gems);if(inc>0)gains.push([now.round,c.entity.index,inc,num(c.gold)-num(old.gold),st.kind]);
    if(old.alive&&!c.alive)deaths.push([now.round,c.entity.index,num(old.gems),st.actor.kind===1?st.actor.index:-1,st.kind]);}
   for(const team of[0,1]){const amount=num(now.submittedGems[team])-num(prev.submittedGems[team]);if(amount>0)deps.push([now.round,team,st.actor.kind===1?st.actor.index:-1,amount]);}
   for(let i=0;i<now.groups.length;i++){const b=prev.groups[i],a=now.groups[i];if(b?.rewardAvailable&&!a.rewardAvailable&&b.captureTeam<2&&now.phase===7)caps.push([now.round,b.captureTeam,i]);}
   if(now.round!==lastRound&&now.phase===10){const f=snap(now);if(f.some(x=>x)){frames.push([now.round,f]);lastRound=now.round;}}
   prev=now;
  }
  frames.push([prev.round,snap(prev)]);
  const out={match,final_round:prev.round,outcome:prev.outcome,drafts:prev.drafts,submitted:prev.submittedGems.map(num),champs,camps,frames,items,acts,caps,deps,deaths,gains};
  fs.writeFileSync(path.join(decodedDir,match+'.json'),JSON.stringify(out));
  game.destroy();done++;
  if(done%25===0)console.log('decoded',done,'/',files.length);
 }
 for(const e of engines.values())e.destroy();console.log('decoded total',done);
}catch(error){console.error('decode failed:',error.message);process.exitCode=1;}
finally{if(temp)fs.rmSync(temp,{recursive:true,force:true});}
