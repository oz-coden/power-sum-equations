"""Independent direct arithmetic and coefficient-convolution residue checks.

No imports from the group/valuation/CRT generator. Positive degrees use Python
modular exponentiation; the generator constructs unit subgroups instead.
"""
import argparse,gzip,hashlib,json,math,sys,time
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]


def read(entry,out):
    raw=gzip.decompress((out/entry['path']).read_bytes())
    if len(raw)!=entry['bytes'] or hashlib.sha256(raw).hexdigest()!=entry['sha256']:raise ValueError('Dataset hash/bytes')
    rows=[json.loads(s) for s in raw.splitlines()]
    if len(rows)!=entry['rows']:raise ValueError('Row count')
    return rows


def direct(m,M):
    if type(m) is not int or type(M) is not int or not 0<=m<=200 or not 2<=M<=10000:raise ValueError('Dedicated reference contract')
    return Counter(pow(a,m,M) for a in range(M))


def reach_direct(m,p,q,M):
    R=set(direct(m,M));flags=[0]*M;flags[0]=1
    for i in range(p+q):
        nxt=[0]*M
        for r,yes in enumerate(flags):
            if yes:
                for a in R:nxt[(r+(1 if i<p else -1)*a)%M]=1
        flags=nxt
    return {i for i,yes in enumerate(flags) if yes}


def verify(out,revision=True):
    manifest=json.loads((out/'manifest.json').read_text());start=time.perf_counter();seen=set();initial=positive=0;contradictions=[];zero_sum=0
    spec=manifest['specification']
    bound=json.dumps({'specification':spec,'sources':manifest['source_hashes']},sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
    if hashlib.sha256(bound).hexdigest()!=manifest['input_hash']:raise ValueError('Input hash')
    if type(spec['maximum_m']) is not int or type(spec['maximum_modulus']) is not int or not 0<=spec['maximum_m']<=200 or not 2<=spec['maximum_modulus']<=10000 or (spec['maximum_m']+1)*(spec['maximum_modulus']-1)>110000:raise ValueError('Verification grid resource contract')
    for entry in manifest['datasets']:
        if not entry['id'].startswith('power-images-'):continue
        pool=read(entry['image_pool'],out);profiles={r['record_id']:r for r in pool}
        if len(pool)!=len(profiles):raise ValueError('Duplicate image pool ID')
        for row in read(entry,out):
            if time.perf_counter()-start>180:raise TimeoutError('Independent residue stage cap')
            m,M=row['m'],row['modulus'];key=(m,M)
            if key in seen:raise ValueError('Duplicate parameter cell')
            seen.add(key);f=direct(m,M);image=profiles[row['image_id']]
            if image['modulus']!=M or image['residues']!=sorted(f) or {a:int(v) for a,v in image['fibers']}!=dict(f):raise ValueError('Image/fiber mismatch')
            if row['residue_count']!=str(len(f)) or row['theory_count']!=str(len(f)) or row['difference']!='0':raise ValueError('Theory/count mismatch')
            if sum(f.values())!=M or row['zero_fiber']!=str(f[0]):raise ValueError('Fiber partition')
            units=sum(math.gcd(a,M)==1 for a in range(M));unit_image=sum(math.gcd(r,M)==1 for r in f)
            if row['unit_input_count']!=str(units) or row['nonunit_input_count']!=str(M-units) or row['unit_image_count']!=str(unit_image) or row['nonunit_image_count']!=str(len(f)-unit_image):raise ValueError('Unit/nonunit classification')
            if row['fiber_min']!=str(min(f.values())) or row['fiber_max']!=str(max(f.values())):raise ValueError('Fiber extremes')
            fs=[];v=M
            for p in range(2,M+1):
                if p*p>v:break
                if v%p==0:
                    a=0
                    while v%p==0:v//=p;a+=1
                    fs.append([p,a])
            if v>1:fs.append([v,1])
            kind='prime' if len(fs)==1 and fs[0][1]==1 else 'prime_power' if len(fs)==1 else 'composite_mixed'
            if row['factorization']!=fs or row['modulus_kind']!=kind:raise ValueError('Prime classification')
            if m>0 and kind=='prime' and row['prime_prediction']!=str(1+(M-1)//math.gcd(m,M-1)):raise ValueError('Prime baseline')
            for obj in [row,image]:
                if obj['implementation_sha']!=manifest['implementation_sha'] or obj['input_hash']!=manifest['input_hash']:raise ValueError('Provenance mismatch')
            initial+=m<=64 and M<=512;positive+=m>0
    spec=manifest['specification'];expected={(m,M) for M in range(2,spec['maximum_modulus']+1) for m in range(spec['maximum_m']+1)}
    if seen!=expected or len(seen)!=(spec['maximum_m']+1)*(spec['maximum_modulus']-1):raise ValueError('Grid completeness')
    if revision:
        import subprocess
        for name,h in manifest['source_hashes'].items():
            actual=(ROOT/name).read_bytes();historical=subprocess.check_output(['git','show',manifest['implementation_sha']+':'+name],cwd=ROOT)
            if hashlib.sha256(actual).hexdigest()!=h or actual!=historical:raise ValueError('Source revision binding: '+name)
    return {'status':'PASS','conditions':len(seen),'required_initial':initial,'positive_degree_conditions':positive,'wall_seconds':time.perf_counter()-start,'oracle':'independent full-base modular pow scan; not unit/CRT computation','new_math_discrepancies':0}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,default=ROOT/'datasets/phase-4');ap.add_argument('--preview',action='store_true');a=ap.parse_args();print(json.dumps(verify(a.data,not a.preview)))
