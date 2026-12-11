'use strict';
// Keep the audited common renderer byte-identical. Adapt only the R3 data root,
// pre-publication verification barrier, and already-verified exact profile lookup.
(async()=>{try{
 const response=await fetch('app.js');if(!response.ok)throw Error('Observatory renderer unavailable');const bytes=new Uint8Array(await response.arrayBuffer()),hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(v=>v.toString(16).padStart(2,'0')).join('');if(hash!=='49010672fe5bf05f6453f6ec0c9e48dc4b76a5a0040c9058b0b9fbb82aa8ae36')throw Error('Audited renderer digest changed');
 let text=new TextDecoder('utf-8',{fatal:true}).decode(bytes);
 function replaceOnce(before,after){if(text.split(before).length!==2)throw Error('Renderer adaptation boundary changed');text=text.replace(before,after);}
 const config=text.split('\n').find(line=>line.startsWith('const PHASE4='));replaceOnce(config,"const PHASE4=true, DATA_ROOT='../datasets/r3-001/', DataContract=R3Contracts;");
 replaceOnce("if(!chosen)throw Error('未知のデータセット');","if(!chosen)throw Error('未知のデータセット'); await DataContract.prepare(manifest,DATA_ROOT); if(ticket!==loadVersion)return;");
 const profile=text.split('\n').find(line=>line.startsWith(' if(PHASE4&&chosen.image_pool&&r.image_id)try{'));
 replaceOnce(profile," if(r.image_id){try{const resolved=DataContract.exactProfile(manifest,r);if(snapshot===bound&&selected===r)$('detail').textContent=JSON.stringify({record:r,exact_image_and_fibers:resolved},null,2);}catch(error){clearDataset('正確profile検証失敗');$('error').textContent=error.message;}}");
 replaceOnce("snapshot=null;entry=null;rows=[];filtered=[];selected=null;viewValid=false;exportsEnabled(false);","window.r3Validation=null;snapshot=null;entry=null;rows=[];filtered=[];selected=null;viewValid=false;exportsEnabled(false);");
 replaceOnce("entry=snapshot.entry;rows=snapshot.rows;","entry=snapshot.entry;rows=snapshot.rows;window.r3Validation=DataContract.coverage(manifest);");
 replaceOnce("verification:'human observation; no truth or independence claim'","verification:'human observation; no truth or independence claim',experiment_validation:DataContract.coverage(manifest)");
 replaceOnce("$('revision').textContent=provenance.implementation_sha.slice(0,10);","$('description').textContent+=' 全10表・48,040 Subject・55 profileの被覆を確認。符号120 familyと55 profileは再計算、他のべき行は構造検査と保存独立算術に依存。';$('revision').textContent=provenance.implementation_sha.slice(0,10);");
 const script=document.createElement('script');script.textContent=text;document.body.append(script);document.querySelector('.eyebrow').textContent='CONTINUING RESEARCH / R3-001';
}catch(e){document.getElementById('error').textContent=e.message;for(const b of document.querySelectorAll('button'))b.disabled=true;}})();
