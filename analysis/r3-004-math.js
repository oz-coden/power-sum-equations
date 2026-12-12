/* Bounded, independently recomputed examples; no dataset snapshot is imported. */
(function(root){'use strict';
const SHA='1f69708f6406769a4436f4a8737f5c9777807af7',INPUT='fa6bc27d5137cc1bfc08648a64fc0c9c883a4128bc36e81fa42fc820873408c7';
const tokens=new WeakMap(),cache=new Map();
function integer(x,lo,hi){if(typeof x!=='number'||!Number.isSafeInteger(x)||x<lo||x>hi)throw Error('整数入力が範囲外');return x;}
function canon(v){if(Array.isArray(v))return '['+v.map(canon).join(',')+']';if(v&&typeof v==='object')return '{'+Object.keys(v).sort().map(k=>JSON.stringify(k)+':'+canon(v[k])).join(',')+'}';return JSON.stringify(v);}
function equal(A,B){return A.size===B.size&&[...A].every(x=>B.has(x));}
function mod(x,M){return ((x%M)+M)%M;}
function power(x,m,P){let y=1;for(let i=0;i<m;i++)y=y*x%P;return y;}
function model(P){
 if(P!==37&&P!==127)throw Error('例は法37・127だけ');if(cache.has(P))return cache.get(P);
 const m=(P-1)/3,R=new Set(Array.from({length:P},(_,x)=>power(x,m,P)));let a,b;
 for(let x=2;x*x<=P;x++)for(let y=1;y<x;y++)if(x*x+x*y+y*y===P){a=x;b=y;}
 if(!a||!b)throw Error('norm表示');let z=0;while(z<P&&b*z%P!==a)z++;
 if(z>=P||!equal(R,new Set([0,1,z,z*z%P]))||mod(z*z+z+1,P)!==0)throw Error('正確像');
 const rows=[[new Set([0])]],pure=[new Set([0])];let T=null,E=null,U=null,easy=null;
 for(let k=1;k<P;k++){
  const row=[];
  for(let p=0;p<=k;p++){const S=new Set(),previous=p?rows[k-1][p-1]:rows[k-1][0];for(const x of previous)for(const r of R)S.add(mod(x+(p?r:-r),P));row.push(S);}
  rows.push(row);pure.push(row[k]);if(T===null&&row[k].size===P)T=k;if(E===null&&row.some(s=>s.size===P))E=k;
  if(easy===null&&new Set(row.flatMap(s=>[...s])).size===P)easy=k;
  if(row.every(s=>s.size===P)){U=k;break;}
 }
 if(U===null)throw Error('有限上限');const frontier=[];
 for(let p=0;p<=T;p++){let q=0;while(q<=U-p&&rows[p+q][p].size!==P)q++;frontier.push(q);}
 const prediction=frontier.map((_,p)=>Math.max(0,T-2*p,Math.ceil((T-p)/2)));
 if(T!==a+b-1||easy!==Math.floor((2*a+b)/3)||E!==Math.ceil(2*T/3)||U!==T||canon(frontier)!==canon(prediction))throw Error('直接計算と理論値の不一致');
 const result=Object.freeze({P,m,a,b,z,R:Object.freeze([...R].sort((a,b)=>a-b)),T,E,U,easy,frontier:Object.freeze(frontier),family_id:`R34F-${P}-${m}`});tokens.set(result,{pure});cache.set(P,result);return result;
}
function coefficients(u,v,p,q){const d=[u,v,0].sort((a,b)=>a-b),A=d[2]-d[1],B=d[1]-d[0];const t=A<=p&&B<=q?-d[1]:A>p?p-d[2]:-d[0]-q;const c=[u+t,v+t,t],positive=c.map(x=>Math.max(0,x)),negative=c.map(x=>Math.max(0,-x));if(positive.reduce((a,b)=>a+b,0)>p||negative.reduce((a,b)=>a+b,0)>q)throw Error('整数分解');return {positive,negative};}
function calculate(M,p,q){
 if(!tokens.has(M))throw Error('未検証モデル');integer(p,0,M.T);integer(q,0,M.T);const points=[],image=new Set(),k=p+q;
 for(let u=-k;u<=k;u++)for(let v=-k;v<=k;v++){
  const hp=Math.max(u+v,u-2*v,v-2*u),hm=Math.max(-u-v,2*v-u,2*u-v);
  if(hp<=p+2*q&&hm<=2*p+q){const residue=mod(u+v*M.z,M.P),c=coefficients(u,v,p,q);points.push({u,v,residue,...c});image.add(residue);}
 }
 const direct=new Set();for(const x of tokens.get(M).pure[p])for(const y of tokens.get(M).pure[q])direct.add(mod(x-y,M.P));if(!equal(image,direct))throw Error('整数点の像と独立剰余計算が不一致');
 if(points.length!==1+3*k*(k+1)/2+3*p*q)throw Error('整数点数');
 for(const pt of points){Object.freeze(pt.positive);Object.freeze(pt.negative);Object.freeze(pt);}return Object.freeze({points:Object.freeze(points),reachable:Object.freeze([...image].sort((a,b)=>a-b)),full:image.size===M.P,domain:'live bounded residue example',verified:true});
}
function view(M,p,q){calculate(M,p,q);return {version:'r3-004-gallery-1',P:M.P,m:M.m,p,q,family_id:M.family_id,generation_sha:SHA,input_hash:INPUT,origin:'independent bounded recomputation; full saved dataset checked separately by CLI'};}
function restore(v){if(!v||typeof v!=='object'||Array.isArray(v))throw Error('観察条件');const M=model(v.P);integer(v.p,0,M.T);integer(v.q,0,M.T);if(canon(v)!==canon(view(M,v.p,v.q)))throw Error('Subject・来歴・型が一致しない');return {M,p:v.p,q:v.q};}
root.R34Math={model,calculate,view,restore,canon};if(typeof module!=='undefined')module.exports=root.R34Math;
})(typeof window!=='undefined'?window:globalThis);
