#!/usr/bin/env python3
"""Small, complete, reproducible comparison; never starts cloud resources."""
import argparse
import csv
import hashlib
import itertools as it
import json
import os
import platform
import resource
import subprocess
import sys
import time
import tracemalloc
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from powersum.model import Equation,box_values,reference_solutions,count_solutions
from powersum.modular import generate,request_for,passes_congruences,sixth_structure_certificate
from verification.certificate_checker import check

CASES=[
    ('empty',Equation(2,0,0)),('degree-zero',Equation(0,1,1)),
    ('linear',Equation(1,2,1)),('fixed-square',Equation(2,1,0,4)),
    ('pythagorean',Equation(2,2,1)),('matched-diagonal',Equation(2,1,1)),
    ('fermat-cubic',Equation(3,2,1)),('equal-cubes',Equation(3,2,2)),
    ('equal-fourth',Equation(4,2,2)),('sixth-five-one',Equation(6,5,1)),
    ('sixth-fermat',Equation(6,2,1)),('nonzero-cubic',Equation(3,2,1,1)),
    ('positive-fixed',Equation(2,3,0,3)),('cubic-local-obstruction',Equation(3,3,0,4)),
    ('four-squares',Equation(2,4,0,7)),('signed-cubic',Equation(3,2,1,3,'integer')),
]


def run_case(label,eq,height):
    vals=box_values(eq,height)
    total=len(vals)**eq.k
    if total>1_000_000: raise RuntimeError('Small-experiment candidate cap')
    generation_ns=checking_ns=0
    for m in [7,8,9]:
        req=request_for(eq,m)
        started=time.perf_counter_ns();cert=generate(req);generation_ns+=time.perf_counter_ns()-started
        started=time.perf_counter_ns();check(cert,req);checking_ns+=time.perf_counter_ns()-started
    tracemalloc.start()
    started=time.perf_counter_ns();cpu_start=time.process_time_ns()
    solutions=reference_solutions(eq,height)
    exact_ns=time.perf_counter_ns()-started
    counts=count_solutions(eq,solutions)
    singles={str(m):0 for m in [7,8,9]};joint=0
    screened=set()
    started=time.perf_counter_ns()
    for z in it.product(vals,repeat=eq.k):
        x,y=z[:eq.p],z[eq.p:]
        flags=[passes_congruences(eq,x,y,[m]) for m in [7,8,9]]
        for m,yes in zip([7,8,9],flags): singles[str(m)]+=int(yes)
        if all(flags):
            joint+=1
            if eq.is_solution(x,y): screened.add((x,y))
    filter_ns=time.perf_counter_ns()-started
    if screened!=solutions: raise RuntimeError('Congruence composition lost or invented a solution')
    _,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
    row={'experiment_id':f'EXP-P1-{label}-H{height}', 'case':label,'n':str(eq.n),'p':str(eq.p),'q':str(eq.q),
         'c':str(eq.c),'domain':eq.domain,'height':str(height),'labels':eq.labels(),
         'ordered_candidates':str(total),'single_modulus_passes':{m:str(v) for m,v in singles.items()},
         'joint_passes':str(joint),'joint_survival_fraction':f'{joint}/{total}',
         'counts':{k:str(v) for k,v in counts.items()},
         'generation_ns':str(generation_ns),'certificate_check_ns':str(checking_ns),
         'baseline_exact_search_ns':str(exact_ns),'filter_and_exact_checks_ns':str(filter_ns),
         'cpu_ns':str(time.process_time_ns()-cpu_start),'peak_traced_python_bytes':str(peak),
         'completeness':'complete_box','comparison':'ordered full box, all solution classes retained',
         'solutions':[[list(map(str,x)),list(map(str,y))] for x,y in sorted(solutions)]}
    return row


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,default=ROOT/'datasets/phase-1')
    args=parser.parse_args();args.output_dir.mkdir(parents=True,exist_ok=True)
    revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    paths=sorted(list((ROOT/'powersum').glob('*.py'))+[Path(__file__),ROOT/'verification/certificate_checker.py'])
    input_hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    rows=[run_case(label,eq,height) for label,eq in CASES for height in [2,4,8]]
    # Fixed complete period shows dependent filters; do not multiply their survival rates.
    eq=Equation(1,1,0,0)
    composition={'mod2':sum(passes_congruences(eq,(a,),(),[2]) for a in range(1,9)),
                 'mod4':sum(passes_congruences(eq,(a,),(),[4]) for a in range(1,9)),
                 'joint':sum(passes_congruences(eq,(a,),(),[2,4]) for a in range(1,9)), 'candidates':8}
    # Different application orders retain the same set but do different numbers of checks.
    order_rows=[]
    eq=Equation(2,2,1)
    for order in it.permutations([7,8,9]):
        checks=passed=0;start=time.perf_counter_ns()
        for z in it.product(range(1,17),repeat=3):
            for m in order:
                checks+=1
                if not passes_congruences(eq,z[:2],z[2:],[m]): break
            else: passed+=1
        order_rows.append({'order':list(order),'predicate_evaluations':checks,'passes':passed,'nanoseconds':str(time.perf_counter_ns()-start)})
    if len({r['passes'] for r in order_rows})!=1: raise RuntimeError('Order changed candidate set size')
    certificates={}
    for m in [7,8,9,504]:
        req=request_for(Equation(6,5,1),m,primitive=True)
        cert=generate(req);certificates[f'sixth-mod{m}']={'request':req,'certificate':cert,'verification':check(cert,req)}
    req=request_for(Equation(3,3,0,4),9)
    cert=generate(req);certificates['three-cubes-mod9']={'request':req,'certificate':cert,'verification':check(cert,req)}
    cert=sixth_structure_certificate();certificates['sixth-structure']={'request':cert['request'],'certificate':cert,'verification':check(cert,cert['request'])}
    certdir=args.output_dir/'certificates';certdir.mkdir(exist_ok=True)
    for label,record in certificates.items():
        (certdir/f'{label}.json').write_text(json.dumps(record,indent=2)+'\n')
    report={'schema_version':'1','executed_at_utc':datetime.now(timezone.utc).isoformat(),
            'implementation_commit':revision,'source_sha256':input_hashes,
            'python':platform.python_version(),'platform':platform.platform(),'logical_cpus':os.cpu_count(),
            'algorithm':'complete Cartesian reference and complete congruence-filtered Cartesian reference',
            'random_seed':None,'cloud_resources_used':False,'measured_cloud_cost':'0',
            'count_convention':'ordered; side/storage orbits and predicates reported separately',
            'moduli':[7,8,9],'timing_repetitions':1,'tracemalloc_enabled':True,
            'peak_process_rss_bytes':str(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024)),
            'rows':rows,'dependent_modulus_example':composition,'application_order':order_rows,
            'limitations':['small complete boxes only','single-run instrumentation-dependent timings',
                           'Python traced memory excludes native/runtime allocations','no generic solver or unknown-region coverage claim']}
    (args.output_dir/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
    csvrows=[]
    for row in rows:
        flat={k:v for k,v in row.items() if k not in ['labels','counts','single_modulus_passes','solutions']}
        flat.update({'count_'+k:v for k,v in row['counts'].items()})
        flat.update({'pass_mod'+k:v for k,v in row['single_modulus_passes'].items()})
        csvrows.append(flat)
    with (args.output_dir/'comparison.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(csvrows[0]),lineterminator='\n');writer.writeheader();writer.writerows(csvrows)
    print(json.dumps({'status':'PASS','complete_cases':len(rows),'certificates':len(certificates),
                      'ordered_candidates':sum(int(row['ordered_candidates']) for row in rows),
                      'implementation_commit':revision}))


if __name__=='__main__': main()
