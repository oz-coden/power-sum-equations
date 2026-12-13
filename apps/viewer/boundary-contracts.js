'use strict';
// Fixed Phase 4 guarantee graph. Proof references, provenance and history are
// different edges; none is an authentication claim or a proof of all software.
const Boundary4 = (() => {
  const C=typeof module!=='undefined'?require('./contracts.js'):Observatory;
  const P=typeof module!=='undefined'?require('./phase4-contracts.js'):Observatory4;
  const need=(ok,msg)=>{if(!ok)throw Error(msg);};
  const object=v=>v!==null&&typeof v==='object'&&!Array.isArray(v);
  const same=(a,b)=>C.canonicalJSON(a)===C.canonicalJSON(b);
  const equal=(a,b,msg)=>need(same(a,b),msg);
  const hash=v=>typeof v==='string'&&/^[a-f0-9]{64}$/.test(v);
  const revision=v=>typeof v==='string'&&/^[a-f0-9]{40}$/.test(v);
  const natural=v=>typeof v==='string'&&/^(0|[1-9][0-9]*)$/.test(v);
  const integer=v=>typeof v==='string'&&/^(0|-?[1-9][0-9]*)$/.test(v);
  const stages=['initial','refined','final'],statuses=['yes','no','unknown'];
  const paths={primary_manifest:'datasets/phase-4/manifest.json',boundary:'datasets/phase-4/finite-boundaries.jsonl.gz',refinement:'datasets/phase-4/boundary-refinement.json',final:'datasets/phase-4/boundary-final-assessment.json',followup:'verification/evidence/phase4/boundary-followup.json.gz'};
  const sourcePaths=['verification/boundary_guarantees4.py','analysis/boundary-contracts.js'];
  const proofPaths=Object.fromEntries(['T204','T208','T212','T215','T218','T306','T405','T409','T411','C118','C119'].map(k=>[k,k.startsWith('T4')?'research/theory/phase4-propositions.md#'+k:k==='T306'?'research/theory/phase3-propositions.md#'+k:k.startsWith('T2')?'research/theory/phase2-propositions.md#'+k:'research/references/claims.csv']));
  const specification={version:'4-boundary-1',degrees:[2,3,4,6],constants:[-5,5],maximum_side_terms:3,maximum_total_terms:4,initial_height:5,domain:'nonnegative',quotient:'ordered',filters:[],stages,witness_selection:'lexicographically first ordered tuple in the complete H5 box; one witness only'};
  const filters={nonzero:false,primitive:false,nontrivial:false,cancellation_reduced:false,indecomposable:false};
  const subject=(r,height=null)=>({schema_version:'2',zero_power:'one',equation:{n:r.n,p:r.p,q:r.q,c:r.c},domain:'nonnegative',height,quotient:'ordered',filters});
  const equationKey=e=>[e.n,e.p,e.q,e.c].join('/');
  const opposite=e=>({n:e.n,p:e.q,q:e.p,c:(-BigInt(e.c)).toString()});
  function checkProofs(ids){need(Array.isArray(ids)&&new Set(ids).size===ids.length&&ids.every(id=>Object.hasOwn(proofPaths,id)),'未知・重複proof ID');}
  function checkSubject(s,expected){equal(s,expected,'Subjectの型・次数・定数・定義域・商・述語が不一致');}
  function witness(w,s,height=null){
    need(Array.isArray(w)&&w.length===2&&w.every(Array.isArray),'証人は正負2配列が必要');
    const e=s.equation;need(w[0].length===e.p&&w[1].length===e.q,'証人の項数不一致');
    need(w.flat().every(natural),'証人は非負の正確な十進整数文字列が必要');
    const x=w[0].map(BigInt),y=w[1].map(BigInt),power=BigInt(e.n);
    if(height!==null){need(natural(height),'有限高さが不正');need([...x,...y].every(v=>v<=BigInt(height)),'有限証人の高さ違反');}
    need(x.reduce((s,v)=>s+v**power,0n)-y.reduce((s,v)=>s+v**power,0n)===BigInt(e.c),'証人の次数・定数への代入不一致');return w;
  }
  function reach(e,M){
    let values=new Set(Array.from({length:M},(_,i)=>Number(BigInt(i)**BigInt(e.n)%BigInt(M)))),out=new Set([0]);
    for(let i=0;i<e.p+e.q;i++){const next=new Set();for(const a of out)for(const b of values)next.add(((a+(i<e.p?b:-b))%M+M)%M);out=next;}return out;
  }
  function obstruction(r){return [4,7,8,9,16].filter(M=>!reach(r,M).has(Number((BigInt(r.c)%BigInt(M)+BigInt(M))%BigInt(M))));}
  function validateDescriptor(d){
    need(object(d)&&d.schema_version==='4-boundary-1','保証manifest schema/version');equal(d.specification,specification,'保証範囲が不一致');
    need(revision(d.implementation_sha)&&hash(d.input_hash),'保証の生成来歴が不正');
    equal(Object.keys(d.inputs).sort(),Object.keys(paths).sort(),'保証入力一覧が不正');
    for(const [key,path]of Object.entries(paths)){const e=d.inputs[key];need(object(e)&&e.path===path&&Number.isSafeInteger(e.bytes)&&e.bytes>0&&hash(e.sha256),'保証入力path/bytes/hash');}
    equal(Object.keys(d.source_hashes).sort(),[...sourcePaths].sort(),'生成source一覧が不正');need(Object.values(d.source_hashes).every(hash),'生成source hash');
    need(d.layer?.path==='datasets/phase-4/boundary-guarantees.json'&&hash(d.layer.sha256)&&Number.isSafeInteger(d.layer.bytes)&&d.layer.bytes>0,'保証層path/bytes/hash');
    need(d.parent_audited_sha==='4761a76c8533973ee98ad7338d54f18154063d27','監査対象の親SHA不一致');return d;
  }
  function validatePrimary(m,e,rows){
    P.validateManifest(m);need(e===m.datasets.find(x=>x.id==='finite-boundaries'),'対象dataset不一致');P.validateRows(m,e,rows);
    need(e.rows===572&&rows.length===572,'境界行数');
    const expected=new Set();for(const n of [2,3,4,6])for(let p=0;p<=3;p++)for(let q=0;q<=3;q++)if(p+q<=4)for(let c=-5;c<=5;c++)expected.add([n,p,q,String(c)].join('/'));
    const found=new Map();
    for(const r of rows){
      need([r.n,r.m,r.p,r.q,r.k,r.H].every(Number.isSafeInteger)&&r.n===r.m&&r.k===r.p+r.q&&r.H===5&&integer(r.c),'境界パラメータの型・値');
      const k=equationKey(r);need(expected.has(k)&&!found.has(k),'境界Subjectの重複・対象外');found.set(k,r);
      need(r.domain==='nonnegative'&&r.quotient==='ordered'&&r.complete===true&&r.guarantee_kind==='exact'&&r.scope==='finite','境界の有限契約');
      need(natural(r.count)&&statuses.includes(r.global_existence),'境界の個数・状態');
      equal(r.local_obstruction_moduli,obstruction(r),'合同障害とSubjectが不一致');
      need(r.existence===(BigInt(r.count)>0n?'yes':'no_in_box'),'有限状態が不一致');
      need(r.global_existence===(BigInt(r.count)>0n?'yes':r.local_obstruction_moduli.length?'no':'unknown'),'初期大域保証が不一致');checkProofs(r.proof_ids);
    }
    need(found.size===expected.size&&[...expected].every(k=>found.has(k)),'境界Subject被覆不足');return found;
  }
  function changes(doc,rows,kind,boundaryHash){
    need(object(doc)&&doc.schema_version===(kind==='refined'?'4-followup':'4-literature-refinement'),'更新schema/version');
    const unknown=new Map(rows.filter(r=>r.global_existence==='unknown').map(r=>[r.record_id,r]));
    need(Array.isArray(doc.cells)&&doc.cells.length===32,'更新セル数');const out=new Map();
    for(const r of doc.cells){
      const initial=unknown.get(r.record_id);need(initial&&!out.has(r.record_id),'更新元record IDの重複・不一致');
      need(['n','p','q'].every(k=>Number.isSafeInteger(r[k])&&r[k]===initial[k])&&r.c===initial.c,'更新Subject不一致');
      need(r.initial_status==='unknown'&&r.source_dataset_sha256===boundaryHash&&statuses.includes(r.updated_global_existence)&&typeof r.reason==='string'&&r.reason.length>0,'更新元・状態・理由が不正');checkProofs(r.proof_ids);
      if(r.updated_global_existence==='yes')witness(r.witness,subject(initial));else need(r.witness===null,'非存在/未判定に証人がある');
      if(r.updated_global_existence==='no'){
        if(same(r.proof_ids,['T215']))need((r.p===0&&BigInt(r.c)>0n)||(r.q===0&&BigInt(r.c)<0n),'符号障害の適用違反');
        else need(same(r.proof_ids,['T411'])&&r.n===3&&r.p===1&&r.q===1&&['-2','2'].includes(r.c),'小べき差の適用違反');
      }
      if(r.reference_ids)need(same(r.reference_ids,['R008']),'未知文献ID');out.set(r.record_id,r);
    }
    need(out.size===unknown.size,'更新被覆不足');
    const counts={yes:0,no:0,unknown:0};for(const r of out.values())counts[r.updated_global_existence]++;
    equal(doc.updated_statuses,counts,'更新集計不一致');return out;
  }
  function applyTransform(root,t,target){
    need(object(t)&&typeof t.swap==='boolean'&&Array.isArray(t.append_positive)&&Array.isArray(t.append_negative)&&[...t.append_positive,...t.append_negative].every(natural),'証人変換の型');
    const w=[root.witness[0].concat(t.append_positive),root.witness[1].concat(t.append_negative)];
    const e=root.subject.equation,n=BigInt(e.n);let expected={n:e.n,p:e.p+t.append_positive.length,q:e.q+t.append_negative.length,c:(BigInt(e.c)+t.append_positive.reduce((s,v)=>s+BigInt(v)**n,0n)-t.append_negative.reduce((s,v)=>s+BigInt(v)**n,0n)).toString()};
    if(t.swap)expected=opposite(expected);equal(target.equation,expected,'変換後Subject不一致');return t.swap?w.reverse():w;
  }
  function validate(d,layer,m,rows,refined,final,followup){
    validateDescriptor(d);const entry=m.datasets.find(e=>e.id==='finite-boundaries');validatePrimary(m,entry,rows);
    need(layer.schema_version==='4-boundary-1'&&layer.implementation_sha===d.implementation_sha&&layer.input_hash===d.input_hash,'保証層の来歴不一致');equal(layer.source_hashes,d.source_hashes,'保証source不一致');equal(layer.inputs,d.inputs,'保証の入力不一致');equal(layer.proof_catalog,proofPaths,'保証のproof台帳不一致');
    const middle=changes(refined,rows,'refined',entry.sha256),last=changes(final,rows,'final',entry.sha256);
    need(refined.primary_boundary_sha256===entry.sha256,'中間の元dataset hash');need(final.parent_sha256===d.inputs.refinement.sha256,'最終の親hash');
    need(final.reference_id==='R008'&&revision(final.implementation_sha)&&hash(final.input_hash)&&object(final.source_hashes),'文献更新の来歴');
    need(followup.schema_version==='4-followup'&&revision(followup.implementation_sha)&&followup.primary_manifest_hash===d.inputs.primary_manifest.sha256&&followup.height===20&&Array.isArray(followup.results)&&followup.results.length===4,'追試の来歴・範囲');
    const roots=new Map();need(Array.isArray(layer.roots)&&layer.roots.length===6,'根拠ノード数');
    for(const root of layer.roots){need(typeof root.node_id==='string'&&!roots.has(root.node_id),'根拠ID重複');checkProofs(root.proof_ids);roots.set(root.node_id,root);}
    const identity=roots.get('identity:H7-c2'),literature=roots.get('literature:R008-c3');need(identity?.kind==='integer_identity'&&literature?.kind==='literature_witness','既知根拠ID');
    equal(identity.source_refs,[{input:'refinement',record_id:'P4-finite-boundaries-000216'}],'H7元レコード');equal(identity.reference_ids,[],'H7文献');checkSubject(identity.subject,subject({n:3,p:1,q:2,c:'2'}));equal(identity.witness,[['7'],['5','6']],'H7元証人');need(identity.height==='7','H7高さ');equal(identity.proof_ids,['T218'],'H7 proof');witness(identity.witness,identity.subject,'7');
    equal(literature.source_refs,[{input:'final',record_id:'literature_witness'}],'文献元レコード');need(literature.height===null,'大域文献証人の高さ');checkSubject(literature.subject,subject({n:3,p:1,q:2,c:'3'}));equal(literature.witness,final.literature_witness,'文献元証人');equal(literature.reference_ids,['R008'],'文献参照');need(literature.source_url===final.source_url&&literature.source_location===final.source_location,'文献箇所');witness(literature.witness,literature.subject);equal(literature.proof_ids,['C118'],'文献proof');
    let candidateTotal=0n;const expectedSearch=new Set(['3/1/2/3','3/1/3/-5','3/1/3/4','3/2/2/4']);
    for(let i=0;i<followup.results.length;i++){
      const result=followup.results[i],e=result.subject?.equation;need(object(e)&&expectedSearch.delete(equationKey(e)),'追試Subject被覆');checkSubject(result.subject,subject(e,'20'));
      need(result.complete===true&&result.mode==='all'&&result.stop_reason==='complete'&&natural(result.candidate_total)&&result.candidate_total===(21n**BigInt(e.p+e.q)).toString(),'追試の完全性契約');
      equal(result.bounds,Array.from({length:e.p+e.q},()=>[0,20]),'追試被覆範囲');need(result.guarantee.lower===result.guarantee.upper&&natural(result.guarantee.lower)&&BigInt(result.guarantee.lower)===BigInt(result.solutions.length),'追試の全解数契約');
      const seen=new Set();for(const w of result.solutions){witness(w,result.subject,'20');const key=JSON.stringify(w);need(!seen.has(key),'追試解重複');seen.add(key);}
      const id='followup:'+e.n+':'+e.p+':'+e.q+':'+e.c+':H20',root=roots.get(id);need(root?.kind==='finite_search','追試根拠ID');checkSubject(root.subject,result.subject);
      equal(root.source_refs,[{input:'followup',record_id:'results/'+i}],'追試レコード参照');need(root.count===result.guarantee.lower&&root.candidate_total===result.candidate_total&&root.complete===true&&root.height==='20','追試根拠の個数');equal(root.witness,result.solutions[0]??null,'追試元証人');equal(root.proof_ids,['T306'],'追試proof');candidateTotal+=BigInt(result.candidate_total);
    }
    need(expectedSearch.size===0&&candidateTotal===592704n,'追試箱被覆');
    const byId=new Map(rows.map(r=>[r.record_id,r])),found=new Set(),out=[];need(Array.isArray(layer.cells)&&layer.cells.length===572,'保証セル数');
    for(const cell of layer.cells){
      const r=byId.get(cell.record_id);need(r&&!found.has(cell.record_id),'保証元IDの不一致・重複');found.add(cell.record_id);checkSubject(cell.subject,subject(r));
      equal(cell.initial_box,{height:'5',ordered_count:r.count,scope:'complete_finite_box',witness_selection:specification.witness_selection},'初期有限箱の不一致');
      need(Array.isArray(cell.stages)&&cell.stages.length===3,'3段階履歴が必要');
      for(let i=0;i<3;i++){
        const step=cell.stages[i],stage=stages[i],prev=cell.stages[i-1],change=(i===1?middle:last).get(r.record_id);
        need(step.node_id===r.record_id+':'+stage&&step.stage===stage&&step.parent_id===(prev?prev.node_id:null),'保証DAGの親・段階');
        need(statuses.includes(step.status)&&typeof step.reason==='string'&&step.reason.length>0,'保証状態・理由');checkProofs(step.proof_ids);
        need(Array.isArray(step.reference_ids)&&step.reference_ids.every(v=>v==='R008'),'保証文献ID');
        const expectedStatus=i===0?r.global_existence:change?change.updated_global_existence:prev.status;need(step.status===expectedStatus,'履歴と元更新の状態不一致');
        if(i===0){
          need(step.action==='initial'&&step.transformation===null&&step.finite_search===null,'初期保証の契約');equal(step.source_refs,[{input:'boundary',record_id:r.record_id}],'初期元record');
          equal(step.local_obstruction_moduli,r.local_obstruction_moduli,'初期必要条件');
          if(step.status==='yes'){need(step.guarantee_kind==='finite_witness'&&step.height==='5','初期証人の保証種別');equal(step.proof_ids,['T218'],'初期証人proof');witness(step.witness,cell.subject,'5');}
          else{need(step.witness===null&&step.height===null,'初期非存在の証人');need(step.guarantee_kind===(step.status==='no'?'modular_obstruction':'undetermined'),'初期保証種別');equal(step.proof_ids,step.status==='no'?['T212','T405']:[],'初期障害proof');}
        }else if(prev.status!=='unknown'||!change){
          need(step.action==='carry'&&step.status===prev.status,'確定保証の不正遷移');
          for(const key of ['guarantee_kind','proof_ids','reference_ids','witness','height','local_obstruction_moduli','source_refs','transformation','finite_search'])equal(step[key],prev[key],'継承保証不一致: '+key);
          if(change){need(change.updated_global_existence===prev.status,'確定状態の上書き');equal(change.witness,prev.witness,'最終更新の継承証人');equal(change.proof_ids,prev.proof_ids,'確定保証のproof変更');}
        }else{
          need(step.action==='assess','更新action');equal(step.source_refs,[{input:i===1?'refinement':'final',record_id:r.record_id}],'更新元record');equal(step.witness,change.witness,'更新証人の参照不一致');
          if(step.status==='yes'){
            need(step.guarantee_kind==='transformed_witness'&&step.finite_search===null&&step.transformation,'存在保証の変換が欠落');const root=roots.get(step.transformation.source_node);need(root&&root.witness,'未知の元証人');
            equal(step.witness,applyTransform(root,step.transformation,cell.subject),'証人変換結果不一致');witness(step.witness,cell.subject,step.height);equal(step.proof_ids,change.proof_ids,'存在proof参照');
            const expectedProofs=i===1?(['-2','2'].includes(r.c)?['T204']:['T204','T218']):r.c==='3'?['C118']:r.c==='-3'?['C118','T204']:r.c==='-5'?['C118','T208','C119']:['C118','T208','T204','C119'];equal(step.proof_ids,expectedProofs,'証人変換へのproof適用');equal(step.reference_ids,change.reference_ids??[],'文献参照');
            const t=step.transformation;equal(t.append_positive,[],'未知の正項追加');equal(t.append_negative,i===2&&r.p+r.q===4?['2']:[],'文献変換の追加項');
            need(root.node_id===(i===2?'literature:R008-c3':['-2','2'].includes(r.c)?'identity:H7-c2':'followup:3:2:2:4:H20'),'根拠と段階の不一致');need(step.height===(i===2?null:root.height),'有限/大域高さの混同');
          }else if(step.status==='no'){
            need(step.witness===null&&step.transformation===null&&step.finite_search===null&&step.height===null,'非存在の証人契約');equal(step.proof_ids,change.proof_ids,'非存在proof参照');need(step.guarantee_kind===(change.proof_ids.includes('T215')?'sign_obstruction':'power_gap'),'非存在保証種別');
          }else{
            need(step.guarantee_kind==='undetermined'&&step.witness===null&&step.transformation===null&&step.height===null,'未判定の保証');
            const finite=step.finite_search;need(finite&&typeof finite.swap==='boolean','有限不発の履歴が欠落');const root=roots.get(finite.source_node);need(root?.kind==='finite_search'&&root.count==='0','有限不発の根拠');
            equal(cell.subject.equation,finite.swap?opposite(root.subject.equation):root.subject.equation,'有限不発のSubject');equal(step.proof_ids,['T306'],'有限不発のproof');
          }
        }
      }
      out.push(cell);
    }
    need(found.size===572,'保証Subjectの被覆');
    const counts={};for(let i=0;i<3;i++){const tally={yes:0,no:0,unknown:0};for(const c of out)tally[c.stages[i].status]++;counts[stages[i]]=tally;}
    equal(counts,{initial:{yes:242,no:298,unknown:32},refined:{yes:246,no:320,unknown:6},final:{yes:250,no:320,unknown:2}},'段階別集計');equal(layer.stage_counts,counts,'保証層の集計');equal(final.whole_boundary_counts,counts.final,'最終表集計');
    return {cells:out,counts,roots:[...roots.values()],proof_catalog:layer.proof_catalog,provenance:{implementation_sha:d.implementation_sha,input_hash:d.input_hash,inputs:d.inputs,layer_sha256:d.layer.sha256}};
  }
  return {validateDescriptor,validatePrimary,validate,witness,paths,sourcePaths,specification,subject};
})();
if(typeof module!=='undefined')module.exports=Boundary4;
