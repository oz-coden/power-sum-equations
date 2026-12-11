'use strict';
// Reuse the audited renderer/exporter. Only its data-root/contract configuration
// is substituted, after checking the complete original source digest.
(async()=>{try{
 const response=await fetch('app.js');if(!response.ok)throw Error('Observatory renderer unavailable');const bytes=new Uint8Array(await response.arrayBuffer()),hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(v=>v.toString(16).padStart(2,'0')).join('');if(hash!=='49010672fe5bf05f6453f6ec0c9e48dc4b76a5a0040c9058b0b9fbb82aa8ae36')throw Error('Audited renderer digest changed');
 const lines=new TextDecoder('utf-8',{fatal:true}).decode(bytes).split('\n'),positions=lines.map((v,i)=>v.startsWith('const PHASE4=')?i:-1).filter(i=>i>=0);if(positions.length!==1)throw Error('Renderer configuration boundary changed');lines[positions[0]]="const PHASE4=true, DATA_ROOT='../datasets/r3-001/', DataContract=R3Contracts;";
 const script=document.createElement('script');script.textContent=lines.join('\n');document.body.append(script);document.querySelector('.eyebrow').textContent='CONTINUING RESEARCH / R3-001';
}catch(e){document.getElementById('error').textContent=e.message;for(const b of document.querySelectorAll('button'))b.disabled=true;}})();
