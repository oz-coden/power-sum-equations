"""Finite proof auxiliaries and hypotheses: exact CRT sets/frontiers, not global proofs."""
import gzip,hashlib,json,math
from collections import Counter,defaultdict
from pathlib import Path
from verification.r3_002_checker import verify
ROOT=Path(__file__).resolve().parents[1]
def rows(name,directory='r3-002'):
    return [json.loads(x) for x in gzip.decompress((ROOT/'datasets'/directory/(name+'.jsonl.gz')).read_bytes()).splitlines()]
def factors(M):
    result=[];p=2
    while p*p<=M:
        power=1
        while M%p==0:M//=p;power*=p
        if power>1:result.append(power)
        p+=1
    if M>1:result.append(M)
    return result

def check():
    verify(ROOT/'datasets/r3-002');profiles={(r['m'],r['modulus']):r for r in rows('profiles')};sat=rows('saturation-main');table={(r['m'],r['modulus'],r['p'],r['q']):r for r in rows('signed-main')};counts=Counter();examples={};p07=0
    for t in sat:
        m,M=t['m'],t['modulus'];f=profiles[m,M];R=set(f['residues']);a=0;n=M
        while n%2==0:n//=2;a+=1
        if n==1 and m%2==0:
            if m==2:want=(1,)*3 if a==1 else (3,)*3 if a==2 else (4,3,4)
            elif m==4:want=(2**a-1,)*3 if a<=4 else (15,)*3
            else:
                v=(m&-m).bit_length()-1;s=v+2;want=(2**a-1,)*3 if a<=s else (2**s,2**s-1,2**s)
            assert (t['tau_plus'],t['tau_exists'],t['tau_all'])==want;counts['P07_two_power_'+t['block']]+=1;p07+=1
        a=0;n=M
        while n%3==0:n//=3;a+=1
        if n==1 and m%2==0:
            n=m;v=0
            while n%3==0:n//=3;v+=1
            s=v+1;want=(3**a-1,)*3 if a<=s else (3**s,3**s-1,3**s)
            assert (t['tau_plus'],t['tau_exists'],t['tau_all'])==want;counts['P07_three_power_'+t['block']]+=1;p07+=1
        for B in range(2,M+1):
            if M%B==0 and R=={0}|set(range(1,M,B)):
                h=M//B;want=(B,max(2,B-1),B) if h>1 else (B-1,)*3
                assert (t['tau_plus'],t['tau_exists'],t['tau_all'])==want;counts['P03_'+t['block']]+=1;break
        fs=factors(M)
        if len(fs)>1:
            local=[profiles[m,u] for u in fs]
            assert t['tau_plus']==max(r['tau_plus'] for r in local)
            assert t['tau_all']==max(r['tau_all'] for r in local)
            qmin=lambda r,p:0 if p>=r['tau_plus'] else r['frontier'][p][1]
            assert f['frontier']==[[p,max(qmin(c,p) for c in local)] for p in range(t['tau_plus']+1)]
            counts['CRT_frontiers_'+t['block']]+=1
            for k in range(11):
                for p in range(k+1):
                    q=k-p;global_set=table[m,M,p,q]['residues'];local_sets=[set(table[m,u,p,q]['residues']) for u in fs]
                    assert global_set==[x for x in range(M) if all(x%u in S for u,S in zip(fs,local_sets))]
                    counts['CRT_exact_sets_'+t['block']]+=1
    # A known MSTD example, not a power-residue image. Published construction,
    # eight elements only; outside the experimental primary-table allocation.
    A={0,2,3,4,7,11,12,14};A={(x-2)%61 for x in A};plus=sorted({(x+y)%61 for x in A for y in A});minus=sorted({(x-y)%61 for x in A for y in A});assert len(plus)==26 and len(minus)==25 and {0,1}<=A
    old={(r['m'],r['modulus'],r['p'],r['q']) for r in rows('signed-wide','r3-001')};all_signed=rows('signed-main')+rows('signed-scout')+rows('signed-zero');overlap=sum((r['m'],r['modulus'],r['p'],r['q']) in old for r in all_signed)
    registry=json.loads((ROOT/'research/r3-002/result-registry.json').read_text());nodes={n['id']:n for n in registry['nodes']};done=set();active=set()
    assert len(nodes)==len(registry['nodes']), 'duplicate ID'
    def visit(n):
        if n in registry['imported_ids']:return
        assert n in nodes and n not in active
        if n in done:return
        active.add(n)
        for dep in nodes[n]['dependencies']:visit(dep)
        active.remove(n);done.add(n)
    for n in nodes:visit(n)
    result={'status':'PASS','proof_auxiliaries':dict(counts),'new_local_nodes':len(nodes),'P07_families':p07,'signed_rows_overlapping_prior_R3_001_Subjects':overlap,'overlap_notice':'prior observations, not new blind Subjects; older Phase3/4 overlap also possible','counterexamples':[{'id':'R3-002-CE01','refutes':'R3-002-H03','m':4,'M':8,'R':[0,1],'plus':[0,1,2],'minus':[0,1,7],'record_ids':['R32S-main-8-4-2-0','R32S-main-8-4-1-1']},{'id':'R3-002-CE02','kind':'known MSTD example after translation, NOT a power-residue counterexample','M':61,'A':sorted(A),'plus':plus,'minus':minus,'source':'R3-002-R01, introduction example'}],'scope':'finite auxiliaries and implementation checks; normal proofs in mathematics.md and valuation-gap.md; no novelty or global integer solvability claim'}
    return result
if __name__=='__main__':print(json.dumps(check(),ensure_ascii=False))
