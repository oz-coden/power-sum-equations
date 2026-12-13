'use strict';
const $=id=>document.getElementById(id),NS='http://www.w3.org/2000/svg';let snapshot=null;
function svg(parent,tag,attributes,text){const e=document.createElementNS(NS,tag);for(const[k,v]of Object.entries(attributes))e.setAttribute(k,v);if(text!==undefined)e.textContent=text;parent.append(e);return e;}
function clear(error){snapshot=null;$('save').disabled=$('csv').disabled=true;$('lattice').replaceChildren();$('frontier').replaceChildren();$('detail').textContent=$('summary').textContent='';$('error').textContent=error||'';}
function number(id){const s=$(id).value;if(!/^(0|[1-9][0-9]*)$/.test(s))throw Error('非負整数を入力');return Number(s);}
function render(M,p,q){
 clear();const result=R34Math.calculate(M,p,q),view=R34Math.view(M,p,q);$('P').value=String(M.P);$('p').value=String(p);$('q').value=String(q);$('p').max=$('q').max=String(M.T);
 const bound=Math.max(1,p+q),sx=u=>350+u*280/bound,sy=v=>280-v*220/bound,L=$('lattice');
 svg(L,'line',{x1:sx(-bound),y1:sy(0),x2:sx(bound),y2:sy(0),stroke:'#777'});svg(L,'line',{x1:sx(0),y1:sy(-bound),x2:sx(0),y2:sy(bound),stroke:'#777'});svg(L,'text',{x:650,y:270},'u');svg(L,'text',{x:360,y:30},'v');
 for(const pt of result.points){const e=svg(L,'circle',{cx:sx(pt.u),cy:sy(pt.v),r:3.5,fill:`hsl(${pt.residue*360/M.P} 65% 43%)`,'data-u':pt.u,'data-v':pt.v,'data-residue':pt.residue});e.addEventListener('click',()=>{$('detail').textContent=JSON.stringify({family_id:M.family_id,p,q,...pt},null,2);});svg(e,'title',{},`(${pt.u},${pt.v}) → ${pt.residue}`);}
 const F=$('frontier'),X=x=>40+x*350/M.T,Y=y=>500-y*430/M.T;svg(F,'line',{x1:40,y1:500,x2:410,y2:500,stroke:'#777'});svg(F,'line',{x1:40,y1:500,x2:40,y2:50,stroke:'#777'});svg(F,'text',{x:400,y:530},'p');svg(F,'text',{x:18,y:48},'q');
 svg(F,'polyline',{points:M.frontier.map((v,i)=>`${X(i)},${Y(v)}`).join(' '),fill:'none',stroke:'#174b75','stroke-width':2});for(let i=0;i<=M.T;i++){svg(F,'circle',{cx:X(i),cy:Y(M.frontier[i]),r:4,fill:'#174b75'});svg(F,'text',{x:X(i)+4,y:Y(M.frontier[i])-8,'font-size':11},`${i},${M.frontier[i]}`);}
 $('summary').textContent=`${M.family_id} · 正確像 {${[...M.R].sort((a,b)=>a-b).join(',')}} · T=${M.T}, E=${M.E}, U=${M.U}, easy=${M.easy} · 整数点${result.points.length} / 到達剰余${result.reachable.length}/${M.P} · ${result.full?'飽和':'非飽和'} · 点数上限省略0`;
 $('detail').textContent=JSON.stringify({view,reachable:result.reachable,frontier:M.frontier,verification:'direct integer-region image equals independent modular calculation'},null,2);$('observation').value=JSON.stringify(view,null,2);snapshot=Object.freeze({M,p,q,result,view});$('save').disabled=$('csv').disabled=false;history.replaceState(null,'','#'+encodeURIComponent(JSON.stringify(view)));window.r34Ready=true;
}
function action(f){try{f();}catch(e){clear(e.message);window.r34Ready=false;}}
function download(name,text,type){if(!snapshot||!snapshot.result.verified)return;const url=URL.createObjectURL(new Blob([text],{type})),a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
$('P').onchange=()=>action(()=>{const M=R34Math.model(number('P')),p=Math.floor(M.E/2);render(M,p,M.E-p);});$('apply').onclick=()=>action(()=>render(R34Math.model(number('P')),number('p'),number('q')));
$('restore').onclick=()=>action(()=>{const x=R34Math.restore(JSON.parse($('observation').value));render(x.M,x.p,x.q);});
$('save').onclick=()=>{if(snapshot)download('r3-004-observation.json',JSON.stringify(snapshot.view,null,2),'application/json');};$('csv').onclick=()=>{if(snapshot)download('r3-004-points.csv','u,v,residue,positive_counts,negative_counts\n'+snapshot.result.points.map(pt=>`${pt.u},${pt.v},${pt.residue},"${pt.positive.join(';')}","${pt.negative.join(';')}"`).join('\n')+'\n','text/csv');};
action(()=>{if(location.hash){const x=R34Math.restore(JSON.parse(decodeURIComponent(location.hash.slice(1))));render(x.M,x.p,x.q);}else render(R34Math.model(37),2,2);});
