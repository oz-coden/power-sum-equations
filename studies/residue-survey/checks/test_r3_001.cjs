'use strict';
const fs=require('fs'),zlib=require('zlib'),assert=require('assert'),C=require('../analysis/r3-001-contracts.js');
const base='datasets/r3-001/',m=JSON.parse(fs.readFileSync(base+'manifest.json')),tables=new Map();let groups=0;
const test=(name,fn)=>{fn();groups++;},clone=x=>JSON.parse(JSON.stringify(x));
test('bounded manifest and all rows',()=>{C.validateManifest(m);for(const e of m.datasets){const rows=zlib.gunzipSync(fs.readFileSync(base+e.path)).toString().trim().split('\n').map(JSON.parse);C.validateRows(m,e,rows);tables.set(e.id,rows);}});
const power=m.datasets[0],rows=tables.get(power.id),signed=m.datasets.find(e=>e.id==='signed-wide'),srows=tables.get('signed-wide');
for(const[name,mutate]of Object.entries({
 'height-independent exact counts':r=>r.residue_count='9999',
 'wrong histogram mass':r=>r.fiber_histogram[0][1]='9999',
 'false uniformity':r=>r.uniform_fibers=!r.uniform_fibers,
 'row provenance':r=>r.implementation_sha='0'.repeat(40),
 'boolean degree':r=>r.m=true,
 'wrong block':r=>r.block='unobserved',
 'wrong finite scope':r=>r.scope='global',
 'wrong record identity':r=>r.record_id='R3P-1001-999',
})){test(name,()=>{const bad=clone(rows);mutate(bad[0]);assert.throws(()=>C.validateRows(m,power,bad));});}
test('missing signed residue',()=>{const bad=clone(srows);bad[0].residues=[];assert.throws(()=>C.validateRows(m,signed,bad));});
test('manifest path traversal',()=>{const bad=clone(m);bad.datasets[0].path='../elsewhere';assert.throws(()=>C.validateManifest(bad));});
test('duplicate dataset identities',()=>{const bad=clone(m);bad.datasets.push(bad.datasets[0]);assert.throws(()=>C.validateManifest(bad));});
console.log(JSON.stringify({status:'PASS',groups,rows:m.total_rows,semantic_mutations:groups-1}));
