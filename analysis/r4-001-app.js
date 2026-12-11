'use strict';
const $=id=>document.getElementById(id);let snapshot=null,revision=0;
const digest=async b=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(v=>v.toString(16).padStart(2,'0')).join('');
const decode=b=>new TextDecoder('utf-8',{fatal:true}).decode(b);
async function bytes(path){const r=await fetch('../'+path,{cache:'no-store'});if(!r.ok)throw Error('取得失敗 '+path+' '+r.status);return new Uint8Array(await r.arrayBuffer());}
async function bound(e){const b=await bytes(e.path);if(b.length!==e.bytes||await digest(b)!==e.sha256)throw Error('bytes/hash不一致 '+e.path);return b;}
let amendmentPromise;
async function sourceBound(path,expected,m){
 if(await digest(await bytes(path))===expected)return;
 if(!amendmentPromise)amendmentPromise=(async()=>{
  const a=JSON.parse(decode(await bytes('research/r3-001/r4-l01-amendment.json'))),allowed=['analysis/r4-001-app.js','analysis/r4-001-contracts.js','verification/r4_001_checker.py'];
  if(a.schema_version!=='r4-l01-validator-amendment-1'||a.original_generation_sha!==m.implementation_sha||a.original_input_hash!==m.input_hash||Observatory.canonicalJSON(Object.keys(a.sources).sort())!==Observatory.canonicalJSON(allowed))throw Error('R4-L01 amendment binding');
  for(const[p,e]of Object.entries(a.sources)){if(e.original_sha256!==m.binding.source_hashes[p]||e.original_snapshot!=='research/r3-001/r4-l01-original/'+p.split('/').at(-1)||await digest(await bytes(e.original_snapshot))!==e.original_sha256||await digest(await bytes(p))!==e.amended_sha256)throw Error('R4-L01 source bytes');}
  return a;
 })();
 const a=await amendmentPromise;if(!a.sources[path]||a.sources[path].original_sha256!==expected)throw Error('R4 source hash不一致 '+path);
}
function clear(msg){amendmentPromise=undefined;snapshot=null;window.r4Ready=false;window.r4Snapshot=null;$('map').replaceChildren();$('timeline').replaceChildren();$('detail').textContent=msg;$('totals').textContent='表示停止';$('raw').removeAttribute('href');$('provenance').textContent='';for(const id of ['degree','constant'])$(id).disabled=true;}
async function historical(){
 const frame=$('historical-validator');await new Promise((resolve,reject)=>{const timer=setTimeout(()=>{frame.removeEventListener('load',loaded);reject(Error('旧版ページの取得時間上限'));},30000);function loaded(){if(!frame.contentWindow.location.href.endsWith('/boundary.html'))return;clearTimeout(timer);frame.removeEventListener('load',loaded);resolve();}frame.addEventListener('load',loaded);frame.src='boundary.html';});const start=performance.now();
 while(performance.now()-start<30000){const w=frame.contentWindow;if(w?.boundaryReady===true&&w.boundarySnapshot)return JSON.parse(JSON.stringify(w.boundarySnapshot));const error=w?.document?.getElementById('error')?.textContent;if(error)throw Error('旧保証の検査失敗: '+error);await new Promise(resolve=>setTimeout(resolve,50));}
 throw Error('旧保証の読込み時間上限');
}
function detail(cell){
 if(!snapshot)return;$('detail').textContent=JSON.stringify(cell,null,2);$('raw').href='index.html?phase=4#'+encodeURIComponent(JSON.stringify({version:'3',dataset:'finite-boundaries',query:cell.record_id}));$('timeline').replaceChildren();
 const labels={initial:'初期H5',refined:'理論・H20完全追試後',final:'文献証人伝播後','r4-001':'R4-001 証人・最小高さの確認'};
 for(const step of cell.stages){const section=document.createElement('section'),h=document.createElement('h3'),p=document.createElement('p'),facts=document.createElement('pre');h.textContent=labels[step.stage]+'：'+({yes:'存在',no:'非存在',unknown:'研究内未判定'})[step.status];p.textContent=step.reason;facts.textContent=JSON.stringify(step,null,2);section.append(h,p,facts);for(const id of step.proof_ids){const a=document.createElement('a');a.textContent=id+' ';a.href='../'+snapshot.proof_catalog[id];section.append(a);}if(step.finite_evidence_node){const a=document.createElement('a');a.href='../datasets/r4-001/finite-verification.json';a.textContent=' H33全候補の非存在・H34全解・最小高さ34の検査証拠';section.append(a);}if(step.finite_search){const root=snapshot.roots.find(r=>r.node_id===step.finite_search.source_node),pre=document.createElement('pre');pre.textContent='過去の有限不発の根拠（大域非存在ではない）\n'+JSON.stringify(root,null,2);section.append(pre);}if(step.transformation){const root=snapshot.roots.find(r=>r.node_id===step.transformation.source_node)||snapshot.cells.flatMap(c=>c.stages).find(s=>s.node_id===step.transformation.source_node),pre=document.createElement('pre');pre.textContent='変換元の根拠\n'+JSON.stringify(root,null,2);section.append(pre);}$('timeline').append(section);}
}
function render(){if(!snapshot)return;const n=Number($('degree').value),constant=$('constant').value;$('map').replaceChildren();const head=document.createElement('tr');for(const t of ['p / q','0','1','2','3']){const th=document.createElement('th');th.textContent=t;head.append(th);}$('map').append(head);for(let p=0;p<=3;p++){const tr=document.createElement('tr'),th=document.createElement('th');th.textContent=p;tr.append(th);for(let q=0;q<=3;q++){const td=document.createElement('td'),cell=snapshot.cells.find(c=>{const e=c.subject.equation;return e.n===n&&e.p===p&&e.q===q&&e.c===constant;});if(!cell)td.textContent='—';else{const status=cell.stages.at(-1).status;td.textContent=({yes:'≥1',no:'×',unknown:'?'})[status]+' / H5個数 '+cell.initial_box.ordered_count;td.dataset.recordId=cell.record_id;td.style.background=({yes:'#d5ede1',no:'#eee',unknown:'#fff0c6'})[status];td.style.cursor='pointer';td.onclick=()=>detail(cell);}tr.append(td);}$('map').append(tr);}}
async function load(){const ticket=++revision,version=$('version').value;clear('保証と来歴を検査中');$('error').textContent='';$('reload').disabled=true;try{const parent=await historical();let checked=parent;if(version==='current'){
 const m=R4Boundary.descriptor(JSON.parse(decode(await bytes('datasets/r4-001/manifest.json'))));if(await digest(new TextEncoder().encode(Observatory.canonicalJSON(m.binding)))!==m.input_hash)throw Error('R4 input_hash不一致');
 await bound(m.binding.parent);await Promise.all(Object.entries(m.binding.source_hashes).map(([p,h])=>sourceBound(p,h,m)));
 const [layer,finite,solutions]=await Promise.all(['layer','finite','solutions'].map(async k=>JSON.parse(decode(await bound(m.artifacts[k])))));
 checked=R4Boundary.validate(m,layer,finite,solutions,parent);const provided=JSON.parse(decode(await bound(layer.roots[0].source)));if(Observatory.canonicalJSON(provided)!==Observatory.canonicalJSON(m.binding.specification))throw Error('提供入力と仕様の不一致');
 }
 if(ticket!==revision)return;snapshot=checked;window.r4Snapshot=checked;window.r4Ready=true;for(const id of ['degree','constant'])$(id).disabled=false;const count=version==='current'?checked.counts['r4-001']:checked.counts.final;$('totals').textContent=`存在 ${count.yes} / 非存在 ${count.no} / 研究内未判定 ${count.unknown} · ${version==='current'?'R4-001反映後':'Phase 4/5確定時'}`;$('provenance').textContent=JSON.stringify(checked.provenance,null,2);$('detail').textContent='セルを選択してください';render();const url=new URL(location.href);url.searchParams.set('version',version);history.replaceState(null,'',url);
 }catch(e){if(ticket===revision){clear('検査失敗。未検査・古い現在状態を表示しない。');$('error').textContent=e.message;}}finally{if(ticket===revision)$('reload').disabled=false;}}
for(const[id,values]of [['degree',[2,3,4,6]],['constant',Array.from({length:11},(_,i)=>i-5)]])for(const v of values){const o=document.createElement('option');o.value=v;o.textContent=v;$(id).append(o);}
$('degree').value='3';$('constant').value='4';$('version').value=new URLSearchParams(location.search).get('version')==='phase5'?'phase5':'current';for(const id of ['degree','constant'])$(id).onchange=render;$('version').onchange=load;$('reload').onclick=load;load();
