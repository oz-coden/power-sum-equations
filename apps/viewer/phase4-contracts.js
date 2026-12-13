'use strict';
// Phase 4 datasets have a distinct manifest contract. Phase 3 remains unchanged.
const Observatory4=(()=>{
 const required=(ok,msg)=>{if(!ok)throw Error(msg);};
 const object=x=>x&&typeof x==='object'&&!Array.isArray(x);
 const digest=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x);
 const sha=x=>typeof x==='string'&&/^[a-f0-9]{40}$/.test(x);
 const allowed=id=>/^power-images-[0-9]{2}$/.test(id)||/^constant-images-m[2-8]$/.test(id)||['signed-reach','saturation','constant-families','constant-window','finite-boundaries','cost-validation','inverse-validation','easy-controls'].includes(id);
 function entry(e,pool=false){
  required(object(e)&&typeof e.id==='string'&&(pool?/^power-image-pool-[0-9]{2}$/.test(e.id):allowed(e.id)),'未知のPhase 4 dataset');
  required(e.path===e.id+'.jsonl.gz'&&e.csv===e.id+'.csv.gz','Phase 4 path不一致');
  required(digest(e.sha256)&&['rows','bytes','compressed_bytes'].every(k=>Number.isSafeInteger(e[k])&&e[k]>0),'Phase 4 hash/size');
  required(Array.isArray(e.fields)&&new Set(e.fields).size===e.fields.length&&['record_id','implementation_sha','input_hash'].every(k=>e.fields.includes(k)),'Phase 4 fields');
  if(e.id.startsWith('power-images-'))required(object(e.image_pool),'剰余image pool必須');
  if(e.image_pool)entry(e.image_pool,true);
 }
 function validateManifest(m){
  required(object(m)&&m.schema_version==='4'&&m.specification?.version==='4'&&m.complete===true&&m.stop_reason==='complete','Phase 4 manifest/version/completion');
  required(sha(m.implementation_sha)&&digest(m.input_hash)&&object(m.source_hashes)&&Object.values(m.source_hashes).every(digest),'Phase 4 source provenance');
  required(Array.isArray(m.datasets)&&m.datasets.length>0&&new Set(m.datasets.map(e=>e.id)).size===m.datasets.length,'Phase 4 dataset list');
  m.datasets.forEach(e=>entry(e));required(m.total_rows===m.datasets.reduce((n,e)=>n+e.rows,0),'Phase 4総行数');return m;
 }
 function validateRows(m,e,rows){
  required(rows.length===e.rows,'Phase 4行数');const ids=new Set(),union=new Set();
  for(const r of rows){
   required(object(r)&&typeof r.record_id==='string'&&/^P4(?:R)?-/.test(r.record_id)&&!ids.has(r.record_id),'Phase 4 record ID');ids.add(r.record_id);
   required(r.implementation_sha===m.implementation_sha&&r.input_hash===m.input_hash,'Phase 4行の来歴不一致');
   for(const k of Object.keys(r)){required(e.fields.includes(k),'Phase 4未宣言field');union.add(k);}
   if(e.id.startsWith('power-images-')){
    required(Number.isInteger(r.m)&&r.n===r.m&&r.m>=0&&r.m<=200&&Number.isInteger(r.modulus)&&r.modulus>=2&&r.modulus<=10000,'剰余専用範囲');
    required(r.record_id===`P4R-${r.modulus}-${r.m}`&&r.experiment_id==='power-image-census'&&r.complete===true,'剰余cell束縛');
   }else{
    const family=e.id.startsWith('constant-images-')?'constant-images':e.id;
    required(r.experiment_id===family&&new RegExp('^P4-'+family+'-[0-9]{6}$').test(r.record_id),'Phase 4 family/ID束縛');
    required(typeof r.complete==='boolean'&&['exact','lower_bound'].includes(r.guarantee_kind),'Phase 4保証種別');
    required(r.scope==='finite'&&r.domain===(['signed-reach','saturation'].includes(e.id)?'residue_ring':'nonnegative'),'Phase 4定義域・範囲');
    if(e.id.startsWith('constant-images-'))required(e.id==='constant-images-m'+r.n&&typeof r.c==='string'&&typeof r.count==='string','定数像degree/value束縛');
    if(e.id==='inverse-validation')required(r.guarantee_kind===(r.complete?'exact':'lower_bound'),'未完了計数をexactとしない');
   }
  }
  required(e.fields.every(k=>union.has(k)),'Phase 4 field union');
  return Object.freeze({dataset:e.id,dataset_sha256:e.sha256,rows:e.rows,implementation_sha:m.implementation_sha,input_hash:m.input_hash,schema_version:'4',specification_version:'4',provenance_contract:'explicit row/manifest equality'});
 }
 return {validateManifest,validateRows};
})();
if(typeof module!=='undefined')module.exports=Observatory4;
