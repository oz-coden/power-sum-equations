'use strict';
const R3Contracts=(()=>{
 const need=(v,m)=>{if(!v)throw Error(m);},hash=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x),sha=x=>typeof x==='string'&&/^[a-f0-9]{40}$/.test(x),nat=x=>typeof x==='string'&&/^(0|[1-9][0-9]*)$/.test(x);
 function validateManifest(m){
  need(m?.schema_version==='r3-001-1'&&m.specification?.version==='r3-001-1'&&m.complete===true&&m.stop_reason==='complete_allocated_scope','R3 manifest scope');need(sha(m.implementation_sha)&&hash(m.input_hash)&&Object.values(m.source_hashes).every(hash),'R3 provenance');need(Array.isArray(m.datasets)&&new Set(m.datasets.map(e=>e.id)).size===m.datasets.length,'R3 dataset IDs');
  for(const e of m.datasets){need(/^(power-wide-0[0-7]|signed-wide|saturation-wide)$/.test(e.id)&&e.path===e.id+'.jsonl.gz'&&e.csv===e.id+'.csv.gz','R3 dataset path');need(hash(e.sha256)&&hash(e.csv_sha256)&&['rows','bytes','compressed_bytes'].every(k=>Number.isSafeInteger(e[k])&&e[k]>0)&&Array.isArray(e.fields)&&new Set(e.fields).size===e.fields.length,'R3 dataset descriptor');}
  need(m.total_rows===m.datasets.reduce((n,e)=>n+e.rows,0)&&m.total_rows<=50000,'R3 row allocation');return m;
 }
 function validateRows(m,e,rows){
  need(rows.length===e.rows,'R3 row count');const ids=new Set(),fields=new Set();
  for(const r of rows){
   need(typeof r.record_id==='string'&&!ids.has(r.record_id),'R3 duplicate ID');ids.add(r.record_id);need(r.implementation_sha===m.implementation_sha&&r.input_hash===m.input_hash,'R3 row provenance');need(r.complete===true&&r.scope==='finite_residue_ring'&&r.domain==='residue_ring'&&r.quotient==='ordered'&&r.guarantee_kind==='exact','R3 finite scope');need(['discovery','holdout'].includes(r.block)&&Number.isInteger(r.m)&&r.n===r.m&&Number.isInteger(r.modulus)&&r.modulus>=2&&r.modulus<=1500,'R3 parameters');
   for(const k of Object.keys(r)){need(e.fields.includes(k),'R3 undeclared field');fields.add(k);}
   if(e.id.startsWith('power-wide-')){
    need(r.record_id===`R3P-${r.modulus}-${r.m}`&&r.m>=1&&r.m<=100&&r.modulus>=1001&&r.modulus<=1400,'R3 power cell');need(['residue_count','theory_count','fiber_min','fiber_max','zero_fiber','unit_image_count','nonunit_image_count'].every(k=>nat(r[k])),'R3 exact integers');need(r.residue_count===r.theory_count&&r.difference==='0','R3 formula mismatch');
    need(Array.isArray(r.fiber_histogram)&&r.fiber_histogram.length>0,'R3 fiber histogram');let outputs=0n,inputs=0n;const sizes=[];for(const[a,b]of r.fiber_histogram){need(nat(a)&&nat(b)&&BigInt(a)>0n&&BigInt(b)>0n,'R3 fiber values');outputs+=BigInt(b);inputs+=BigInt(a)*BigInt(b);sizes.push(BigInt(a));}need(outputs===BigInt(r.residue_count)&&inputs===BigInt(r.modulus)&&sizes[0]===BigInt(r.fiber_min)&&sizes.at(-1)===BigInt(r.fiber_max),'R3 fiber partition');need(r.uniform_fibers===(r.fiber_histogram.length===1)&&r.permutation===(Number(r.residue_count)===r.modulus),'R3 fiber semantics');
   }else if(e.id==='signed-wide'){
    need(Number.isInteger(r.p)&&Number.isInteger(r.q)&&r.p>=0&&r.q>=0&&r.k===r.p+r.q&&r.k<=10&&r.record_id===`R3S-${r.modulus}-${r.m}-${r.p}-${r.q}`,'R3 signed cell');need(Array.isArray(r.residues)&&r.residues.every((v,i,a)=>Number.isInteger(v)&&v>=0&&v<r.modulus&&(i===0||a[i-1]<v))&&String(r.residues.length)===r.residue_count&&r.full===(r.residues.length===r.modulus),'R3 signed image');
   }else need(r.record_id===`R3T-${r.modulus}-${r.m}`&&(r.m===0?r.minimum_positive_terms===null:Number.isInteger(r.minimum_positive_terms)&&r.minimum_positive_terms>=1&&r.minimum_positive_terms<r.modulus),'R3 saturation scope');
  }
  need(e.fields.every(k=>fields.has(k)),'R3 field union');return Object.freeze({dataset:e.id,dataset_sha256:e.sha256,rows:e.rows,implementation_sha:m.implementation_sha,input_hash:m.input_hash,schema_version:'r3-001-1',specification_version:'r3-001-1',provenance_contract:'explicit row/manifest equality; separate independent arithmetic report'});
 }
 return {validateManifest,validateRows};
})();
if(typeof module!=='undefined')module.exports=R3Contracts;
