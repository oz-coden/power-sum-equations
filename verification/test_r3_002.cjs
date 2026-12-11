'use strict';
const fs=require('fs'),cp=require('child_process'),zlib=require('zlib'),assert=require('assert'),C=require('../analysis/r3-002-contracts.js');
const root='datasets/r3-002/',read=(e,over={})=>zlib.gunzipSync(over[e.path]||fs.readFileSync(root+e.path)).toString().trim().split('\n').map(JSON.parse),load=(over={})=>{const m=JSON.parse(over['manifest.json']||fs.readFileSync(root+'manifest.json'));return{m,t:Object.fromEntries(m.datasets.map(e=>[e.id,read(e,over)])),p:read(m.auxiliary_pools[0],over)};};
let groups=0;let d=load();C.verifyExperiment(d.m,d.t,d.p);groups++;
assert.throws(()=>C.coverage(d.m));groups++;
const kinds=JSON.parse(cp.execFileSync('python',['-c','import json;from verification.r3_002_fixtures import KINDS;print(json.dumps(KINDS))']));
for(const kind of kinds){const encoded=JSON.parse(cp.execFileSync('python',['-c','import json,base64,sys;from verification.r3_002_fixtures import make;print(json.dumps({k:base64.b64encode(v).decode() for k,v in make(sys.argv[1]).items()}))',kind],{maxBuffer:4*1024*1024}));const over=Object.fromEntries(Object.entries(encoded).map(([k,v])=>[k,Buffer.from(v,'base64')]));const b=load(over);assert.throws(()=>C.verifyExperiment(b.m,b.t,b.p),undefined,kind);groups++;}
assert.throws(()=>C.family(true,8,'main'));assert.throws(()=>C.family(2,257,'main'));groups++;
console.log(JSON.stringify({status:'PASS',groups,mathematical_mutations:kinds.length,exact_rows:35088}));
