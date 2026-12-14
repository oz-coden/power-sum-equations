const assert=require('node:assert/strict'),M=require('../analysis/r3-004-math.js');let groups=0;function test(fn){fn();groups++;}
test(()=>{const x=M.model(37);assert.equal(x.T,6);assert.equal(x.E,4);assert.equal(x.easy,3);assert.deepEqual(x.frontier,[6,4,2,2,1,1,0]);});
test(()=>{const x=M.model(127);assert.equal(x.T,12);assert.equal(x.E,8);assert.equal(x.easy,6);});
test(()=>assert.throws(()=>M.model(997)));
test(()=>assert.throws(()=>M.model('37')));
test(()=>assert.throws(()=>M.model(true)));
test(()=>assert.throws(()=>M.calculate({},2,2)));
for(const P of [37,127])test(()=>{const m=M.model(P);for(let p=0;p<=m.T;p++)for(let q=0;q<=m.T;q++){const a=M.calculate(m,p,q);assert.equal(a.points.length,1+3*(p+q)*(p+q+1)/2+3*p*q);assert.equal(a.full,p+2*q>=m.T&&2*p+q>=m.T);}});
test(()=>assert.equal(M.calculate(M.model(37),0,0).points.length,1));
for(const bad of [-1,1.5,true,'2',Infinity,100])test(()=>assert.throws(()=>M.calculate(M.model(37),bad,2)));
test(()=>{const x=M.model(37),v=M.view(x,2,2);assert.equal(M.restore(JSON.parse(JSON.stringify(v))).p,2);});
for(const [key,value] of [['family_id','R34F-127-42'],['input_hash','0'.repeat(64)],['generation_sha','0'.repeat(40)],['p',true],['extra',1],['version','future']])test(()=>{const v=M.view(M.model(37),2,2);v[key]=value;assert.throws(()=>M.restore(v));});
test(()=>assert.ok(Object.isFrozen(M.model(37).R)));
test(()=>assert.ok(Object.isFrozen(M.calculate(M.model(37),2,2).points[0].positive)));
console.log(JSON.stringify({status:'PASS',groups,scope:'two bounded live examples; not bulk dataset verification or general proof'}));
