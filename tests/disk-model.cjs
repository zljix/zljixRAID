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
test(el('main').innerHTML.includes('Radna površina diskova'));
const model=ev(`(() => {
 let count=0; const A=(b)=>{if(!b)throw Error('assert '+count);count++};
 let d=disk(1,3145728); A(!create(d,0,1).ok); A(init(d,'MBR').ok); A(cap(d)===2097152);A(!create(d,0,2621440).ok);
 for(let i=0;i<4;i++)A(create(d,i*1024,1024).ok);A(!create(d,4096,1024).ok);A(!init(d,'GPT').ok);A(!create(d,0,1).ok);
 for(let p of [...d.parts])A(remove(d,p).ok);A(gaps(d).length===1);A(init(d,'GPT').ok);A(create(d,0,2621440).ok);
 let dg=disk(2,200);init(dg,'GPT');for(let i=0;i<128;i++)A(create(dg,i,1).ok);A(!create(dg,128,1).ok);
 for(let fs of ['FAT32','exFAT','NTFS']){let {d,p}=build(fs);A(write(p,'limit',FATMAX).ok);A(write(p,'over',FATMAX+1n).ok===(fs!=='FAT32'));A(!write(p,'limit',1n).ok);A(!write(p,'huge',BigInt(p.len)*MIB).ok);let before=used(p);A(letter([d],d,p,'E').ok);A(used(p)===before);A(letter([d],d,p,'').ok);A(!write(p,'x',1n).ok);A(format(d,p,'NTFS').ok);A(p.files.length===0);}
 let {d:d1,p:p1}=build('exFAT'),{d:d2,p:p2}=build('NTFS');A(!letter([d1,d2],d2,p2,'D').ok);A(letter([d1,d2],d2,p2,'E').ok);A(!letter([d1,d2],d2,p2,'C').ok);
 let f=fragPrepare(true);A(extents(f,'X')===2);let free=fragStats(f).free;let contents=f.blocks.filter(Boolean).sort().join('');A(fragOptimize(f).ok);A(extents(f,'X')===1);A(fragStats(f).free===free);A(f.blocks.filter(Boolean).sort().join('')===contents);f=fragPrepare(true,'SSD');let orig=f.blocks.join();A(fragOptimize(f).ok);A(f.blocks.join()===orig);
 let expected=[['Neće uspjeti','Uspjet će'],['20 GiB','12 GiB'],['Ne ostaje','Ostaje'],['Upis ne uspijeva','Upis uspijeva'],['Ne','Da'],['2','1']];for(let i=0;i<MISSIONS.length;i++)for(let j=0;j<2;j++)A(runExp(MISSIONS[i],j).result===expected[i][j]);
 return count
})()`);
console.log('Model:',model,'assertions');
nav('practice');test(el('main').innerHTML.includes('Započni svoj rad'));val('name','Testni učenik');action('setname');test(ev('state.name')==='Testni učenik');
for(let [id,fsName,l,cap] of [[1,'exFAT','D',16384],[2,'NTFS','E',24576]]){
 action('pickdisk',{disk:String(id)});val('style','GPT');action('init');val('plen',cap);action('create');val('fs',fsName);val('label','Test');action('format');val('letter',l);action('letter');val('fsize','5368709120');val('fname','test.bin');action('write');
 test(ev('current(state.practice).p.files.length')===1);
}
test(ev('pracScore()')===30);action('submitpractice');test(ev('state.practiceChecks.best')===30);
nav('missions');
for(let m of ev('MISSIONS')){
 action('mission',{id:m.id});test(el('main').innerHTML.includes(m.title));test(!ev('allowed(MISSIONS.find(m=>m.id===activeMission),1)'));
 answer(m.id+':core',m.core.opts[1]);action('check',{k:'core'});test(ev('xp()')%100===0);
 answer(m.id+':core',m.core.c);action('check',{k:'core'});test(ev('allowed(MISSIONS.find(m=>m.id===activeMission),1)'));
 action('stage',{stage:'1'});for(let i=1;i<m.example.length;i++)action('exnext');
 for(let i=m.seq.length-1;i>=0;i--)action('seq',{i:String(i)});action('seqcheck');test(!ev('done(MISSIONS.find(m=>m.id===activeMission),"seq")'));action('seqclear');
 for(let i=0;i<m.seq.length;i++)action('seq',{i:String(i)});action('seqcheck');test(ev('done(MISSIONS.find(m=>m.id===activeMission),"seq")'));
 action('stage',{stage:'2'});val('pred0','');action('experiment',{i:'0'});test(!ev('state.experiments[activeMission+":exp0"]')); 
 for(let i=0;i<2;i++){val('pred'+i,m.pred[0]);action('experiment',{i:String(i)})}
 answer(m.id+':compare',m.compare.c);action('check',{k:'compare'});
 action('stage',{stage:'3'});for(let i=0;i<2;i++){answer(m.id+':check'+i,m.checks[i].c);action('check',{k:'check'+i})}
 for(let i=0;i<2;i++)answer(m.id+':transfer'+i,m.transfer[i].c);action('check',{k:'transfer'});test(ev('missionXP(MISSIONS.find(m=>m.id===activeMission))')===100);
 const before=ev('xp()');action('check',{k:'transfer'});test(ev('xp()')===before);action('missionlist');
}
test(ev('xp()')===600);nav('report');test(el('main').innerHTML.includes('600 / 600 XP'));action('export');
(async()=>{let report=JSON.parse(await exported.text());test(report.missionXP===600);test(report.practical.submissions.best===30);test(report.missions.every(m=>m.experiments.every(x=>x.result)));test(JSON.parse(storage.values().next().value).name==='Testni učenik');
nav('frag');val('medium','HDD');action('fragfragment');test(ev('extents(frag,"X")')===2);action('optimize');test(ev('extents(frag,"X")')===1);val('medium','SSD');action('fragfragment');action('optimize');test(ev('extents(frag,"X")')===2);
console.log('Event/UI-state assertions:',count,'Snapshots:',snapshots.length,'Export JSON ok');
})();
