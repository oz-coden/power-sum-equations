'use strict';
// Commit a complete validated snapshot, or clear every previous result.
const $=id=>document.getElementById(id);let snapshot=null,version=0;
const digest=async b=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(x=>x.toString(16).padStart(2,'0')).join('');
const decode=b=>new TextDecoder('utf-8',{fatal:true}).decode(b);
const unpack=async b=>new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
async function bytes(path){const r=await fetch('../'+path,{cache:'no-store'});if(!r.ok)throw Error('取得失敗 '+path+' ('+r.status+')');return new Uint8Array(await r.arrayBuffer());}
async function bound(path,e){const b=await bytes(path);if(b.length!==e.bytes||await digest(b)!==e.sha256)throw Error('bytes/hash不一致: '+path);return b;}
function clear(message){snapshot=null;window.boundaryReady=false;window.boundarySnapshot=null;$('map').replaceChildren();$('timeline').replaceChildren();$('detail').textContent=message;$('totals').textContent='表示停止';$('raw').removeAttribute('href');$('degree').disabled=true;$('constant').disabled=true;}
function detail(cell){
  if(!snapshot)return;$('detail').textContent=JSON.stringify(cell,null,2);$('raw').href='index.html?phase=4#'+encodeURIComponent(JSON.stringify({version:'3',dataset:'finite-boundaries',query:cell.record_id}));$('timeline').replaceChildren();
  for(const step of cell.stages){
    const section=document.createElement('section'),heading=document.createElement('h3');heading.textContent=({initial:'初期',refined:'理論・H20追試後',final:'文献証人伝播後'})[step.stage]+'：'+({yes:'存在',no:'大域非存在',unknown:'研究内未判定'})[step.status];section.append(heading);
    const p=document.createElement('p');p.textContent=(step.action==='carry'?'前段階から変更なし。':'')+step.reason;section.append(p);
    const facts=document.createElement('pre');facts.textContent=JSON.stringify({node_id:step.node_id,parent_id:step.parent_id,guarantee_kind:step.guarantee_kind,witness:step.witness,witness_height_bound:step.height,finite_search:step.finite_search,transformation:step.transformation,local_obstruction_moduli:step.local_obstruction_moduli},null,2);section.append(facts);
    const links=document.createElement('p');
    for(const id of step.proof_ids){const a=document.createElement('a');a.href='../'+snapshot.proof_catalog[id];a.textContent=id;links.append(a,document.createTextNode(' '));}
    for(const ref of step.source_refs){const a=document.createElement('a'),input=snapshot.provenance.inputs[ref.input];a.href='../'+input.path;a.textContent=ref.input+' / '+ref.record_id+' / SHA-256 '+input.sha256;links.append(a,document.createElement('br'));}
    section.append(links);$('timeline').append(section);
  }
}
function render(){
  if(!snapshot)return;const n=Number($('degree').value),c=$('constant').value,table=$('map');table.replaceChildren();
  const head=document.createElement('tr');for(const text of ['p / q','0','1','2','3']){const th=document.createElement('th');th.textContent=text;head.append(th);}table.append(head);
  for(let p=0;p<=3;p++){const tr=document.createElement('tr'),th=document.createElement('th');th.textContent=p;tr.append(th);for(let q=0;q<=3;q++){const td=document.createElement('td'),cell=snapshot.cells.find(r=>r.subject.equation.n===n&&r.subject.equation.p===p&&r.subject.equation.q===q&&r.subject.equation.c===c);
    if(!cell)td.textContent='—';else{const state=cell.stages[2].status;td.textContent=(state==='yes'?'≥1':state==='no'?'×':'?')+' / H5個数 '+cell.initial_box.ordered_count;td.dataset.recordId=cell.record_id;td.style.background=state==='yes'?'#d5ede1':state==='no'?'#eeeeeb':'#fff0c6';td.style.cursor='pointer';td.onclick=()=>detail(cell);}tr.append(td);}table.append(tr);}
}
async function load(){
  const ticket=++version;clear('保証・来歴を検証中');$('error').textContent='';$('reload').disabled=true;
  try{
    const descriptor=Boundary4.validateDescriptor(JSON.parse(decode(await bytes('datasets/phase-4/boundary-guarantees-manifest.json'))));
    const inputNames=Object.keys(descriptor.inputs),parts=await Promise.all(inputNames.map(k=>bound(descriptor.inputs[k].path,descriptor.inputs[k]))),data=Object.fromEntries(inputNames.map((k,i)=>[k,parts[i]]));
    if(await digest(new TextEncoder().encode(Observatory.canonicalJSON({specification:descriptor.specification,sources:descriptor.source_hashes,inputs:descriptor.inputs})))!==descriptor.input_hash)throw Error('保証input_hash不一致');
    await Promise.all(Object.entries(descriptor.source_hashes).map(async([p,h])=>{if(await digest(await bytes(p))!==h)throw Error('生成source bytes不一致: '+p);}));
    const manifest=Observatory4.validateManifest(JSON.parse(decode(data.primary_manifest))),entry=manifest.datasets.find(e=>e.id==='finite-boundaries');
    if(await digest(new TextEncoder().encode(Observatory.canonicalJSON({specification:manifest.specification,sources:manifest.source_hashes})))!==manifest.input_hash)throw Error('主manifest input_hash不一致');
    if(data.boundary.length!==entry.compressed_bytes)throw Error('主データ圧縮bytes不一致');const raw=await unpack(data.boundary);if(raw.length!==entry.bytes||await digest(raw)!==entry.sha256)throw Error('主データ展開bytes/hash不一致');
    const original=decode(raw).trim().split('\n').map(JSON.parse),refined=JSON.parse(decode(data.refinement)),final=JSON.parse(decode(data.final)),followup=JSON.parse(decode(await unpack(data.followup)));
    const allowed={final:['verification/literature_boundary4.py'],followup:['verification/boundary_followup4.py','powersum/search.py','powersum/v2.py','powersum/model.py','verification/search_checker.py','verification/subject_contract.py']};
    for(const [name,doc]of Object.entries({final,followup})){
      if(Observatory.canonicalJSON(Object.keys(doc.source_hashes).sort())!==Observatory.canonicalJSON(allowed[name].sort()))throw Error('元の生成source一覧不一致');
      await Promise.all(Object.entries(doc.source_hashes).map(async([p,h])=>{if(await digest(await bytes(p))!==h)throw Error('元の生成source bytes不一致: '+p);}));
    }
    if(await digest(new TextEncoder().encode(Observatory.canonicalJSON({parent_sha256:final.parent_sha256,witness:final.literature_witness,sources:final.source_hashes})))!==final.input_hash)throw Error('文献更新input_hash不一致');
    const layer=JSON.parse(decode(await bound(descriptor.layer.path,descriptor.layer))),checked=Boundary4.validate(descriptor,layer,manifest,original,refined,final,followup);
    if(ticket!==version)return;snapshot=checked;window.boundarySnapshot=checked;window.boundaryReady=true;$('degree').disabled=false;$('constant').disabled=false;
    const count=checked.counts.final;$('totals').textContent=`存在 ${count.yes} / 非存在 ${count.no} / 今回未判定 ${count.unknown} · 保証生成 ${checked.provenance.implementation_sha}`;
    $('provenance').textContent=JSON.stringify(checked.provenance,null,2);$('detail').textContent='セルを選択してください';render();
  }catch(error){if(ticket===version){clear('検証失敗。未検証の保証は表示しない。');$('provenance').textContent='';$('error').textContent=error.message;}}
  finally{if(ticket===version)$('reload').disabled=false;}
}
for(const[id,values]of [['degree',[2,3,4,6]],['constant',Array.from({length:11},(_,i)=>i-5)]])for(const value of values){const option=document.createElement('option');option.value=value;option.textContent=value;$(id).append(option);}
$('degree').value='3';$('constant').value='4';$('degree').onchange=render;$('constant').onchange=render;$('reload').onclick=load;load();
