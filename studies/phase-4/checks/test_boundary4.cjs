'use strict';
const assert=require('node:assert/strict'),fs=require('fs'),zlib=require('zlib'),B=require('../analysis/boundary-contracts.js');
const D=require('node:path').resolve(__dirname,'..')+'/datasets/phase-4/';
const read=p=>JSON.parse(fs.readFileSync(p));
const base={d:read(D+'boundary-guarantees-manifest.json'),l:read(D+'boundary-guarantees.json'),m:read(D+'manifest.json'),rows:zlib.gunzipSync(fs.readFileSync(D+'finite-boundaries.jsonl.gz')).toString().trim().split('\n').map(JSON.parse),ref:read(D+'boundary-refinement.json'),final:read(D+'boundary-final-assessment.json'),follow:JSON.parse(zlib.gunzipSync(fs.readFileSync(D+'../../verification/evidence/phase4/boundary-followup.json.gz')))};
function validate(x){return B.validate(x.d,x.l,x.m,x.rows,x.ref,x.final,x.follow);}
const tests=[];function test(name,fn){fn();tests.push(name);}
const cell=(x,rid)=>x.l.cells.find(c=>c.record_id===rid);
const literature=x=>x.final.cells.find(c=>c.n===3&&c.p===1&&c.q===2&&c.c==='3');
const mutations=[
 ['original manifest SHA',x=>x.m.implementation_sha='f'.repeat(40)],
 ['original input hash',x=>x.m.input_hash='f'.repeat(64)],
 ['negative witness',x=>literature(x).witness=[['1'],['-1','-1']]],
 ['term count',x=>literature(x).witness=[[],['0']]],
 ['numeric witness',x=>literature(x).witness=[[1],['0','0']]],
 ['fraction witness',x=>literature(x).witness=[['1.0'],['0','0']]],
 ['boolean witness',x=>literature(x).witness=[[true],['0','0']]],
 ['witness from another Subject',x=>literature(x).witness=[['7'],['5','6']]],
 ['wrong degree',x=>literature(x).n=2],
 ['wrong constant',x=>literature(x).c='4'],
 ['unknown record ID',x=>literature(x).record_id='P4-finite-boundaries-999999'],
 ['parent hash mismatch',x=>x.final.parent_sha256='f'.repeat(64)],
 ['final status mismatch',x=>literature(x).updated_global_existence='unknown'],
 ['same-size duplicate Subject',x=>{Object.assign(x.rows[1],{n:x.rows[0].n,m:x.rows[0].m,p:x.rows[0].p,q:x.rows[0].q,k:x.rows[0].k,c:x.rows[0].c});}],
 ['out of scope Subject',x=>x.rows[0].p=4],
 ['unknown proof ID',x=>literature(x).proof_ids=['T999']],
 ['misapplied known proof',x=>literature(x).proof_ids=['T215']],
 ['illegal established-state transition',x=>cell(x,'P4-finite-boundaries-000060').stages[2].status='unknown'],
 ['wrong history parent',x=>cell(x,'P4-finite-boundaries-000060').stages[1].parent_id='other'],
 ['missing initial witness',x=>cell(x,'P4-finite-boundaries-000060').stages[0].witness=null],
 ['initial witness over H5',x=>cell(x,'P4-finite-boundaries-000060').stages[0].witness=[['6'],['6']]],
 ['initial witness signed decimal',x=>cell(x,'P4-finite-boundaries-000060').stages[0].witness=[['+0'],['0']]],
 ['initial witness exponent',x=>cell(x,'P4-finite-boundaries-000060').stages[0].witness=[['0e0'],['0']]],
 ['missing middle stage',x=>cell(x,'P4-finite-boundaries-000217').stages.splice(1,1)],
 ['missing finite miss',x=>cell(x,'P4-finite-boundaries-000217').stages[1].finite_search=null],
 ['finite miss means global absence',x=>cell(x,'P4-finite-boundaries-000217').stages[1].status='no'],
 ['duplicate layer cell',x=>x.l.cells[1]=structuredClone(x.l.cells[0])],
 ['incomplete original data',x=>x.rows.pop()],
 ['incomplete layer',x=>x.l.cells.pop()],
 ['partial finite search',x=>x.follow.results[0].complete=false],
 ['unknown root',x=>cell(x,'P4-finite-boundaries-000217').stages[2].transformation.source_node='missing'],
 ['incorrect transformation',x=>cell(x,'P4-finite-boundaries-000220').stages[2].transformation.append_negative=['1']],
 ['wrong source revision',x=>x.l.implementation_sha='f'.repeat(40)],
 ['wrong guarantee input hash',x=>x.l.input_hash='f'.repeat(64)],
 ['unrecognised provenance path',x=>x.d.inputs.refinement.path='../outside.json'],
 ['unknown stage',x=>cell(x,'P4-finite-boundaries-000217').stages[1].stage='future'],
 ['wrong filter contract',x=>cell(x,'P4-finite-boundaries-000060').subject.filters.nonzero=true],
 ['wrong ordered contract',x=>cell(x,'P4-finite-boundaries-000060').subject.quotient='side'],
];
test('complete 572-cell graph, 242 finite witnesses and 250 final witnesses',()=>{const out=validate(base);assert.deepEqual(out.counts.final,{yes:250,no:320,unknown:2});assert.equal(out.cells.filter(c=>c.stages[0].witness).length,242);assert.equal(out.cells.filter(c=>c.stages[2].witness).length,250);});
for(const [name,mutate]of mutations)test(name,()=>{const x=structuredClone(base);mutate(x);assert.throws(()=>validate(x),name);});
test('witness arithmetic uses actual Subject degree and finite height only when requested',()=>{
 B.witness([['2'],['1']],B.subject({n:4,p:1,q:1,c:'15'}));assert.throws(()=>B.witness([['2'],['1']],B.subject({n:3,p:1,q:1,c:'15'})));
 const huge=[['569936821221962380720'],['569936821113563493509','472715493453327032']];B.witness(huge,B.subject({n:3,p:1,q:2,c:'3'}));assert.throws(()=>B.witness(huge,B.subject({n:3,p:1,q:2,c:'3'}),'5'));
});
console.log(JSON.stringify({status:'PASS',groups:tests.length,rejected_mutations:mutations.length,tests}));
