"""Independent repeated-multiplication/set-DP checker; no producer imports."""
import argparse,csv,gzip,hashlib,io,json,resource,subprocess,time
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCES=['powersum/r3_additive.py','experiments/r3_002.py','verification/r3_002_checker.py','research/r3-002/plan.json','research/r3-002/hypothesis-freeze.json']
def canonical(v): return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
def digest(b): return hashlib.sha256(b).hexdigest()
def need(v,message):
    if not v: raise ValueError(message)
def same(a,b): return canonical(a)==canonical(b)
def multiply_power(x,m,M):
    r=1
    for _ in range(m): r=r*x%M
    return r%M

def add(A,B,M):
    if len(A)==M or len(B)==M: return set(range(M))
    return {(x+y)%M for x in A for y in B}

def family(m,M,K,thresholds=True):
    need(type(m) is int and 0<=m<=64 and type(M) is int and 2<=M<=256 and type(K) is int and 0<=K<=10,'integer Subject')
    fibers=Counter(multiply_power(x,m,M) for x in range(M)); R=set(fibers); negative={(-x)%M for x in R}
    pure=[{0}]
    while len(pure)<=K or (thresholds and m>0 and len(pure[-1])<M):
        pure.append(add(pure[-1],R,M));need(len(pure)<=max(M,K+1),'saturation bound')
    T=next((i for i,S in enumerate(pure) if len(S)==M),None)
    # Independent 2D recurrence: add one negative image at a time. No monotone
    # two-pointer optimization and no Minkowski product of two stored pure sets.
    frontier=[] if thresholds and m else None;table={}
    for p in range(max(K,T if frontier is not None else 0)+1):
        S=pure[p] if p<len(pure) else set(range(M));q=0
        while True:
            if p+q<=K:table[p,q]=set(S)
            if len(S)==M:
                if frontier is not None and p<=T:frontier.append([p,q])
                for t in range(q+1,max(0,K-p)+1):table[p,t]=set(S)
                break
            if frontier is None and q>=K-p:break
            S=add(S,negative,M);q+=1
            need(q<=max(M-1,K),'frontier bound')
    return {'residues':sorted(R),'fibers':[[r,str(fibers[r])] for r in sorted(R)],'table':table,'pure':pure,'frontier':frontier,'tau_plus':T if thresholds and m else None,'tau_exists':min(p+q for p,q in frontier) if frontier else None,'tau_all':max(p+q for p,q in frontier) if frontier else None}

def expected(plan):
    main=[(m,M,10,'main') for M in plan['main']['moduli'] for m in plan['main']['degrees']]
    scout=[(m,M,4,'scout') for M in range(2,101) if M not in plan['main']['moduli'] for m in [2,4,6,8,10,12]]
    zero=[(0,M,10,'zero') for M in [2,8,27]]
    return main+scout+zero

def read(entry,out):
    packed=(out/entry['path']).read_bytes();raw=gzip.decompress(packed)
    need(len(packed)==entry['compressed_bytes'] and len(raw)==entry['bytes'] and digest(raw)==entry['sha256'],'artifact hash/bytes')
    rows=[json.loads(line) for line in raw.splitlines()];need(len(rows)==entry['rows'],'artifact rows')
    need(len({r['record_id'] for r in rows})==len(rows),'record duplicate')
    csvraw=gzip.decompress((out/entry['csv']).read_bytes());need(digest(csvraw)==entry['csv_sha256'],'CSV hash')
    csvrows=list(csv.DictReader(io.StringIO(csvraw.decode())));need(len(csvrows)==len(rows),'CSV count')
    for r,c in zip(rows,csvrows):
        need(set(c)==set(r)==set(entry['fields']),'fields/CSV columns')
        for k,v in r.items():
            text=json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(list,dict,bool)) or v is None else str(v)
            need(text==c[k],'CSV/JSONL values')
    return rows

def verify(out,seconds=60):
    start=time.perf_counter();manifest=json.loads((out/'manifest.json').read_text());plan=json.loads((ROOT/'research/r3-002/plan.json').read_text())
    need(manifest['schema_version']=='r3-002-1' and manifest['complete'] is True and manifest['stop_reason']=='complete_fixed_plan','manifest scope')
    need(same(manifest['specification'],{'version':'r3-002-1','plan':plan}),'fixed plan')
    need(set(manifest['source_hashes'])==set(SOURCES),'source scope')
    for p,h in manifest['source_hashes'].items():
        need(h==digest((ROOT/p).read_bytes())==digest(subprocess.check_output(['git','show',manifest['implementation_sha']+':'+p],cwd=ROOT)),'source commit/hash')
    need(digest(canonical({'specification':manifest['specification'],'sources':manifest['source_hashes']}))==manifest['input_hash'],'input hash')
    expected_counts={'signed-main':27720,'saturation-main':420,'signed-scout':6750,'signed-zero':198}
    need(len(manifest['datasets'])==4 and {e['id']:e['rows'] for e in manifest['datasets']}==expected_counts,'complete dataset set')
    entries={e['id']:e for e in manifest['datasets']};datasets={k:read(v,out) for k,v in entries.items()}
    need(len(manifest['auxiliary_pools'])==1 and manifest['auxiliary_pools'][0]['id']=='profiles' and manifest['auxiliary_pools'][0]['rows']==873,'profile scope')
    profiles=read(manifest['auxiliary_pools'][0],out);pool={r['record_id']:r for r in profiles}
    all_ids=set();by={};sats={}
    for kind,rows in datasets.items():
        for r in rows:
            need(r['record_id'] not in all_ids,'global duplicate');all_ids.add(r['record_id'])
            if kind=='saturation-main':sats[r['m'],r['modulus']]=r
            else:by.setdefault((r['m'],r['modulus'],kind.removeprefix('signed-')),[]).append(r)
    scope=expected(plan)
    need(set(by)=={(m,M,kind) for m,M,K,kind in scope},'Subject family coverage')
    need(set(sats)=={(m,M) for m,M,K,kind in scope if kind=='main'} and len(pool)==873,'threshold/profile coverage')
    for m,M,K,kind in scope:
        f=family(m,M,K,kind=='main');block='confirmation' if kind=='main' and M in plan['blocks']['holdout_moduli'] else 'discovery' if kind!='zero' else 'control'
        def base(rid):return {'record_id':rid,'n':m,'m':m,'modulus':M,'domain':'residue_ring','quotient':'ordered','complete':True,'scope':'finite_residue_ring','guarantee_kind':'exact','block':block,'implementation_sha':manifest['implementation_sha'],'input_hash':manifest['input_hash']}
        pid=f'R32I-{M}-{m}';profile={**base(pid),'residues':f['residues'],'fibers':f['fibers'],'frontier':f['frontier'],'tau_plus':f['tau_plus'],'tau_exists':f['tau_exists'],'tau_all':f['tau_all'],'threshold_scope':'global_finite_ring' if kind=='main' else 'not_computed' if m else 'no_saturation_degree_zero'}
        need(pid in pool and same(pool[pid],profile),'exact image/fiber/frontier Subject '+pid)
        rows=by[m,M,kind];need(len(rows)==(K+1)*(K+2)//2,'all split count')
        need({(r['p'],r['q']) for r in rows}==set(f['table']),'split coverage')
        deltas=[]
        for r in rows:
            p,q=r['p'],r['q'];S=f['table'][p,q];pure=f['pure'][p+q];delta=len(S)-len(pure);deltas.append(delta)
            value={**base(f'R32S-{kind}-{M}-{m}-{p}-{q}'),'p':p,'q':q,'k':p+q,'image_id':pid,'residues':sorted(S),'residue_count':str(len(S)),'density_numerator':str(len(S)),'density_denominator':str(M),'density_approx':len(S)/M,'pure_count':str(len(pure)),'delta':delta,'symmetric_difference':sorted(S^pure),'same_density_different_set':len(S)==len(pure) and S!=pure,'full':len(S)==M,'negation_invariant':set(f['residues'])=={(-x)%M for x in f['residues']}}
            need(same(r,value),'exact signed row '+r['record_id'])
        if kind=='main':
            value={**base(f'R32T-{M}-{m}'),'image_id':pid,'tau_plus':f['tau_plus'],'tau_exists':f['tau_exists'],'tau_all':f['tau_all'],'exist_gap':f['tau_plus']-f['tau_exists'],'all_gap':f['tau_all']-f['tau_plus'],'maximum_increase_saved':max(deltas),'maximum_decrease_saved':max(0,-min(deltas)),'window_maximum_terms':K,'universal_upper':M-1}
            need(same(sats[m,M],value),'exact thresholds/minimality')
        if time.perf_counter()-start>seconds:raise TimeoutError('independent arithmetic deadline')
    need(len(all_ids)==manifest['total_rows']==plan['expected_primary_rows']<=50000,'total coverage')
    need(sum(p.stat().st_size for p in out.iterdir() if p.is_file())<=50000000,'saved-byte cap')
    return {'status':'PASS','total_rows':len(all_ids),'profiles':len(pool),'main_families':420,'scout_families':450,'control_families':3,'wall_seconds':time.perf_counter()-start,'max_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'arithmetic':'repeated multiplication and independent set DP; no producer imports','source_sha':manifest['implementation_sha'],'input_hash':manifest['input_hash']}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,required=True);ap.add_argument('--seconds',type=float,default=60);a=ap.parse_args();resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));print(json.dumps(verify(a.data,a.seconds)))
