"use strict";
const assert=require("node:assert/strict");
const fs=require('node:fs'), path=require('node:path');
const html=fs.readFileSync(path.join(__dirname,'..','downloads','Sigurnosne_kopije_simulator.html'),'utf8');
const source=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const loaded={exports:{}};
new Function('module', source)(loaded);
const M=loaded.exports;
let checks=0;
const check=(condition,message)=>{checks++;assert.ok(condition,message);};
const equal=(actual,expected,message)=>{checks++;assert.deepEqual(actual,expected,message);};
const clone=x=>JSON.parse(JSON.stringify(x));
const subset=(ids,mask)=>ids.filter((_,i)=>mask&(1<<i));

for(const strategy of ["full","inc","diff"]){
  const sets=M.buildSets(strategy),ids=sets.map(s=>s.id);
  equal(sets.length,6,"six daily copies");
  for(let day=0;day<6;day++){
    const needed=M.neededIds(sets,day),result=M.restore(sets,needed,day);
    check(result.ok,strategy+" day "+day+" reconstructs");
    equal(result.state,M.snapshots[day],"all contents including deletion match");
    equal(result.applied,needed,"dependencies applied chronologically");
    check(M.compareStates(M.snapshots[day],result.state).equal,"independent comparison");
    equal(result.size,needed.reduce((n,id)=>n+sets.find(s=>s.id===id).size,0),"restore reads all selected payload sizes");
    // Exhaust every possible selected subset of the six-copy catalog.
    for(let bits=0;bits<64;bits++){
      const selected=subset(ids,bits),shouldPass=selected.length===needed.length&&needed.every(id=>selected.includes(id));
      const r=M.restore(sets,selected,day);
      equal(r.ok,shouldPass,strategy+" day "+day+" subset "+bits);
      if(r.ok)equal(r.state,M.snapshots[day],"success never returns wrong original state");
      else equal(r.state,null,"failure never supplies hidden original data");
    }
    // Exhaust every simultaneous loss combination when the intended set is selected.
    for(let bits=0;bits<64;bits++){
      const lost=subset(ids,bits),shouldPass=needed.every(id=>!lost.includes(id));
      const r=M.restore(sets,needed,day,lost);
      equal(r.ok,shouldPass,strategy+" day "+day+" loss mask "+bits);
      if(r.ok)equal(r.state,M.snapshots[day],"surviving chain returns exact version");
      else {equal(r.state,null,"lost chain has no synthetic state");equal(r.applied,[],"failed preflight applied nothing");}
    }
    const reverse=M.restore(sets,[...needed].reverse(),day);
    check(reverse.ok,"selection click order does not affect valid chronological restore");
    equal(reverse.state,M.snapshots[day],"canonical order makes restore correct");
    const truncated=M.buildSets(strategy,day);
    equal(M.restore(truncated,M.neededIds(truncated,day),day).state,M.snapshots[day],"partial week builds correctly");
  }
  sets.forEach(s=>{
    equal(s.size,M.sizeOf(s.ops.put),"only actual stored file contents counted");
    if(s.type==="full")equal(s.ops.del,[],"full catalog excludes tombstones");
  });
}

const inc=M.buildSets("inc"),diff=M.buildSets("diff");
equal(inc[1].size,32,"Monday stores changed project 24 MB plus new results 8 MB");
equal(inc[2].ops.del,["privremeno"],"Tuesday tombstone records original deletion");
equal(inc[4].ops.del,["rezultati"],"Thursday tombstone records new-file deletion");
equal(inc[4].ops.put.privremeno.rev,2,"recreated file has correct new contents");
check(!Object.hasOwn(diff[4].ops.put,"rezultati")&&!diff[4].ops.del.includes("rezultati"),"file absent at base and target does not need diff operation");
equal(diff[4].ops.put.privremeno.rev,2,"differential replaces original with recreated version");
check(!Object.hasOwn(M.restore(inc,M.neededIds(inc,2),2).state,"privremeno"),"Tuesday target preserves deletion");
equal(M.restore(inc,M.neededIds(inc,4),4).state.privremeno.text,M.snapshots[4].privremeno.text,"Thursday recreates without resurrecting old content");
check(Object.isFrozen(M.snapshots)&&Object.isFrozen(M.snapshots[0].projekt),"reference states are immutable");
const fresh=M.buildSets("inc");fresh[0].ops.put.projekt.text="Changed copy, not original";
check(M.snapshots[0].projekt.text!==fresh[0].ops.put.projekt.text,"copy creation does not alias source");

// Custom content, unrelated day numbers and deliberately different payload prove that
// reconstruction does not consult the module's demonstration snapshots.
const f=(text,rev=1,size=7)=>({name:"Custom.txt",rev,size,text});
const custom=[
  {id:"BASE",type:"full",day:10,baseId:"BASE",parentId:null,ops:{put:{x:f("Original custom content"),gone:f("Will disappear")},del:[]},size:999},
  {id:"STEP",type:"inc",day:12,baseId:"BASE",parentId:"BASE",ops:{put:{x:f("Recovered solely from STEP",2,9)},del:["gone"]},size:999},
  {id:"END",type:"inc",day:15,baseId:"BASE",parentId:"STEP",ops:{put:{y:f("New custom file",1,3)},del:[]},size:999}
];
const cr=M.restore(custom,["END","BASE","STEP"],15);
check(cr.ok,"custom catalog restore succeeds");
equal(cr.state,{x:f("Recovered solely from STEP",2,9),y:f("New custom file",1,3)},"restore uses catalog payload, not built-in original data");
equal(cr.size,26,"size recomputed from actual payload, not display metadata");
const preserved=clone(custom);cr.state.x.text="Edited output";equal(custom,preserved,"restored state does not alias backup payload");
const dcustom=[custom[0],{id:"DIFF",type:"diff",day:16,baseId:"BASE",parentId:"BASE",ops:{put:{z:f("Differential contents")},del:["gone"]},size:7}];
equal(M.restore(dcustom,["DIFF","BASE"],16).state,{x:f("Original custom content"),z:f("Differential contents")},"custom differential payload preserves base unmodified file");

const faults=[
  [[],[],0],
  [inc,["F0","F0"],0],
  [inc,["UNKNOWN"],0],
  [inc,["F0"],8],
  [inc,null,0],
  [inc,["F0"],0,{}],
  [[...inc,clone(inc[0])],["F0"],0],
  [[inc[1]],["I1"],1],
  [[{...inc[0],ops:{put:{x:{name:"bad"}},del:[]}}],["F0"],0],
  [[{...inc[0],ops:{put:{},del:["x"]}}],["F0"],0],
  [[inc[0],{...inc[1],parentId:"I1"}],["F0","I1"],1],
  [[inc[0],{...inc[1],baseId:"NOT_BASE"}],["F0","I1"],1],
  [[inc[0],{...inc[1],ops:{put:{x:f("x")},del:["x"]}}],["F0","I1"],1]
];
faults.forEach(args=>{const r=M.restore(...args);check(!r.ok,"malformed or incomplete request fails");equal(r.state,null,"bad request exposes no data");check(r.error.length>0,"failure gives readable reason");});
check(!M.compareStates({x:f("A")},{x:f("B")}).equal,"content comparison rejects same filename and revision with wrong text");
check(!M.compareStates({}, {x:f("A")}).equal,"comparison notices extra restored file");
check(M.compareStates({},{}).equal,"two empty states are equal");

for(const location of ["same","usb","offsite"])for(const event of ["delete","disk","malware","fire"])for(const offline of [false,true]){
  const r=M.incident(location,event,offline);
  const expected=event==="delete"?true:event==="disk"?location!=="same":event==="fire"?location==="offsite":location!=="same"&&offline;
  equal(r.backupAvailable,expected,"incident "+location+"/"+event+"/"+offline);
  check(r.reason.length>20,"incident states scenario assumptions");
}
console.log(JSON.stringify({result:"PASS",checks,coverage:"3 strategies × 6 days; all 64 selection subsets and all 64 loss masks; deletion/recreation; arbitrary catalog reconstruction; malformed inputs; 24 incident combinations"},null,2));
