const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const location=process.argv[2]||path.join(__dirname,'..','downloads','Upravljanje_diskovima_simulator.html');
const html=fs.readFileSync(location,'utf8');
let source=html.match(/<script id="disk-code">\n([\s\S]*?)<\/script>/)[1];
if(!source.includes('function renderRecovery('))source+='\n'+fs.readFileSync(path.join(__dirname,'recovery.js'),'utf8');
const storage=new Map();
let elm,evaluate;
function boot(blocked=false){
  const nodes=new Map();
  elm=id=>{if(!nodes.has(id))nodes.set(id,{value:'',classList:{toggle(){}},style:{},setAttribute(){},addEventListener(){}});return nodes.get(id)};
  const document={getElementById:elm,querySelectorAll:()=>[],addEventListener(){},body:{}};
  const window={scrollTo(){},addEventListener(){}};window.parent=window;
  const localStorage={getItem:k=>storage.get(k)||null,setItem:(k,v)=>{if(blocked)throw Error('disabled');storage.set(k,v)},removeItem:k=>storage.delete(k)};
  const ctx=vm.createContext({document,window,localStorage,requestAnimationFrame:fn=>fn(),Date,console,confirm:()=>true});
  evaluate=text=>vm.runInContext(text,ctx);
  evaluate(source);
  evaluate('state=blank("Učenik X");state.started="2026-01-01T00:00:00.000Z"');
}
const check=expression=>assert.ok(evaluate(expression),expression);
function press(action,verify=true){
  if(verify)check('renderRecovery().includes(\'data-action="rec-'+action+'"\')');
  evaluate('recoveryAction({dataset:{action:"rec-'+action+'"}})');
}
function setup(){for(const a of ['copy1','edit','copy2','unplug'])press(a)}
function expectCount(c){check('recoveryReport().completed==='+c)}
boot();
expectCount(0);press('verify',false);check('recoveryReport().events.length===0');setup();
press('incident');check('recoveryReport().events.length===4');check('renderRecovery().includes("Prije događaja odaberi")');
elm('recPredict').value='yes';press('incident');
check('recoveryReport().experiments[0].readable===false&&recoveryReport().experiments[0].predictedReadable===true');
check('recoveryReport().experiments[0].afterIncident.E===1');
press('F2',false);check('recoveryReport().events.length===5');
press('E');press('verify');expectCount(0);check('renderRecovery().includes("20 °C")');
press('connect');press('F1');press('verify');expectCount(0);press('F2');boot();
press('verify');expectCount(1);check('recoveryReport().experiments[0].attempts.length===3');
check('recoveryReport().experiments[0].attempts.map(v=>v.verified).join()==="false,false,true"');
check('recoveryReport().experiments[0].attempts[0].bytes===recoveryReport().experiments[0].attempts[2].bytes');
check('recoveryReport().experiments[0].attempts[0].content!==recoveryReport().experiments[0].attempts[2].content');
press('next');elm('recPredict').value='no';press('incident');
check('recoveryReport().experiments[1].readable===true&&recoveryReport().experiments[1].predictedReadable===false');
check('recoveryReport().experiments[1].afterIncident.E===null&&recoveryReport().experiments[1].afterIncident.Fconnected===false');
press('rebuild',false);press('open');press('replace');boot();press('rebuild');press('verify');expectCount(2);
check('renderRecovery().includes("Oba su pokusa dovršena")');
check('recoveryReport().experiments[1].attempts[0].source==="disk2"');
check('xp()===0&&pracScore()===0');
evaluate('const finalReport=recoveryReport();recoveryClear()');
expectCount(0);check('recoveryValid(finalReport)&&recoveryImport(finalReport)');expectCount(2);
check('!recoveryValid({})&&!recoveryValid(null)&&!recoveryImport({...finalReport,completed:3})');
check('!recoveryImport({...finalReport,events:finalReport.events.slice(0,-1)})');
check('!recoveryImport({...finalReport,events:finalReport.events.map(e=>({...e,action:"verify"}))})');expectCount(2);
evaluate('state.name="Učenik Y"');expectCount(0);
evaluate('state.name="Učenik X";state.started="2026-02-01T00:00:00.000Z"');expectCount(0);
evaluate('recoveryClear()');boot(true);setup();check('renderRecovery().includes("izvezi rad")');
elm('recPredict').value='no';press('incident');press('connect');press('F2');press('verify');expectCount(1);
press('next');elm('recPredict').value='yes';press('incident');press('open');press('replace');press('rebuild');press('verify');expectCount(2);
check('recoveryValid(recoveryReport())');
console.log('Recovery A/B: verified both incident paths, incorrect versions, reload, report replay, student isolation, no storage');
