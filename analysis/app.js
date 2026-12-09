'use strict';
// Exact records remain strings. BigInt governs integer filters and sorting;
// plotting uses labelled approximate coordinates, never equality decisions.
const $=id=>document.getElementById(id), fields=['n','p','q','k','H','domain','quotient','guarantee_kind','task','algorithm'];
const palette=['#147768','#ba7347','#668734','#766c9c','#c25162','#397c9a','#9c8b48'];
let manifest,entry,rows=[],filtered=[],page=0,descending=false,selected=null,restoring=false,loadVersion=0;
const str=v=>v===null||v===undefined?'':typeof v==='object'?JSON.stringify(v):String(v);
const isInt=v=>/^-?(0|[1-9][0-9]*)$/.test(str(v));
function compare(a,b){if(a==null)return b==null?0:1;if(b==null)return -1;if(isInt(a)&&isInt(b)){a=BigInt(a);b=BigInt(b);return a<b?-1:a>b?1:0;}return str(a).localeCompare(str(b),undefined,{numeric:true});}
function node(tag,attrs={},txt=''){const e=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const[k,v]of Object.entries(attrs))e.setAttribute(k,v);e.textContent=txt;return e;}
function option(select,value,label=value){const e=document.createElement('option');e.value=value;e.textContent=label;select.append(e);}
function download(name,content,type){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([content],{type}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);}
function state(){return{version:'3',dataset:$('dataset').value,filters:Object.fromEntries([...document.querySelectorAll('[data-filter]')].map(e=>[e.dataset.filter,e.value])),query:$('query').value,cmin:$('cmin').value,cmax:$('cmax').value,chart:$('chart').value,x:$('x').value,y:$('y').value,z:$('z').value,series:$('series').value,scale:$('scale').value,sort:$('sort').value,descending};}
function persist(){if(!restoring)history.replaceState(null,'','#'+encodeURIComponent(JSON.stringify(state())));}
function viewDetail(r){selected=r;$('detail').textContent=JSON.stringify(r,null,2);$('raw-link').href='../datasets/phase-3/'+entry.path;$('raw-link').textContent=entry.path+' / '+r.record_id;}
function apply(){
 try{
  for(const id of ['cmin','cmax'])if($(id).value&&!isInt($(id).value))throw Error('c の範囲は厳密な十進整数で指定してください。');
  const f=[...document.querySelectorAll('[data-filter]')].filter(e=>e.value!=='');const query=$('query').value.toLowerCase();
  filtered=rows.filter(r=>f.every(e=>str(r[e.dataset.filter])===e.value)&&(!query||JSON.stringify(r).toLowerCase().includes(query))&&(!$('cmin').value||(isInt(r.c)&&BigInt(r.c)>=BigInt($('cmin').value)))&&(!$('cmax').value||(isInt(r.c)&&BigInt(r.c)<=BigInt($('cmax').value))));
  const key=$('sort').value;filtered.sort((a,b)=>(descending?-1:1)*compare(a[key],b[key]));page=0;$('error').textContent='';
  $('row-count').textContent=filtered.length.toLocaleString()+' / '+rows.length.toLocaleString();
  const scopes=[...new Set(filtered.map(r=>(r.scope||'finite')+' / '+(r.guarantee_kind||'finite replay')))];$('scope').textContent=scopes.length>2?'複数の保証・範囲':scopes.join(' · ')||'対象なし';
  $('conditions').textContent='固定条件：'+(f.map(e=>e.dataset.filter+'='+e.value).join(', ')||'なし（複数パラメータを含む）')+'。各点のSubject・探索範囲を詳細で確認。';
  renderTable();renderPlot();persist();
 }catch(err){$('error').textContent=err.message;}
}
function renderTable(){const ks=entry.fields.filter(k=>!['subject','evidence','solutions','phases_seconds','limits','arithmetic','input_hash'].includes(k)).slice(0,24);$('thead').replaceChildren();$('tbody').replaceChildren();const head=document.createElement('tr');for(const k of ks){const td=document.createElement('th');td.textContent=k;head.append(td);}$('thead').append(head);
 const part=filtered.slice(page*30,(page+1)*30);for(const r of part){const tr=document.createElement('tr');for(const k of ks){const td=document.createElement('td');td.textContent=str(r[k])||'—';td.title=str(r[k]);tr.append(td);}tr.onclick=()=>viewDetail(r);$('tbody').append(tr);}
 $('page').textContent=(page+1)+' / '+Math.max(1,Math.ceil(filtered.length/30));$('prev').disabled=page===0;$('next').disabled=(page+1)*30>=filtered.length;
}
function numeric(v){if(v===null||v===undefined||v==='')return null;if(typeof v==='object'||typeof v==='boolean')return null;const n=Number(v);return Number.isFinite(n)?n:null;}
function renderPlot(){const svg=$('plot');svg.replaceChildren();const xkey=$('x').value,ykey=$('y').value,zkey=$('z').value,series=$('series').value,chart=$('chart').value,log=$('scale').value==='log';let omitted=0;
 let data=filtered.map(r=>({r,x:numeric(r[xkey]),y:numeric(r[ykey]),s:series?str(r[series]):'全系列'})).filter(d=>{if(d.x===null||d.y===null||(log&&d.y<=0)){omitted++;return false;}return true;});
 const allValid=data.length; if(chart==='histogram'){const counts=new Map();for(const d of data){const key=JSON.stringify([str(d.r[xkey]),d.s]);const old=counts.get(key)||{...d,y:0};old.y++;counts.set(key,old);}data=[...counts.values()];}
 const maxPoints=2500;let truncated=0;if(data.length>maxPoints){truncated=data.length-maxPoints;data=data.slice(0,maxPoints);}
 const group=[...new Set(data.map(d=>d.s))].sort();const colors=new Map(group.map((g,i)=>[g,palette[i%palette.length]]));$('legend').replaceChildren();for(const g of group.slice(0,24)){const span=document.createElement('span');span.textContent=g;span.style.setProperty('--color',colors.get(g));$('legend').append(span);}
 if(chart==='heatmap'){const vals=data.map(d=>numeric(d.r[zkey])).filter(v=>v!==null);$('legend').textContent='色（近似）: '+zkey+' / '+(vals.length?Math.min(...vals)+' ～ '+Math.max(...vals):'欠損');}
 if(!data.length){svg.append(node('text',{x:70,y:130,fill:'#62736d'},'表示できる数値がない。軸・条件を変更してください。'));$('plot-notice').textContent='欠損・非数値・対数非正値は0へ変換しない。';return;}
 const xs=data.map(d=>d.x),ys=data.map(d=>log?Math.log10(d.y):d.y);let xmin=Math.min(...xs),xmax=Math.max(...xs),ymin=Math.min(...ys),ymax=Math.max(...ys);if(xmin===xmax)xmax=xmin+1;if(ymin===ymax)ymax=ymin+1;
 const X=x=>70+870*(x-xmin)/(xmax-xmin),Y=y=>330-280*((log?Math.log10(y):y)-ymin)/(ymax-ymin);
 for(let i=0;i<=5;i++){const y=330-56*i;svg.append(node('line',{x1:70,x2:940,y1:y,y2:y,stroke:'#e5ebe3'}));const value=ymin+(ymax-ymin)*i/5;svg.append(node('text',{x:60,y:y+4,'text-anchor':'end','font-size':10,fill:'#62736d'},(log?10**value:value).toPrecision(3)));const xx=xmin+(xmax-xmin)*i/5;svg.append(node('text',{x:70+174*i,y:350,'text-anchor':'middle','font-size':10,fill:'#62736d'},xx.toPrecision(3)));}
 svg.append(node('text',{x:510,y:380,'text-anchor':'middle','font-size':12},xkey+'（近似座標）'));svg.append(node('text',{x:75,y:22,'font-size':12},(chart==='histogram'?'行の頻度':ykey)+(log?' / log10':'')+' · 単位はデータ辞書を参照'));
 if(chart==='line')for(const g of group){const ds=data.filter(d=>d.s===g).sort((a,b)=>a.x-b.x);svg.append(node('polyline',{points:ds.map(d=>X(d.x)+','+Y(d.y)).join(' '),fill:'none',stroke:colors.get(g),'stroke-width':1.5}));}
 const zs=data.map(e=>numeric(e.r[zkey])).filter(v=>v!==null),zlo=Math.min(...zs),zhi=Math.max(...zs);
 for(const d of data){let el;if(chart==='heatmap'){const zv=numeric(d.r[zkey]);if(zv===null)continue;const light=88-58*(zv-zlo)/(zhi-zlo||1);el=node('rect',{x:X(d.x)-5,y:Y(d.y)-5,width:10,height:10,fill:`hsl(164,48%,${light}%)`,'fill-opacity':.7,class:'point'});}else if(chart==='histogram'){el=node('rect',{x:X(d.x)-4,y:Y(d.y),width:8,height:Math.max(1,330-Y(d.y)),fill:colors.get(d.s),class:'point'});}else el=node('circle',{cx:X(d.x),cy:Y(d.y),r:3.8,fill:colors.get(d.s),'fill-opacity':.75});el.append(node('title',{},d.r.record_id+' | '+xkey+'='+str(d.r[xkey])+' | '+ykey+'='+str(d.r[ykey])));el.onclick=()=>viewDetail(d.r);svg.append(el);}
 $('plot-notice').textContent='有効行 '+allValid+'、欠損・対数非正値など '+omitted+' 行を非表示。'+(truncated?'描画は先頭2,500点（'+truncated+'点を省略）。全行は表・エクスポートに保持。':'')+'座標は浮動小数近似。ヒートマップはX/Yごとの色＝選択した数値列（濃いほど大）。同座標の別行は集約せず重なるため、固定条件で絞り込む。'+(chart==='histogram'?'頻度はXの厳密値で集約し、棒の選択は代表行を表示。':'');
}
async function loadDataset(saved){
 const ticket=++loadVersion;rows=[];filtered=[];selected=null;$('row-count').textContent='読み込み中';$('plot').replaceChildren();$('tbody').replaceChildren();$('detail').textContent='データセットを読み込み中…';
 try{const chosen=manifest.datasets.find(d=>d.id===$('dataset').value);const response=await fetch('../datasets/phase-3/'+chosen.path);if(!response.ok)throw Error('データを取得できない: '+response.status);const text=chosen.path.endsWith('.gz')?await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).text():await response.text();const hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(text)))].map(b=>b.toString(16).padStart(2,'0')).join('');if(hash!==chosen.sha256)throw Error('manifest とデータのhashが一致しない。生成完了後に再読込してください。');if(ticket!==loadVersion)return;entry=chosen;rows=text.trim()?text.trim().split('\n').map(JSON.parse):[];if(rows.length!==entry.rows)throw Error('行数がmanifestと一致しない');
  $('description').textContent=entry.id+' · '+entry.rows.toLocaleString()+'行。正確な対象範囲はレコード・manifestで確認。';$('revision').textContent=manifest.implementation_sha.slice(0,10);
  $('filters').replaceChildren();for(const field of fields){const vals=[...new Set(rows.filter(r=>r[field]!=null).map(r=>str(r[field])))].sort(compare);if(!vals.length||vals.length>150)continue;const lab=document.createElement('label');lab.textContent=field;const sel=document.createElement('select');sel.dataset.filter=field;option(sel,'','すべて');for(const v of vals)option(sel,v);sel.onchange=apply;lab.append(sel);$('filters').append(lab);}
  const numericKeys=entry.fields.filter(k=>rows.some(r=>numeric(r[k])!==null)&&!['implementation_sha','input_hash','complete','scope','success'].includes(k));
  for(const id of ['x','y','z','sort','series']){$(id).replaceChildren();if(id==='series')option($(id),'','全系列');for(const k of (id==='x'||id==='y'||id==='z'?numericKeys:entry.fields))option($(id),k);}
  $('x').value=numericKeys.includes('c')?'c':numericKeys.includes('n')?'n':numericKeys[0];$('y').value=['count','residue_count','distinct_constants','inverse_seconds','search_seconds'].find(k=>numericKeys.includes(k))||numericKeys[1]||numericKeys[0];$('z').value=$('y').value;$('series').value=entry.fields.includes('n')?'n':'';$('sort').value='record_id';
  if(saved){restoring=true;for(const[id,value]of Object.entries(saved))if($(id)&&!['dataset','filters'].includes(id))$(id).value=value;for(const sel of document.querySelectorAll('[data-filter]'))sel.value=saved.filters?.[sel.dataset.filter]||'';descending=!!saved.descending;restoring=false;}
  apply();if(rows.length)viewDetail(filtered[0]||rows[0]);
 }catch(err){if(ticket===loadVersion){$('error').textContent=err.stack;rows=[];filtered=[];$('row-count').textContent='読込み失敗';$('plot').replaceChildren();$('tbody').replaceChildren();$('detail').textContent='データを検証できなかったため、表示を停止した。';$('raw-link').removeAttribute('href');}}
}
$('dataset').onchange=()=>loadDataset();for(const id of ['chart','x','y','z','series','scale','sort'])$(id).onchange=apply;for(const id of ['query','cmin','cmax'])$(id).oninput=apply;
$('direction').onclick=()=>{descending=!descending;$('direction').textContent=descending?'降順 ↑':'昇順 ↓';apply();};$('prev').onclick=()=>{page--;renderTable();};$('next').onclick=()=>{page++;renderTable();};
$('reset').onclick=()=>{for(const e of document.querySelectorAll('[data-filter]'))e.value='';for(const id of ['query','cmin','cmax'])$(id).value='';apply();};
$('export').onclick=()=>{const keys=entry.fields;const quote=v=>'"'+str(v).replaceAll('"','""')+'"';download(entry.id+'-filtered.csv',[keys.map(quote).join(','),...filtered.map(r=>keys.map(k=>quote(r[k])).join(','))].join('\n'),'text/csv;charset=utf-8');};
$('json-export').onclick=()=>download(entry.id+'-filtered.jsonl',filtered.map(r=>JSON.stringify(r)).join('\n')+'\n','application/x-ndjson');
$('save-view').onclick=()=>download('observation.json',JSON.stringify({status:'proposed',view:state(),note:$('hypothesis').value,record_ids:filtered.map(r=>r.record_id),selected_record_id:selected?.record_id,manifest_input_hash:manifest.input_hash,implementation_sha:manifest.implementation_sha,created_at:new Date().toISOString(),verification:'human observation; no truth or independence claim'},null,2),'application/json');
(async()=>{try{manifest=await(await fetch('../datasets/phase-3/manifest.json')).json();for(const d of manifest.datasets)option($('dataset'),d.id,d.id+' ('+d.rows+')');let saved;try{saved=JSON.parse(decodeURIComponent(location.hash.slice(1)));}catch{}$('dataset').value=saved?.dataset||'constant-fibers';await loadDataset(saved);window.observatoryReady=true;}catch(err){$('error').textContent=err.message;}})();
