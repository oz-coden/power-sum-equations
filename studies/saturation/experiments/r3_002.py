"""Frozen R3-002 experiment with bounded calibration, producer and independent checker."""
import argparse,csv,gzip,hashlib,io,json,os,platform,resource,subprocess,sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from powersum.r3_additive import compute,members
SOURCES=['powersum/r3_additive.py','experiments/r3_002.py','verification/r3_002_checker.py','research/r3-002/plan.json','research/r3-002/hypothesis-freeze.json']
def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def write(out,name,rows):
    raw=b''.join(canonical(r)+b'\n' for r in rows);packed=gzip.compress(raw,mtime=0);(out/(name+'.jsonl.gz')).write_bytes(packed)
    fields=list(rows[0]);buf=io.StringIO();writer=csv.DictWriter(buf,fieldnames=fields,lineterminator='\n');writer.writeheader()
    for r in rows:writer.writerow({k:json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(list,dict,bool)) or v is None else str(v) for k,v in r.items()})
    csvraw=buf.getvalue().encode();(out/(name+'.csv.gz')).write_bytes(gzip.compress(csvraw,mtime=0))
    return {'id':name,'path':name+'.jsonl.gz','csv':name+'.csv.gz','fields':fields,'rows':len(rows),'bytes':len(raw),'compressed_bytes':len(packed),'sha256':sha(raw),'csv_sha256':sha(csvraw)}
def calibration(plan):
    from verification.r3_002_checker import family
    values=[];start=time.perf_counter()
    for s in plan['calibration']['families']:
        t=time.perf_counter();a=compute(s['m'],s['M'],10);b=family(s['m'],s['M'],10)
        if a['frontier']!=b['frontier'] or members(a['R'],s['M'])!=b['residues']:raise ValueError('calibration disagreement')
        values.append({**s,'wall_seconds':time.perf_counter()-t,'tau_plus':a['tau_plus'],'image_count':a['R'].bit_count()})
    # Empirical quadratic work projection, calibrated at the two larger pilot
    # families. It is a gate estimate, not a proof of an asymptotic cost bound.
    rate=max(v['wall_seconds']/v['M']**2 for v in values if v['M']>=81)
    weight=sum(M*M for M in plan['main']['moduli'] for _ in plan['main']['degrees'])
    projection=1.5*(rate*weight+plan['expected_primary_rows']*0.00005)
    if time.perf_counter()-start>5 or projection>55:raise TimeoutError('calibration resource gate')
    return {'status':'PASS','families':values,'wall_seconds':time.perf_counter()-start,'projected_formal_seconds':projection,'projection_rule':'1.5*(max larger-pilot joint seconds/M^2 * sum main M^2 + primary_rows*0.00005); estimate only'}
def produce(out):
    start=time.perf_counter();out.mkdir();plan=json.loads((ROOT/'research/r3-002/plan.json').read_text());head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();sources={p:sha((ROOT/p).read_bytes()) for p in SOURCES}
    for p,h in sources.items():
        if sha(subprocess.check_output(['git','show',head+':'+p],cwd=ROOT))!=h:raise ValueError('commit generation sources before formal run: '+p)
    specification={'version':'r3-002-1','plan':plan};input_hash=sha(canonical({'specification':specification,'sources':sources}));profiles=[];tables={'signed-main':[],'saturation-main':[],'signed-scout':[],'signed-zero':[]}
    scope=[(m,M,10,'main') for M in plan['main']['moduli'] for m in plan['main']['degrees']]+[(m,M,4,'scout') for M in range(2,101) if M not in plan['main']['moduli'] for m in plan['scout']['degrees']]+[(0,M,10,'zero') for M in plan['zero_controls']['moduli']]
    for m,M,K,kind in scope:
        f=compute(m,M,K,kind=='main');block='confirmation' if kind=='main' and M in plan['blocks']['holdout_moduli'] else 'control' if kind=='zero' else 'discovery'
        def base(rid):return {'record_id':rid,'n':m,'m':m,'modulus':M,'domain':'residue_ring','quotient':'ordered','complete':True,'scope':'finite_residue_ring','guarantee_kind':'exact','block':block,'implementation_sha':head,'input_hash':input_hash}
        pid=f'R32I-{M}-{m}';profiles.append({**base(pid),'residues':members(f['R'],M),'fibers':f['fibers'],'frontier':f['frontier'],'tau_plus':f['tau_plus'],'tau_exists':f['tau_exists'],'tau_all':f['tau_all'],'threshold_scope':'global_finite_ring' if kind=='main' else 'no_saturation_degree_zero' if m==0 else 'not_computed'})
        deltas=[]
        for (p,q),S in f['table'].items():
            pure=f['pure'][p+q];delta=S.bit_count()-pure.bit_count();deltas.append(delta)
            tables['signed-'+kind].append({**base(f'R32S-{kind}-{M}-{m}-{p}-{q}'),'p':p,'q':q,'k':p+q,'image_id':pid,'residues':members(S,M),'residue_count':str(S.bit_count()),'density_numerator':str(S.bit_count()),'density_denominator':str(M),'density_approx':S.bit_count()/M,'pure_count':str(pure.bit_count()),'delta':delta,'symmetric_difference':members(S^pure,M),'same_density_different_set':S.bit_count()==pure.bit_count() and S!=pure,'full':S.bit_count()==M,'negation_invariant':members(f['R'],M)==sorted((-x)%M for x in members(f['R'],M))})
        if kind=='main':tables['saturation-main'].append({**base(f'R32T-{M}-{m}'),'image_id':pid,'tau_plus':f['tau_plus'],'tau_exists':f['tau_exists'],'tau_all':f['tau_all'],'exist_gap':f['tau_plus']-f['tau_exists'],'all_gap':f['tau_all']-f['tau_plus'],'maximum_increase_saved':max(deltas),'maximum_decrease_saved':max(0,-min(deltas)),'window_maximum_terms':K,'universal_upper':M-1})
    entries=[write(out,name,rows) for name,rows in tables.items()];pool=write(out,'profiles',profiles)
    for e in entries:e['image_pool']=pool
    result={'schema_version':'r3-002-1','specification':specification,'implementation_sha':head,'source_hashes':sources,'input_hash':input_hash,'complete':True,'stop_reason':'complete_fixed_plan','datasets':entries,'auxiliary_pools':[pool],'total_rows':sum(e['rows'] for e in entries),'generation':{'wall_seconds':time.perf_counter()-start,'max_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss},'environment':{'python':platform.python_version(),'platform':platform.platform()}}
    if result['total_rows']!=plan['expected_primary_rows'] or sum(p.stat().st_size for p in out.iterdir())>50000000:raise ValueError('row/byte cap')
    (out/'manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');return {'status':'PASS','rows':result['total_rows'],**result['generation']}
def limit():resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
def execute(output):
    if output.exists():raise ValueError('refuse to replace an existing result directory')
    plan=json.loads((ROOT/'research/r3-002/plan.json').read_text());started=time.perf_counter();measurements=[]
    def run(command,cap):
        remaining=60-(time.perf_counter()-started)
        if remaining<=0:raise TimeoutError('joint60-second cap')
        r=subprocess.run(command,cwd=ROOT,capture_output=True,text=True,timeout=min(remaining,cap),preexec_fn=limit)
        if r.returncode:raise RuntimeError(r.stderr or r.stdout)
        return json.loads(r.stdout)
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='r3-002-',dir=output.parent) as td:
        temp=Path(td)/'data'
        pilot=run([sys.executable,__file__,'--worker','pilot'],5);measurements.append({'stage':'calibration','result':pilot})
        generated=run([sys.executable,__file__,'--worker','produce','--output',str(temp)],55);measurements.append({'stage':'generation','result':generated})
        verified=run([sys.executable,str(ROOT/'verification/r3_002_checker.py'),'--data',str(temp),'--seconds',str(max(0.1,60-(time.perf_counter()-started)))],60);measurements.append({'stage':'independent_check','result':verified})
        result={'status':'PASS','complete':True,'stop_reason':'complete_fixed_plan','joint_wall_seconds':time.perf_counter()-started,'limits':plan['limits'],'measurements':measurements,'source_sha':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'assessment':'implementation-owner execution with separate arithmetic paths, not independent audit'}
        (temp/'execution.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
        size=sum(p.stat().st_size for p in temp.iterdir())
        if time.perf_counter()-started>60 or size>50000000:raise ValueError('joint resource cap')
        os.replace(temp,output);return {**result,'saved_bytes':size}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=ROOT/'datasets/r3-002');ap.add_argument('--worker',choices=['pilot','produce']);a=ap.parse_args();limit()
    if a.worker=='pilot':r=calibration(json.loads((ROOT/'research/r3-002/plan.json').read_text()))
    elif a.worker=='produce':r=produce(a.output)
    else:r=execute(a.output)
    print(json.dumps(r))
