const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const html=fs.readFileSync(require('node:path').join(__dirname,'..','downloads','Upravljanje_diskovima_simulator.html'),'utf8');
const code=html.match(/<script id="disk-code">\n([\s\S]*?)<\/script>/)[1];
const els=new Map(), listeners={}, storage=new Map(), snapshots=[];
function el(id){if(!els.has(id))els.set(id,{id,value:'',innerHTML:'',textContent:'',classList:{toggle(){}},style:{},setAttribute(){},focus(){},setCustomValidity(){},reportValidity(){},remove(){},click(){}});return els.get(id)}
let exported;
const mockURL={createObjectURL(blob){exported=blob;return 'blob:test'},revokeObjectURL(){}};
const doc={getElementById:el,querySelectorAll(){return []},addEventListener(e,fn){listeners[e]=fn},createElement:()=>el('export-a'),body:{appendChild(){},getBoundingClientRect(){return {height:400}}},documentElement:{},};
const win={scrollTo(){},print(){},addEventListener(){}};win.parent=win;
let ctx=vm.createContext({document:doc,window:win,localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)},confirm:()=>true,Blob,URL:mockURL,setTimeout:()=>{},requestAnimationFrame:fn=>fn(),Date,console});
vm.runInContext(code,ctx);
const ev=s=>vm.runInContext(s,ctx);
let count=0;function test(x,msg=''){assert.ok(x,msg||'assert '+count);count++}
function action(a,data={}){listeners.click({target:{closest:()=>({dataset:{action:a,...data},disabled:false})}});snapshots.push(el('main').innerHTML)}
function nav(n){listeners.click({target:{closest:()=>({dataset:{nav:n},disabled:false})}});snapshots.push(el('main').innerHTML)}
function val(id,v){el(id).value=String(v)}
function answer(k,v){listeners.change({target:{dataset:{q:k},value:v}})}
const act=(a,data={})=>{test(el('main').innerHTML.includes('data-action="'+a+'"'),'No control '+a);action(a,data)};
const preset=v=>{val('preset',v);act('loadpreset')};
const picked=(disk,part,start=0)=>act("pick",{disk:String(disk),part:part?String(part):"",start:String(start)});
const has=v=>test(el('main').innerHTML.includes(v),v);
const yes=expression=>test(ev(expression),expression);
for(const [id,success] of [['sizeA',true],['sizeB',false]]){
  preset(id);yes('gaps(lab.disks[0]).reduce((a,g)=>a+g.len,0)===12288');
  val('amount','4096');act('extend');yes('lab.observed==='+success);
  has("Cilj ostvaren");yes('current(lab).p.len==='+ (success?16384:12288));
  yes('used(current(lab).p)===5n*1024n*MIB');
  if(success){act("undo");yes('current(lab).p.len===12288')}
}
val('amount','8192');act('shrink');yes('!lab.message.ok && current(lab).p.len===12288');
val('amount','7168');act('shrink');yes('lab.message.ok && current(lab).p.len===5120 && roomAfter(current(lab).d,current(lab).p)===7168');
act('extend');yes('lab.message.ok && current(lab).p.len===12288');
for(let invalid of ['0','-1','1.2','abc','123456789012345678901']){val('amount',invalid);act('shrink');yes('!lab.message.ok && current(lab).p.len===12288')}
preset('large');val('plen',2621440);act('create');yes('!lab.message.ok');
val('style','GPT');act('init');act('create');has('Cilj ostvaren');yes('current(lab).p.len===2621440');
val('amount',1024);act('shrink');yes('lab.message.ok');act('extend');yes('!lab.message.ok');
preset('video');val('dest','E');act('move',{index:'0'});has('Izvor je ostao netaknut');
yes('lab.disks[0].parts[0].files.length===1 && lab.disks[1].parts[0].files.length===0');
picked(2,1);act('shrink');yes('!lab.message.ok');val('label','Prijenos');val('fs','exFAT');act('format');
act('extend');yes('!lab.message.ok');
picked(1,1);act('copy',{index:'0'});has('Cilj ostvaren');
act('move',{index:'0'});yes('!lab.message.ok && current(lab).p.files.length===1');picked(2,1);val('label','Novo');act('rename');yes('current(lab).p.label==="Novo"&&current(lab).p.files.length===1');
act('deletefile',{index:'0'});picked(1,1);act('move',{index:'0'});yes('current(lab).p.files.length===0 && lab.disks[1].parts[0].files[0].bytes==="5368709120"');
picked(2,1);val('letter','');act('letter');yes('!current(lab).p.letter');test(!el('main').innerHTML.includes('data-action="deletefile"'));action('deletefile',{index:'0'});yes('current(lab).p.files.length===1');
val('letter','F');act('letter');val('fname','vjezba.txt');val('fsize','custom');val('fnum','3');val('funit','KiB');act('write');yes('current(lab).p.files[1].bytes==="3072"');
for(const n of ["CON","cOn.txt","AUX","p?x","..","fil/nam","a:b","rt.","a*","a|","NUL","ABC\\a"]) {val('fname',n);act("write");yes('!lab.message.ok')}
yes('current(lab).p.files.length===2');
nav("missions");val("name","Test-22");act("setname");act('mission',{id:'gpt'});val("support","hard");ev('setSupport("hard")');
test(!el("main").innerHTML.includes("Otvori trag"));answer("gpt:core",ev("MISSIONS[0].core.opts[1]"));act("check",{k:"core"});has("Otvori trag");
ev('setSupport("guided")');test((el('main').innerHTML.match(/type="radio"/g)||[]).length===2);
yes('MISSIONS.every(m=>allTasks(m).every(([k,q])=>displayOptions(q,recordKey(m,k),false).includes(q.c)))');
answer("gpt:core",ev("MISSIONS[0].core.c"));act("check",{k:"core"});act("stage",{stage:"1"});yes("seqChosen.length===1&&seqChosen[0]===0");act('missionlist');act('mission',{id:'gpt'});yes('stage===1');yes('xp()===10');
nav('recovery');
for(const a of ['copy1','edit','copy2','unplug','incident','connect','F2','verify','next','incident','open','replace','rebuild','verify']){
  if(a==="incident")val("recPredict","yes");
  act("rec-"+a);
}
has('Oba su pokusa dovršena');nav("report");act("export");
(async()=>{
  const report=JSON.parse(await exported.text());test(report.recovery.completed===2 && report.missionXP===10);
  ctx.file=new Blob([JSON.stringify(report)]);act("newstudent");yes("!state.name && xp()===0");
  await ev("importDiskFile(file)");yes('recoveryReport().completed===2&&xp()===10&&state.name==="Test-22"');
  has("2 / 2");
  el('transferText').select=()=>{};
  act('viewjson');const manual=JSON.parse(el("transferText").value);
  test(manual.missionXP===10 && manual.recovery.completed===2 && manual.student==="Test-22");
  let saved;win.frameElement={id:"diskFrame"};win.parent={saveLabJSON:(data,name)=>{saved={data,name}},postMessage(){}};
  act("export");test(saved.name.endsWith(".json") && JSON.parse(saved.data).recovery.completed===2);
  win.parent=win;win.frameElement=null;
  act('newstudent');el('transferText').value=JSON.stringify(manual);act('pastejson');
  await new Promise(resolve=>setImmediate(resolve));yes("state.name==='Test-22' && recoveryReport().completed===2");
  report.recovery.events.pop();ctx.file=new Blob([JSON.stringify(report)]);await ev("importDiskFile(file)");yes('recoveryReport().completed===2&&xp()===10');test(el("reportstatus").textContent.includes("Uvoz nije uspio"));
  console.log(count+" workspace, support, file transfer and combined recovery assertions passed.");
})().catch(err=>{console.error(err);process.exitCode=1});
