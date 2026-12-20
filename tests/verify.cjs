const vm=require('node:vm'); const fs=require('node:fs');const assert=require('node:assert/strict');
const html=fs.readFileSync(require('node:path').join(__dirname,'..','index.html'),'utf8');const js=html.match(/<script\b[^>]*>([\s\S]+?)<\/script>/)[1];
let events={},memory={},nodes={main:{innerHTML:''},headerProgress:{innerHTML:''}};
const node=(id)=>nodes[id]??(nodes[id]={value:'',textContent:'',style:{},classList:{toggle(){}},addEventListener(){},setAttribute(){},reportValidity(){return false;}});
nodes.headerProgress.classList={toggle(){}};
const document={body:{dataset:{}},getElementById:node,querySelectorAll:()=>[],addEventListener:(k,fn)=>events[k]=fn,createElement:()=>({click(){this.clicked=true}})};
const context=vm.createContext({document,window:{location:{hash:''},addEventListener(){},scrollTo(){},print(){}},requestAnimationFrame:fn=>fn(),localStorage:{getItem:k=>memory[k]||null,setItem:(k,v)=>memory[k]=v},console,confirm:()=>true,Blob,URL,setTimeout,clearTimeout});
const run=code=>vm.runInContext(code,context);
run(js);
console.log('selfTest',JSON.stringify(run('testResult')));assert.equal(run('testResult.failures.length'),0);
let model=run(`(()=>{let checks=0,errors=[];for(let m of ['0','1','5','6','10'])for(let seed=0;seed<13;seed++){
let original=createArray(m,seed);for(let bits=0;bits<64;bits++){
let bad=[0,1,2,3,4,5].filter(d=>(bits>>d)&1);
let expected=m==='0'?bad.length===0:m==='1'?bad.length<6:m==='5'?bad.length<=1:m==='6'?bad.length<=2:![[0,1],[2,3],[4,5]].some(pair=>pair.every(d=>bad.includes(d)));
let rr=reconstruct(m,mask(original,new Set(bad)));
if(rr.ok!==expected||expected&&JSON.stringify(rr.rows.map(r=>r.row))!==JSON.stringify(original))errors.push([m,seed,bits]);checks++;
}}return {checks,errors};})()`);
console.log('independent model checks',model.checks,model.errors.length);assert.equal(model.errors.length,0);
function click(dataset={},id=''){events.click({target:{closest:()=>({dataset,id,disabled:false})}});}
function radio(key,value){events.change({target:{matches:s=>s==='[data-answer]',dataset:{answer:key},value:String(value)}});}
assert(nodes.main.innerHTML.includes('diskgrid'));

click({fail:'0'});click({fail:'1'});assert.equal(run('failed.size'),2);
assert(nodes.main.innerHTML.includes('X ⊕ Y = S'));

click({},'rebuild');assert.equal(run('failed.size'),0);assert.equal(run('JSON.stringify(physical)===JSON.stringify(createArray("6"))'),true);
click({fail:'0'});click({fail:'1'});click({fail:'2'});assert.equal(run('reconstruct(mode,physical).ok'),false);
click({},'resetArray');for(let i=0;i<4;i++)node('byte'+i).value=String(i===0?255:i);click({},'writeData');assert.equal(run('decode("6",0,physical[0]).data[0]'),255);
click({mode:'10'});click({fail:'0'});click({fail:'1'});assert.equal(run('reconstruct(mode,physical).ok'),false);
click({},'resetArray');click({fail:'0'});click({fail:'2'});click({fail:'4'});assert.equal(run('reconstruct(mode,physical).ok'),true);
click({nav:'backup'});click({},'backupMake');click({},'editFile');click({},'deleteFile');click({},'backupRestore');assert.equal(run('backup.version'),'v1');
click({nav:'missions'});
for(let mid of ['r0','r1','r5','r6','r10','bk']){
 click({mission:mid});radio(mid+':base',1);click({check:'base'});assert.equal(run(`has("${mid}","base")`),false);
 radio(mid+':base',0);click({check:'base'});assert.equal(run(`has("${mid}","base")`),true);
 click({stage:'1'});for(let i=0;i<3;i++)click({},'nextEx');for(let i=0;i<4;i++)click({seq:String(i)});click({},'checkSeq');assert.equal(run(`has("${mid}","seq")`),true);
 click({stage:'2'});let n=run('mission().conds.length');for(let i=0;i<n;i++){click({predict:i+':yes'});click({runExp:String(i)});} radio(mid+':compare',0);click({check:'compare'});click({stage:'3'});for(let k of ['q1','q2']){radio(mid+':'+k,0);click({check:k});}
 radio(mid+':transfer-0',0);radio(mid+':transfer-1',0);click({check:'transfer'});assert.equal(run(`completeMission("${mid}")`),true);
 click({missionBack:''});
}
assert.equal(run('score()'),600);
click({nav:'report'});node('student').value='Test Učenik';click({},'saveName');click({},'exportReport');
assert.equal(run('progress.name'),'Test Učenik');assert.equal(JSON.parse(memory['raid-laboratorij-2026-v1']).name,'Test Učenik');assert(nodes.exportStatus.textContent.includes('Preuzimanje'));

console.log('Event handlers, all missions and report PASS.');

assert(!/<script[^>]+src=|<link[^>]+rel=[\"']stylesheet[\"']/i.test(html),'Standalone HTML must embed scripts and styles');
console.log('Standalone source contains embedded code and styles.');
// Regression: browser-injected DOM and learner state must never enter the download.
node('raid-style').textContent=html.match(/<style\b[^>]*>([\s\S]+?)<\/style>/)[1];
node('raid-code').textContent=js;
node('raid-code').tagName='SCRIPT';
node('raid-style').tagName='STYLE';
Object.defineProperty(document,'documentElement',{get(){throw new Error('Do not export the live page DOM');}});
assert.equal(run('standaloneHTML()'),html,'Download must equal the clean authored HTML byte for byte');
assert(!run('standaloneHTML()').includes('Test Učenik'),'Do not embed learner name in app download');
console.log('Clean offline export excludes live DOM and learner data: PASS.');
assert.equal(run('document.body.dataset.area'),'raid');
assert.doesNotMatch(html,/<iframe\b|\bsrcdoc=|scrolling="no"|height:\s*720px|\bpostMessage\(|touch-action:\s*none|\.preventDefault\(\)/i);
assert.match(html,/\.backup-host\{[^}]*overflow:visible/);
for (const id of ['diskHost','backupHost']) {
  const host=node(id);
  host.isConnected=true;
  host.getBoundingClientRect=()=>({top:130});
  host.attachShadow=opts=>{
    assert.equal(opts.mode,'open');assert(!host.shadowRoot);
    const handlers={}, elements={};
    const getElementById=k=>elements[k]??(elements[k]={
      value:'', textContent:'', innerHTML:'', isConnected:true,
      getBoundingClientRect:()=>({top:1250}),classList:{toggle(){}},setAttribute(){}
    });
    return host.shadowRoot={host,innerHTML:'',querySelectorAll:()=>[],getElementById,
      addEventListener:(k,fn)=>handlers[k]=fn,
      press:(dataset={},id='')=>handlers.click({target:{closest:()=>({dataset,id,disabled:false})}})
    };
  };
}
node('areaSwitch').getBoundingClientRect=()=>({height:66});
let scrolled=null;
Object.assign(context.window,{innerWidth:440,scrollY:110,scrollTo:(x,y)=>{scrolled=y}});
click({area:'diskovi'});
assert.equal(run('activeArea'),'diskovi');assert(nodes.main.hidden);assert(!nodes.diskHost.hidden);assert(nodes.backupHost.hidden);
const disks=nodes.diskHost.shadowRoot;
assert.match(disks.innerHTML,/sim-content embedded/);
const diskMain=disks.getElementById('main');
assert.match(diskMain.innerHTML,/Radna površina diskova/);
assert.match(diskMain.innerHTML,/Usporedba datotečnih sustava/);
disks.press({action:'pickdisk',disk:'2'});
assert.equal(scrolled,110+1250-66-8);
disks.getElementById('style').value='GPT';
disks.press({action:'init'});
assert.match(diskMain.innerHTML,/Disk 2 koristi GPT/);
const work=diskMain.innerHTML;
click({area:'kopije'});assert(!nodes.backupHost.hidden);assert(nodes.diskHost.hidden);
const copies=nodes.backupHost.shadowRoot;
assert.notEqual(copies,disks);
const copyMain=copies.getElementById('main');
assert.match(copyMain.innerHTML,/studentStart/);
copies.press({nav:'lab'});
assert.match(copyMain.innerHTML,/id="restore"/);
assert.equal(scrolled,110+130-66-8);
click({area:'raid'});assert(!nodes.main.hidden);assert(nodes.diskHost.hidden);assert(nodes.backupHost.hidden);
click({area:'diskovi'});assert(!nodes.diskHost.hidden);assert.equal(nodes.diskHost.shadowRoot,disks);
assert.equal(diskMain.innerHTML,work);assert.equal(run('score()'),600);
click({area:'kopije'});assert.equal(nodes.backupHost.shadowRoot,copies);
assert.match(copyMain.innerHTML,/id="restore"/);
assert.equal(run('standaloneHTML()'),html);
assert.equal(fs.readFileSync(require('node:path').join(__dirname,'..','downloads','Laboratorij_pohrane_i_oporavka.html'),'utf8'),html);
assert.equal(fs.readFileSync(require('node:path').join(__dirname,'..','downloads','RAID_simulator.html'),'utf8'),html);
console.log('Single-page scrolling, mobile jump targets, preserved area state and clean offline copies: PASS');
