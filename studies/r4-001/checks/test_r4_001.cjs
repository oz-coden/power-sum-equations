'use strict';
const fs=require('fs'),crypto=require('crypto'),assert=require('assert'),R=require('../analysis/r4-001-contracts.js');
const j=p=>JSON.parse(fs.readFileSync(p));const m=j('datasets/r4-001/manifest.json'),l=j('datasets/r4-001/boundary-overlay.json'),f=j('datasets/r4-001/finite-verification.json'),p=j('datasets/phase-4/boundary-guarantees.json');
const parent={cells:p.cells,roots:p.roots,counts:p.stage_counts,proof_catalog:p.proof_catalog,provenance:{layer_sha256:crypto.createHash('sha256').update(fs.readFileSync('datasets/phase-4/boundary-guarantees.json')).digest('hex')}};
const clone=x=>JSON.parse(JSON.stringify(x));let groups=0;const test=(name,fn)=>{fn();groups++;};
test('all 572 effective Subjects; 570 unchanged',()=>{const r=R.validate(m,l,f,f.solutions,parent);assert.deepStrictEqual(r.counts['r4-001'],{yes:252,no:320,unknown:0});assert.strictEqual(r.cells.filter(c=>c.stages.length===3).length,570);assert.strictEqual(r.cells.filter(c=>c.stages.length===4).length,2);});
test('old graph objects and bytes not mutated',()=>{const before=JSON.stringify(parent);R.validate(m,l,f,f.solutions,parent);assert.strictEqual(JSON.stringify(parent),before);});
test('unrestricted full-box oracle',()=>{assert.strictEqual(R.box(33).length,0);assert.strictEqual(R.box(34).length,6);for(const h of [true,-1,35,34.1,'34'])assert.throws(()=>R.box(h));});
const changes={
 'negative witness':l=>l.updates[0].witness[1][0]='-14',
 'numeric witness':l=>l.updates[0].witness[0][0]=34,
 'boolean subject':l=>l.updates[0].subject.equation.p=true,
 'wrong degree':l=>l.updates[0].subject.equation.n=4,
 'positive domain':l=>l.updates[0].subject.domain='positive',
 'primitive Subject restriction':l=>l.updates[0].subject.filters.primitive=true,
 'finite Subject instead of global':l=>l.updates[0].subject.height='34',
 'wrong constant':l=>l.updates[0].subject.equation.c='-4',
 'wrong parent':l=>l.updates[0].parent_id='missing',
 'missing update':l=>l.updates.pop(),
 'duplicate update':l=>l.updates[1]=clone(l.updates[0]),
 'unrelated target':l=>l.updates[1].record_id='P4-finite-boundaries-000000',
 'unknown proof':l=>l.updates[0].proof_ids=['T999'],
 'wrong permutation':l=>l.updates[0].transformation.negative_indices=[0,1,2],
 'wrong swap':l=>l.updates[1].transformation.source_node='R4-001:provided',
 'global exact six':l=>l.updates[0].global_count.upper='6',
 'false minimum':l=>l.updates[0].minimum_height='33',
 'bad finite scope':l=>l.updates[0].finite_counts.H33='1',
 'missing finite root':l=>l.roots.pop(),
 'mutated supplied root':l=>l.roots[0].witness=[['34'],['14','23','29']],
 'wrong node count':l=>l.history.total_history_nodes=2288,
 'wrong tally':l=>l.counts['r4-001'].yes=250,
 'boolean zero':l=>l.counts['r4-001'].unknown=false,
 'preview rejected':l=>l.preview=true};
for(const[name,change]of Object.entries(changes))test(name,()=>{const bad=clone(l);change(bad);assert.throws(()=>R.validate(m,bad,f,f.solutions,parent));});
test('missing finite ordering',()=>{const bad=clone(f);bad.solutions.ordered_solutions.pop();assert.throws(()=>R.validate(m,l,bad,bad.solutions,parent));});
test('finite scalar height must match Subject',()=>{const bad=clone(f);bad.solutions.height='33';assert.throws(()=>R.validate(m,l,bad,bad.solutions,parent));});
test('forged minimum in finite result',()=>{const bad=clone(f);bad.guarantees.global_minimum_height='33';assert.throws(()=>R.validate(m,l,bad,bad.solutions,parent));});
test('manifest path traversal',()=>{const bad=clone(m);bad.artifacts.finite.path='../other';assert.throws(()=>R.descriptor(bad));});
console.log(JSON.stringify({status:'PASS',groups,semantic_mutations:Object.keys(changes).length+3,scope:'R4 supplementary contracts; prior JS61 unchanged'}));
