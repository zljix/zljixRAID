// Run with Node.js. An optional first argument selects a different standalone HTML.
const fs=require("node:fs"),path=require("node:path"),vm=require("node:vm"),assert=require("node:assert/strict");
const html=fs.readFileSync(process.argv[2]||path.join(__dirname,"..","downloads","Upravljanje_diskovima_simulator.html"),"utf8");
const code=html.match(/<script id="disk-code">([\s\S]*?)<\/script>/)[1];
const elements={},storage=new Map();
const el=id=>elements[id]??={value:"",innerHTML:"",textContent:"",click(){},remove(){},setAttribute(){},classList:{toggle(){}}};
let blob,confirmed=false;
const window={addEventListener(){},scrollTo(){}};window.parent=window;
const document={getElementById:el,querySelectorAll:()=>[],addEventListener(){},createElement:()=>el("download"),body:{appendChild(){}}};
const context=vm.createContext({window,document,Blob,Date,console,URL:{createObjectURL:b=>(blob=b,"blob:test"),revokeObjectURL(){}},
  localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v),removeItem:k=>storage.delete(k)},
  requestAnimationFrame:f=>f(),setTimeout(){},confirm:()=>confirmed});
const run=s=>vm.runInContext(s,context);
run(code);
(async()=>{
  run(`
    state=blank("Učenik");
    for(const m of MISSIONS){
      recordAnswer(m,"core",false,[m.core.opts[1]]);
      recordAnswer(m,"core",true,[m.core.c]);
      recordAnswer(m,"seq",true,m.seq.map((_,i)=>i));
      for(const i of [0,1])state.experiments[m.id+":exp"+i]={condition:i?"B":"A",runs:1,at:state.started,prediction:m.pred[0],firstPrediction:m.pred[0],...runExp(m,i)};
      recordAnswer(m,"compare",true,[m.compare.c]);
      m.checks.forEach((q,i)=>recordAnswer(m,"check"+i,true,[q.c]));
      recordAnswer(m,"transfer",true,m.transfer.map(q=>q.c));
    }
    for(const d of state.practice.disks){
      init(d,"GPT");const p=create(d,0,d.capacity).p;format(d,p,d.id===1?"exFAT":"NTFS");
      letter(state.practice.disks,d,p,d.id===1?"D":"E");write(p,"demo",5368709120n);
    }
    state.practiceChecks={last:{at:state.started,disks:state.practice.disks,score:30},best:30,history:[{at:state.started,score:30}]};
    exportReport();
  `);
  const original=JSON.parse(await blob.text());
  original.version="1.0.0";delete original.recovery;
  original.missionXP=0;original.practical.submissions.last.score=0;original.practical.submissions.best=0;
  original.missions[0].records.core.firstCorrect=true;
  original.missions[0].records.core.correct=false;
  original.missions[0].experiments[0].result="pogrešno";
  original.missions[0].experiments[0].visual=null;
  context.sample=original;
  run("state=restoreDiskReport(sample)");
  assert.equal(run("xp()"),600);assert.equal(run("pracScore()"),30);
  assert.equal(run("state.practiceChecks.best"),30);
  assert.equal(run("state.records['gpt:core'].firstCorrect"),false);
  assert.equal(run("state.experiments['gpt:exp0'].result"),"Neće uspjeti");
  run("state=restoreDiskLocal(JSON.parse(JSON.stringify(state)))");
  assert.equal(run("xp()"),600);
  const old=run("JSON.stringify(state)");
  const malformed=[
    o=>o.app="Drugi simulator",o=>o.version="99.0.0",o=>o.student=" ",o=>o.missions.pop(),
    o=>o.missions[0].records.seq.lastAnswer=[1,1,1,1],o=>o.missions[0].experiments[0]=null,
    o=>o.missions[0].records.core.lastAnswer=["nepoznat odgovor"],o=>o.practical.disks[0].capacity=0,
    o=>o.practical.disks[0].parts[0].fs="FAT32",o=>o.practical.disks[1].parts[0].letter="D",
    o=>o.practical.disks[0].parts[0].files[0].bytes="nije broj",o=>o.practical.disks[0].parts[0].len=1024,
    o=>o.practical.submissions.last.disks[1].parts[0].letter="C",
    o=>{const d=o.practical.disks[0];d.parts.push({...d.parts[0],id:d.next++,letter:"G"})}
  ];
  for(const mutate of malformed){context.input=structuredClone(original);mutate(context.input);assert.throws(()=>run("restoreDiskReport(input)"))}
  assert.equal(run("JSON.stringify(state)"),old);
  const next=structuredClone(original);next.student="Drugi učenik";
  next.practical.submissions.bestEvidence=structuredClone(next.practical.submissions.last);
  next.practical.submissions.last.disks[0].parts[0].letter="";
  next.practical.disks[0].parts[0].letter="";
  context.file=new Blob([JSON.stringify(next)]);
  await run("importDiskFile(file)");assert.equal(run("JSON.stringify(state)"),old);
  confirmed=true;
  await run("importDiskFile(new Blob(['{']))");assert.equal(run("JSON.stringify(state)"),old);
  await run("importDiskFile(file)");
  assert.equal(run("state.name"),next.student);assert.equal(run("nav"),"report");
  assert.equal(run("state.practiceChecks.best"),30);assert.equal(run("state.practiceChecks.last.score"),26);
  assert.equal(run("pracScore()"),26);assert.equal(run("state.practice.disks[0].parts[0].files.length"),1);
  assert.equal(run("restoreDiskLocal(JSON.parse(localStorage.getItem(KEY))).name"),next.student);
  console.log("Disk imports passed: v1, local round trip, 600 XP, 30/26 evidence, cancellation, invalid JSON and "+malformed.length+" invalid reports.");
})().catch(err=>{console.error(err);process.exitCode=1});
