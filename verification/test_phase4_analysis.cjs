'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),zlib=require('node:zlib'),crypto=require('node:crypto');
const C=require('../analysis/contracts.js'),P=require('../analysis/phase4-contracts.js');
const root=require('node:path').resolve(__dirname,'..')+'/datasets/phase-4/',m=JSON.parse(fs.readFileSync(root+'manifest.json'));
const load=e=>zlib.gunzipSync(fs.readFileSync(root+e.path)).toString().trim().split('\n').map(JSON.parse);
const tests=[];function test(name,f){f();tests.push(name);}
test('All Phase 4 summaries validate with bound provenance',()=>{P.validateManifest(m);let total=0;for(const e of m.datasets){const r=load(e);P.validateRows(m,e,r);total+=r.length;}assert.equal(total,m.total_rows);});
test('Malformed paths, family, pools and incomplete exact claims rejected',()=>{
 for(const mutate of [x=>x.datasets[0].path='../bad',x=>delete x.datasets[0].image_pool,x=>x.total_rows++,x=>x.input_hash='bad']){const x=structuredClone(m);mutate(x);assert.throws(()=>P.validateManifest(x));}
 for(const id of ['power-images-00','constant-images-m2','inverse-validation']){const e=m.datasets.find(x=>x.id===id),original=load(e);
  for(const mutate of [r=>r.experiment_id='other',r=>r.implementation_sha='f'.repeat(40),r=>r.record_id='P4-other-000000']){const rows=structuredClone(original);mutate(rows[0]);assert.throws(()=>P.validateRows(m,e,rows));}}
 const e=m.datasets.find(e=>e.id==='inverse-validation'),rows=load(e),r=rows.find(x=>!x.complete);assert(r);r.guarantee_kind='exact';assert.throws(()=>P.validateRows(m,e,rows));
});
test('Full-population frequency remains exact beyond display limit',()=>{
 const e=m.datasets.find(e=>e.id==='power-images-00'),r=load(e),result=C.plotData(r,{chart:'histogram',x:'residue_count',y:'missing',series:'',log:false});
 assert.equal(result.aggregatedRows,r.length);const oracle=new Map();for(const a of r)oracle.set(a.residue_count,(oracle.get(a.residue_count)||0)+1);
 for(const g of result.groups)assert.equal(g.frequency,oracle.get(g.x));assert.equal(result.groups.reduce((a,g)=>a+g.frequency,0),r.length);
 const selected=r.filter(r=>[2,3,4,6,12,24,32,64].includes(r.n)),heat=C.plotData(selected,{chart:'heatmap',x:'n',y:'modulus',z:'residue_count',series:'',log:false});
 assert.equal(heat.truncated,0);assert.equal(heat.data.length,selected.length);
});
test('High-degree exact c ordering and export representation',()=>{
 const e=m.datasets.find(e=>e.id==='inverse-validation'),r=load(e).filter(x=>x.n===64);assert(r.every(x=>typeof x.c==='string'&&(BigInt(x.c)>2n**53n||BigInt(x.c)<-(2n**53n))));
 const sorted=[...r].sort((a,b)=>C.compareNumeric(a.c,b.c));for(let i=1;i<sorted.length;i++)assert(BigInt(sorted[i-1].c)<=BigInt(sorted[i].c));assert.deepEqual(JSON.parse(JSON.stringify(r)),r);
});
test('Legacy comparator and underflow contracts remain separate from residues',()=>{assert(C.compareNumeric('1e-400','0')>0);assert.equal(C.compareNumeric('9007199254740993','9007199254740992'),1);assert.equal(C.decimal(false),null);});
console.log(JSON.stringify({status:'PASS',groups:tests.length,tests}));
