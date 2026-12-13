'use strict';
// Additional sparse guarantees. Parent must first pass the immutable Boundary4 validator.
const R4Boundary=(()=>{
 const C=typeof module!=='undefined'?require('./contracts.js'):Observatory;
 const same=(a,b)=>C.canonicalJSON(a)===C.canonicalJSON(b),need=(v,m)=>{if(!v)throw Error(m);};
 const ids=['P4-finite-boundaries-000229','P4-finite-boundaries-000276'];
 const natural=x=>typeof x==='string'&&/^(0|[1-9][0-9]*)$/.test(x);
 const hash=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x),sha=x=>typeof x==='string'&&/^[a-f0-9]{40}$/.test(x);
 const sources=['experiments/r4_001.py','experiments/r4_001-spec.json','verification/r4_001_oracle.py','verification/r4_001_checker.py','analysis/r4-001-contracts.js','analysis/r4-001-app.js','analysis/r4-001.html','research/r4-001/mathematics.md','powersum/model.py','powersum/v2.py','powersum/search.py'];
 const filters={nonzero:false,primitive:false,nontrivial:false,cancellation_reduced:false,indecomposable:false};
 const subject=(swap=false,H=null)=>({schema_version:'2',zero_power:'one',equation:{n:3,p:swap?3:1,q:swap?1:3,c:swap?'-4':'4'},domain:'nonnegative',height:H,quotient:'ordered',filters});
 function witness(w,s){need(Array.isArray(w)&&w.length===2&&w.every(Array.isArray)&&w[0].length===s.equation.p&&w[1].length===s.equation.q&&w.flat().every(natural),'証人の項数・厳密整数');const power=a=>BigInt(a)**3n;need(w[0].reduce((a,v)=>a+power(v),0n)-w[1].reduce((a,v)=>a+power(v),0n)===BigInt(s.equation.c),'証人の厳密代入');return w;}
 function box(H){
  need(Number.isSafeInteger(H)&&H>=0&&H<=34,'独立検査の高さ契約');const table=Array.from({length:H+1},(_,i)=>{const n=BigInt(i);return n*n*n;}),index=new Map(),found=[];
  // Unrestricted (a,d)|(b,c) partition, without modulo/order reductions.
  for(let b=0;b<=H;b++)for(let c=0;c<=H;c++){const key=(4n+table[b]+table[c]).toString();if(!index.has(key))index.set(key,[]);index.get(key).push([b,c]);}
  for(let a=0;a<=H;a++)for(let d=0;d<=H;d++)for(const[b,c]of index.get((table[a]-table[d]).toString())||[])found.push([a,b,c,d]);
  return found.sort((a,b)=>{for(let i=0;i<4;i++)if(a[i]!==b[i])return a[i]-b[i];return 0;});
 }
 function descriptor(m){
  need(m?.schema_version==='r4-001-manifest-1'&&m.preview===false&&sha(m.implementation_sha)&&hash(m.input_hash),'R4 manifest版・正式生成');
  need(same(Object.keys(m.binding.source_hashes).sort(),[...sources].sort())&&Object.values(m.binding.source_hashes).every(hash),'R4 source一覧');
  need(m.binding.parent.path==='datasets/phase-4/boundary-guarantees.json'&&hash(m.binding.parent.sha256)&&Number.isSafeInteger(m.binding.parent.bytes)&&m.binding.parent.bytes>0,'親保証の束縛');
  const paths={finite:'datasets/r4-001/finite-verification.json',solutions:'datasets/r4-001/solutions.json',layer:'datasets/r4-001/boundary-overlay.json'};
  need(same(Object.keys(m.artifacts).sort(),Object.keys(paths).sort()),'R4 artifact一覧');
  for(const[k,path]of Object.entries(paths)){const e=m.artifacts[k];need(e.path===path&&hash(e.sha256)&&Number.isSafeInteger(e.bytes)&&e.bytes>0&&e.bytes<=1048576,'R4 artifact path/hash/上限');}
  need(same(m.limits,{generated_items_per_path:10000,seconds_per_path:10,serialized_result_bytes:1048576}),'R4資源契約');return m;
 }
 function validate(m,layer,finite,solutions,parent){
  descriptor(m);need(parent.cells.length===572&&same(parent.counts,{initial:{yes:242,no:298,unknown:32},refined:{yes:246,no:320,unknown:6},final:{yes:250,no:320,unknown:2}}),'検査済み親snapshot');
  need(parent.provenance.layer_sha256===m.binding.parent.sha256,'親hash/snapshot');
  for(const d of[layer,finite])need(d.preview===false&&d.implementation_sha===m.implementation_sha&&d.input_hash===m.input_hash&&same(d.source_hashes,m.binding.source_hashes)&&same(d.specification,m.binding.specification),'新保証の来歴');
  need(layer.schema_version==='r4-001-boundary-1'&&finite.schema_version==='r4-001-finite-1','R4証拠版');
  need(same(layer.parent,m.binding.parent)&&same(layer.finite_evidence,m.artifacts.finite)&&same(solutions,finite.solutions),'証拠間参照');
  const spec=m.binding.specification;need(same(spec.equation,{n:3,p:1,q:3,c:'4'})&&spec.domain==='nonnegative'&&spec.quotient==='ordered'&&same(spec.filters,filters)&&same(spec.heights,[33,34])&&same(spec.provided_witness,[['34'],['23','29','14']]),'対象入力の契約');
  const before=box(33),all=box(34),encoded=all.map(z=>[[String(z[0])],z.slice(1).map(String)]),side=[...new Map(all.map(z=>{const w=[[String(z[0])],z.slice(1).sort((a,b)=>a-b).map(String)];return[JSON.stringify(w),w];})).values()];
  need(before.length===0&&all.length>0,'H33の独立完全検査');
  need(same(solutions.subject,subject(false,'34'))&&solutions.height===solutions.subject.height&&solutions.complete===true&&solutions.global_total_count===null&&same(solutions.ordered_solutions,encoded)&&same(solutions.side_representatives,side)&&same(solutions.storage_representatives,side)&&same(solutions.exchanged_ordered_solutions,encoded.map(w=>[w[1],w[0]])),'有限全解集合・商・交換');
  const minimum=String(Math.min(...all.map(z=>Math.max(...z))));
  const guarantees={global_existence:true,empty_complete_box_height:'33',complete_box_height:'34',ordered_count_H33:'0',ordered_count_H34:String(all.length),side_count_H34:String(side.length),storage_count_H34:String(side.length),global_minimum_height:minimum,global_ordered_count_lower:String(all.length),global_ordered_count_upper:null};
  need(same(finite.guarantees,guarantees),'有限/大域保証の混同');
  const input=finite.provided_input;need(same(input.witness,spec.provided_witness)&&input.origin===spec.origin&&input.value==='4'&&same(input.exact_powers,['39304','12167','24389','2744']),'研究者提供入力');witness(input.witness,subject());
  need(same(input.properties,{gcd:1,primitive:true,nontrivial:true,cancellation_reduced:true,indecomposable:true,height:34,nonzero:true})&&same(input.side,side[0])&&same(input.storage,side[0]),'追加述語・正規形');
  need(same(layer.history,{mode:'sparse append',historical_history_nodes:1716,new_history_nodes:2,total_history_nodes:1718,historical_roots:6,new_roots:2,total_roots:8,total_nodes:1726}),'疎な履歴の集計');
  need(Array.isArray(layer.roots)&&layer.roots.length===2,'新根拠数');const supplied=layer.roots[0],complete=layer.roots[1];
  need(supplied.node_id==='R4-001:provided'&&supplied.kind==='researcher_provided_witness'&&same(supplied.subject,subject())&&same(supplied.witness,spec.provided_witness)&&supplied.origin===spec.origin&&supplied.source.path==='experiments/r4_001-spec.json'&&supplied.source.sha256===m.binding.source_hashes[supplied.source.path],'提供根拠');
  need(complete.node_id==='R4-001:finite:H34'&&complete.kind==='finite_complete_verification'&&same(complete.subject,subject(false,'34'))&&same(complete.evidence,m.artifacts.finite)&&same(complete.guarantees,guarantees),'有限完全検査の根拠');
  const original=new Map(parent.cells.map(c=>[c.record_id,c]));need(same(parent.cells.filter(c=>c.stages[2].status==='unknown').map(c=>c.record_id),ids),'更新対象の完全被覆');need(Array.isArray(layer.updates)&&layer.updates.length===2,'疎な更新数');
  const updates=new Map();for(let i=0;i<2;i++){
   const u=layer.updates[i],rid=ids[i],old=original.get(rid);need(u.record_id===rid&&u.node_id===rid+':r4-001'&&u.parent_id===old.stages[2].node_id&&u.stage==='r4-001'&&u.previous_status==='unknown'&&u.status==='yes'&&same(u.subject,old.subject)&&same(u.subject,subject(i===1)),'Subject・親・状態遷移');
   witness(u.witness,u.subject);need(u.minimum_height===minimum&&u.witness_height==='34'&&u.finite_evidence_node==='R4-001:finite:H34'&&u.finite_evidence_swap===(i===1)&&same(u.finite_counts,{H33:'0',H34:String(all.length),side_H34:String(side.length),storage_H34:String(side.length)})&&same(u.global_count,{lower:String(all.length),upper:null}),'有限根拠と最小性の適用');
   if(i===0)need(u.guarantee_kind==='researcher_witness'&&same(u.proof_ids,['R4-001-WITNESS','R4-001-COVERAGE','R4-001-MINIMUM'])&&same(u.transformation,{kind:'same_side_permutation',source_node:'R4-001:provided',positive_indices:[0],negative_indices:[2,0,1]})&&same(u.witness,side[0]),'同符号置換の導出');
   else need(u.guarantee_kind==='exchanged_witness'&&same(u.proof_ids,['T204','R4-001-MINIMUM'])&&same(u.transformation,{kind:'side_exchange',source_node:ids[0]+':r4-001'})&&same(u.witness,[layer.updates[0].witness[1],layer.updates[0].witness[0]]),'左右交換の導出');
   need(typeof u.reason==='string'&&u.reason.length>0,'更新理由');updates.set(rid,u);
  }
  const cells=parent.cells.map(c=>({...c,stages:updates.has(c.record_id)?[...c.stages,updates.get(c.record_id)]:[...c.stages]})),counts={yes:0,no:0,unknown:0};for(const c of cells)counts[c.stages.at(-1).status]++;
  need(same(counts,{yes:252,no:320,unknown:0})&&same(layer.counts,{...parent.counts,'r4-001':counts}),'572セルの新集計');
  return {cells,counts:{...parent.counts,'r4-001':counts},roots:[...parent.roots,...layer.roots],proof_catalog:{...parent.proof_catalog,'R4-001-WITNESS':'research/r4-001/mathematics.md#r4-001-witness','R4-001-COVERAGE':'research/r4-001/mathematics.md#r4-001-coverage','R4-001-MINIMUM':'research/r4-001/mathematics.md#r4-001-minimum'},provenance:{...parent.provenance,r4_manifest:m},finite_guarantees:guarantees,unmodified_cells:570};
 }
 return {descriptor,validate,box,witness};
})();
if(typeof module!=='undefined')module.exports=R4Boundary;
