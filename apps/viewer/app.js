'use strict';
// Exact records retain their source representation. Decimal ordering and
// integer filters are separate from approximate plotting coordinates.
const PHASE4=new URLSearchParams(location.search).get('phase')==='4', DATA_ROOT='../datasets/phase-'+(PHASE4?'4':'3')+'/', DataContract=PHASE4?Observatory4:Observatory;
if(PHASE4)document.querySelector('.eyebrow').textContent='GENERALIZED POWER-SUM EQUATIONS / PHASE 4';
const poolCache=new Map();
const $=id=>document.getElementById(id), fields=['n','m','p','q','k','H','modulus','modulus_kind','block','domain','quotient','guarantee_kind','task','algorithm'];
const palette=['#147768','#ba7347','#668734','#766c9c','#c25162','#397c9a','#9c8b48'];
let manifest,entry,snapshot=null,viewValid=false,rows=[],filtered=[],page=0,descending=false,selected=null,restoring=false,loadVersion=0;
const {text:str,compare,compareNumeric}=Observatory;
function node(tag,attrs={},txt=''){const e=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const[k,v]of Object.entries(attrs))e.setAttribute(k,v);e.textContent=txt;return e;}
function option(select,value,label=value){const e=document.createElement('option');e.value=value;e.textContent=label;select.append(e);}
function download(name,content,type){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([content],{type}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);}
function state(){return{version:'3',dataset:snapshot?.entry.id,provenance:snapshot?.provenance,filters:Object.fromEntries([...document.querySelectorAll('[data-filter]')].map(e=>[e.dataset.filter,e.value])),query:$('query').value,cmin:$('cmin').value,cmax:$('cmax').value,chart:$('chart').value,x:$('x').value,y:$('y').value,z:$('z').value,series:$('series').value,scale:$('scale').value,sort:$('sort').value,descending,selected_record_id:selected?.record_id??null};}
function persist(){if(!restoring&&snapshot&&viewValid)history.replaceState(null,'','#'+encodeURIComponent(JSON.stringify(state())));}
async function viewDetail(r){selected=r;const bound=snapshot,chosen=entry;$('detail').textContent=JSON.stringify(r,null,2);$('raw-link').href=DATA_ROOT+entry.path;$('raw-link').textContent=entry.path+' / '+r.record_id;persist();
 if(PHASE4&&chosen.image_pool&&r.image_id)try{const e=chosen.image_pool;let pool=poolCache.get(e.sha256);if(!pool){const response=await fetch(DATA_ROOT+e.path);if(!response.ok)throw Error('image pool取得失敗');const bytes=new Uint8Array(await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());if(bytes.length!==e.bytes||await sha256(bytes)!==e.sha256)throw Error('image pool hash不一致');pool=new Map(new TextDecoder().decode(bytes).trim().split('\n').map(line=>{const v=JSON.parse(line);return[v.record_id,v];}));if(pool.size!==e.rows)throw Error('pool件数');poolCache.clear();poolCache.set(e.sha256,pool);}const resolved=pool.get(r.image_id);if(!resolved||resolved.modulus!==r.modulus||resolved.input_hash!==bound.provenance.input_hash||resolved.implementation_sha!==bound.provenance.implementation_sha)throw Error('image pool束縛');if(snapshot===bound&&selected===r)$('detail').textContent=JSON.stringify({record:r,exact_image_and_fibers:resolved},null,2);}catch(error){if(snapshot===bound&&selected===r)$('detail').textContent=JSON.stringify(r,null,2)+'\n画像poolを検証できない: '+error.message;}
}
function syncDirection(){$('direction').textContent=descending?'降順 ↑':'昇順 ↓';}
function exportsEnabled(enabled){for(const id of ['export','json-export','save-view'])$(id).disabled=!enabled;}
function apply(){
 viewValid=false;exportsEnabled(false);syncDirection();if(!snapshot)return;
 try{
  // A changed filter clears a no-longer-visible selection rather than rejecting it.
  const view=Observatory.validateView({...state(),selected_record_id:null},snapshot.capabilities);
  const f=[...document.querySelectorAll('[data-filter]')].filter(e=>e.value!=='');
  filtered=Observatory.filterRows(rows,view);
  const key=$('sort').value;filtered.sort((a,b)=>(descending?-1:1)*compare(a[key],b[key]));page=0;$('error').textContent='';
  $('row-count').textContent=filtered.length.toLocaleString()+' / '+rows.length.toLocaleString();
  const scopes=[...new Set(filtered.map(r=>(r.scope||'finite')+' / '+(r.guarantee_kind||'finite replay')))];$('scope').textContent=scopes.length>2?'複数の保証・範囲':scopes.join(' · ')||'対象なし';
  $('conditions').textContent='固定条件：'+(f.map(e=>e.dataset.filter+'='+e.value).join(', ')||'なし（複数パラメータを含む）')+'。各点のSubject・探索範囲を詳細で確認。';
  if(selected&&!filtered.includes(selected)){selected=null;$('detail').textContent='行または点を選択してください。';$('raw-link').removeAttribute('href');$('raw-link').textContent='';}renderTable();renderPlot();viewValid=true;exportsEnabled(true);persist();
 }catch(err){filtered=[];selected=null;for(const id of ['plot','tbody','legend'])$(id).replaceChildren();$('row-count').textContent='表示条件エラー';$('plot-notice').textContent='';$('detail').textContent='表示条件を修正してください。';$('raw-link').removeAttribute('href');$('raw-link').textContent='';$('prev').disabled=true;$('next').disabled=true;$('error').textContent=err.message;}
}
function renderTable(){const ks=entry.fields.filter(k=>!['subject','evidence','solutions','phases_seconds','limits','arithmetic','input_hash'].includes(k)).slice(0,24);$('thead').replaceChildren();$('tbody').replaceChildren();const head=document.createElement('tr');for(const k of ks){const td=document.createElement('th');td.textContent=k;head.append(td);}$('thead').append(head);
 const part=filtered.slice(page*30,(page+1)*30);for(const r of part){const tr=document.createElement('tr');for(const k of ks){const td=document.createElement('td');td.textContent=str(r[k])||'—';td.title=str(r[k]);tr.append(td);}tr.onclick=()=>viewDetail(r);$('tbody').append(tr);}
 $('page').textContent=(page+1)+' / '+Math.max(1,Math.ceil(filtered.length/30));$('prev').disabled=page===0;$('next').disabled=(page+1)*30>=filtered.length;
}
function renderPlot(){
 const svg=$('plot');svg.replaceChildren();
 const xkey=$('x').value,ykey=$('y').value,zkey=$('z').value,series=$('series').value,chart=$('chart').value,log=$('scale').value==='log';
 $('y').disabled=chart==='histogram';$('y').title=chart==='histogram'?'頻度分布のYは集計後の行頻度。選択列は使用しない。':'';
 $('z').disabled=chart!=='heatmap';
 const result=Observatory.plotData(filtered,{chart,x:xkey,y:ykey,z:zkey,series,log}),data=result.data;
 const reasons=Object.entries(result.reasons).map(([k,v])=>k+' '+v+'点').join('、')||'なし';
 $('plot-notice').textContent=(chart==='histogram'?'集計対象 '+result.aggregatedRows+'行 / 抽出 '+result.inputRows+'行、X欠損 '+result.missingX+'行、厳密群 '+result.groups.length+'。':'抽出 '+result.inputRows+'行。')+'描画 '+data.length+'点 / 有効 '+result.validPoints+'点、上限による省略 '+result.truncated+'点。描画不能: '+reasons+'。座標・色は浮動小数近似。数学的に異なる厳密整数が同座標に重なる場合がある。全行は表・exportに保持。'+(chart==='histogram'?'未使用Y列は集計に影響しない。対数Yは集計後の頻度に適用。棒の選択は代表行を表示。Xが描画不能でも頻度を集計し、描画のみ除外。':'ヒートマップの同座標は集約せず重なる。固定条件で絞り込む。');
 const group=[...new Set(data.map(d=>d.s))].sort(),colors=new Map(group.map((g,i)=>[g,palette[i%palette.length]]));
 $('legend').replaceChildren();
 for(const g of group.slice(0,24)){const span=document.createElement('span');span.textContent=g;span.style.setProperty('--color',colors.get(g));$('legend').append(span);}
 if(!data.length){svg.append(node('text',{x:70,y:130,fill:'#62736d'},'表示できる数値がない。軸・条件を変更してください。'));return;}
 const yvalues=data.map(d=>log?Math.log10(d.y):d.y);
 const xa=Observatory.axis(data.map(d=>d.x)),ya=Observatory.axis(chart==='histogram'&&!log?[0,...yvalues]:yvalues);
 const X=x=>70+870*xa.unit(x),Y=y=>330-280*ya.unit(log?Math.log10(y):y);
 for(let i=0;i<=5;i++){
  const y=330-56*i,value=ya.tick(i/5);
  svg.append(node('line',{x1:70,x2:940,y1:y,y2:y,stroke:'#e5ebe3'}));
  svg.append(node('text',{x:60,y:y+4,'text-anchor':'end','font-size':10,fill:'#62736d'},log?'10^'+value.toPrecision(3):value.toPrecision(3)));
  svg.append(node('text',{x:70+174*i,y:350,'text-anchor':'middle','font-size':10,fill:'#62736d'},xa.tick(i/5).toPrecision(3)));
 }
 svg.append(node('text',{x:510,y:380,'text-anchor':'middle','font-size':12},xkey+'（近似座標）'));
 svg.append(node('text',{x:75,y:22,'font-size':12},(chart==='histogram'?'行の頻度':ykey)+(log?' / log10':'')+' · 単位はデータ辞書を参照'));
 if(chart==='line')for(const g of group){const ds=data.filter(d=>d.s===g).sort((a,b)=>compareNumeric(a.r[xkey],b.r[xkey]));svg.append(node('polyline',{points:ds.map(d=>X(d.x)+','+Y(d.y)).join(' '),fill:'none',stroke:colors.get(g),'stroke-width':1.5}));}
 const za=chart==='heatmap'?Observatory.axis(data.map(d=>d.z)):null;
 if(za)$('legend').textContent='色（近似）: '+zkey+' / '+za.tick(0)+' ～ '+za.tick(1);
 for(const d of data){
  const px=X(d.x),py=Y(d.y);
  if(!Number.isFinite(px)||!Number.isFinite(py))throw Error('有限座標の描画契約違反');
  let el;
  if(chart==='heatmap')el=node('rect',{x:px-5,y:py-5,width:10,height:10,fill:`hsl(164,48%,${88-58*za.unit(d.z)}%)`,'fill-opacity':.7,class:'point'});
  else if(chart==='histogram')el=node('rect',{x:px-4,y:py,width:8,height:Math.max(1,330-py),fill:colors.get(d.s),class:'point','data-frequency':d.frequency,'data-exact-x':d.exact,'data-series':d.s});
  else el=node('circle',{cx:px,cy:py,r:3.8,fill:colors.get(d.s),'fill-opacity':.75});
  el.setAttribute('data-record-id',d.r.record_id);
  el.append(node('title',{},d.r.record_id+' | '+xkey+'='+str(d.r[xkey])+' | '+(chart==='histogram'?'行の頻度='+d.frequency:ykey+'='+str(d.r[ykey]))));
  el.onclick=()=>viewDetail(d.r);svg.append(el);
 }
}
function clearDataset(message){
 snapshot=null;entry=null;rows=[];filtered=[];selected=null;viewValid=false;exportsEnabled(false);
 for(const id of ['plot','tbody','thead','filters','legend'])$(id).replaceChildren();
 for(const id of ['x','y','z','sort','series']){$(id).replaceChildren();$(id).disabled=true;}
 for(const id of ['description','conditions','plot-notice','scope'])$(id).textContent='';
 $('revision').textContent='—';$('row-count').textContent=message;$('detail').textContent=message;
 $('raw-link').removeAttribute('href');$('raw-link').textContent='';$('error').textContent='';
 $('prev').disabled=true;$('next').disabled=true;
}
async function sha256(bytes){return [...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(b=>b.toString(16).padStart(2,'0')).join('');}
async function loadDataset(saved){
 const ticket=++loadVersion,chosen=manifest.datasets.find(d=>d.id===$('dataset').value);
 clearDataset('読み込み中');
 try{
  if(!chosen)throw Error('未知のデータセット');
  const response=await fetch(DATA_ROOT+chosen.path);
  if(!response.ok)throw Error('データを取得できない: '+response.status);
  const compressed=new Uint8Array(await response.arrayBuffer());
  if(compressed.length!==chosen.compressed_bytes)throw Error('圧縮bytesがmanifestと一致しない');
  const bytes=new Uint8Array(await new Response(new Blob([compressed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  if(bytes.length!==chosen.bytes)throw Error('展開bytesがmanifestと一致しない');
  if(await sha256(bytes)!==chosen.sha256)throw Error('manifest とデータのhashが一致しない');
  const text=new TextDecoder('utf-8',{fatal:true}).decode(bytes);
  const loadedRows=text.trim()?text.trim().split('\n').map(JSON.parse):[];
  const provenance=DataContract.validateRows(manifest,chosen,loadedRows);
  const filterOptions={};
  for(const field of fields){const vals=[...new Set(loadedRows.filter(r=>r[field]!=null).map(r=>str(r[field])))].sort(compare);if(vals.length&&vals.length<=150)filterOptions[field]=vals;}
  const numericKeys=chosen.fields.filter(k=>loadedRows.some(r=>Observatory.decimal(r[k])!==null)&&!['implementation_sha','input_hash','complete','scope','success'].includes(k));
  const ykey=['count','residue_count','distinct_constants','inverse_seconds','search_seconds'].find(k=>numericKeys.includes(k))||numericKeys[1]||numericKeys[0];
  const residueDefault=PHASE4&&chosen.id.startsWith('power-images-');
  const defaults={version:'3',dataset:chosen.id,filters:Object.fromEntries(Object.keys(filterOptions).map(k=>[k,residueDefault&&k==='modulus_kind'&&filterOptions[k].includes('prime_power')?'prime_power':''])),query:$('query').value,cmin:$('cmin').value,cmax:$('cmax').value,
    chart:residueDefault?'heatmap':$('chart').value,scale:$('scale').value,x:numericKeys.includes('c')?'c':numericKeys.includes('n')?'n':numericKeys[0],y:residueDefault?'modulus':ykey,z:ykey,series:chosen.fields.includes('n')?'n':'',sort:'record_id',descending,selected_record_id:null};
  const capabilities={defaults,fields:chosen.fields,numericFields:numericKeys,filterOptions,rows:loadedRows,provenance};
  const restored=saved?Observatory.validateView(saved,capabilities):defaults;
  if(ticket!==loadVersion)return;
  // No await below: the validated body, identity, provenance and revision commit together.
  snapshot=Object.freeze({entry:chosen,rows:loadedRows,provenance,revision:ticket,capabilities});
  entry=snapshot.entry;rows=snapshot.rows;
  $('description').textContent=entry.id+' · '+entry.rows.toLocaleString()+'行。正確な対象範囲はレコード・manifestで確認。'+(saved&&!saved.provenance?' 保存条件に来歴なし。今回検証したデータへ適用。':'');
  $('revision').textContent=provenance.implementation_sha.slice(0,10);
  for(const id of ['x','y','z','sort','series'])$(id).disabled=false;
  $('filters').replaceChildren();for(const[field,vals]of Object.entries(filterOptions)){const lab=document.createElement('label');lab.textContent=field;const sel=document.createElement('select');sel.dataset.filter=field;option(sel,'','すべて');for(const v of vals)option(sel,v);sel.onchange=apply;lab.append(sel);$('filters').append(lab);}
  for(const id of ['x','y','z','sort','series']){$(id).replaceChildren();if(id==='series')option($(id),'','全系列');for(const k of (id==='x'||id==='y'||id==='z'?numericKeys:entry.fields))option($(id),k);}
  restoring=true;
  for(const id of ['query','cmin','cmax','chart','scale','x','y','z','series','sort'])$(id).value=restored[id];
  for(const sel of document.querySelectorAll('[data-filter]'))sel.value=restored.filters[sel.dataset.filter];
  descending=restored.descending;syncDirection();
  $('detail').textContent='行または点を選択してください。';
  selected=restored.selected_record_id?rows.find(r=>r.record_id===restored.selected_record_id):null;
  apply();
  if(viewValid){if(selected)viewDetail(selected);else if(filtered.length&&!Object.hasOwn(saved||{},'selected_record_id'))viewDetail(filtered[0]);}
  restoring=false;persist();
 }catch(err){if(ticket===loadVersion){clearDataset('読込み失敗');$('error').textContent=err.message;$('detail').textContent='データを検証できなかったため、表示・保存を停止した。';}}
}
$('dataset').onchange=()=>loadDataset();for(const id of ['chart','x','y','z','series','scale','sort'])$(id).onchange=apply;for(const id of ['query','cmin','cmax'])$(id).oninput=apply;
$('direction').onclick=()=>{descending=!descending;apply();};$('prev').onclick=()=>{if(snapshot){page--;renderTable();}};$('next').onclick=()=>{if(snapshot){page++;renderTable();}};
$('reset').onclick=()=>{for(const e of document.querySelectorAll('[data-filter]'))e.value='';for(const id of ['query','cmin','cmax'])$(id).value='';apply();};
$('export').onclick=()=>{if(!snapshot||!viewValid)return;const keys=entry.fields;const quote=v=>'"'+str(v).replaceAll('"','""')+'"';download(entry.id+'-filtered.csv',[keys.map(quote).join(','),...filtered.map(r=>keys.map(k=>quote(r[k])).join(','))].join('\n'),'text/csv;charset=utf-8');};
$('json-export').onclick=()=>{if(!snapshot||!viewValid)return;download(entry.id+'-filtered.jsonl',filtered.map(r=>JSON.stringify(r)).join('\n')+'\n','application/x-ndjson');};
$('save-view').onclick=()=>{if(!snapshot||!viewValid)return;download('observation.json',JSON.stringify({status:'proposed',view:state(),note:$('hypothesis').value,record_ids:filtered.map(r=>r.record_id),selected_record_id:selected?.record_id,provenance:snapshot.provenance,dataset_revision:snapshot.revision,manifest_input_hash:snapshot.provenance.input_hash,implementation_sha:snapshot.provenance.implementation_sha,created_at:new Date().toISOString(),verification:'human observation; no truth or independence claim'},null,2),'application/json');};
(async()=>{try{clearDataset('読み込み中');const response=await fetch(DATA_ROOT+'manifest.json');if(!response.ok)throw Error('manifest取得失敗');manifest=DataContract.validateManifest(await response.json());if(await sha256(new TextEncoder().encode(Observatory.canonicalJSON({specification:manifest.specification,sources:manifest.source_hashes})))!==manifest.input_hash)throw Error('specification/source hashとinput_hashが不一致');for(const d of manifest.datasets)option($('dataset'),d.id,d.id+' ('+d.rows+')');let saved;if(location.hash.length>1){try{saved=JSON.parse(decodeURIComponent(location.hash.slice(1)));}catch{throw Error('表示条件URLのJSONが不正');}Observatory.validateViewHeader(saved,manifest.datasets.map(d=>d.id));}$('dataset').value=saved?.dataset||(PHASE4?manifest.datasets[0].id:'constant-fibers');await loadDataset(saved);window.observatoryReady=true;}catch(err){clearDataset('読込み失敗');$('error').textContent=err.message;}})();
