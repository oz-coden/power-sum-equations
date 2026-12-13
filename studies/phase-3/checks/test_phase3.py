"""Finite differential and adversarial tests, independent replay as oracle."""
import copy,json,itertools,hashlib,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from powersum.v2 import Equation,Subject,FILTERS
from powersum.search import solve,ALGORITHMS,Limits,orbit_size,arithmetic_bound
from operations.search_runs import shards,check_coverage,run,atomic_write,digest
from verification.search_checker import enumerate_set,check

SHA='1'*40; HASH={'input':'2'*64}

class Phase3Tests(unittest.TestCase):
    def compare(self,s,algorithms=ALGORITHMS):
        oracle=None
        for algorithm in algorithms:
            r=solve(s,algorithm);self.assertTrue(r['complete'],r['stop_reason'])
            check(r,s.to_dict(),r['bounds'])
            if oracle is None:oracle=r['solutions']
            else:self.assertEqual(r['solutions'],oracle)
        return oracle

    def test_all_small_sign_splits_domains_quotients(self):
        for n,k,domain,quotient,c in itertools.product([0,1,2,3,4,6],range(5),['nonnegative','positive','integer'],['ordered','side','storage'],[-2,0,2]):
            for p in range(k+1):
                with self.subTest(n=n,p=p,q=k-p,c=c,domain=domain,quotient=quotient):
                    self.compare(Subject(Equation(n,p,k-p,c,domain),1))

    def test_height5_and_all_32_filters(self):
        for n,quotient in itertools.product([0,1,2,3,4,6],['ordered','side','storage']):
            self.compare(Subject(Equation(n,2,2,0),5,quotient))
        for mask in range(32):
            flags={f:bool(mask>>i&1) for i,f in enumerate(FILTERS)}
            for domain in ['positive','nonnegative','integer']:
                for quotient in ['ordered','side','storage']:
                    self.compare(Subject(Equation(mask%7,2,1,(mask%3)-1,domain),2,quotient,**flags))

    def test_duplicate_partial_sums(self):
        s=Subject(Equation(1,2,2,0),4)
        r=self.compare(s);self.assertEqual(len(r),85)
        for algorithm in ['mitm_hash','mitm_sort']:
            s=Subject(Equation(0,2,2,0),3);self.assertEqual(len(solve(s,algorithm)['solutions']),256)

    def test_orbit_weights_repeated_bases(self):
        self.assertEqual(orbit_size((0,0,1),(2,2)),3)
        self.assertEqual(orbit_size((0,1,2),(3,4)),12)
        s=Subject(Equation(2,2,2,0),3,'side');r=solve(s,'symmetric')
        ordered=sum(orbit_size(*[tuple(map(int,a)) for a in w]) for w in r['solutions'])
        self.assertEqual(ordered,len(solve(Subject(s.equation,3))['solutions']))

    def test_empty_zero_and_zero_power(self):
        for n in [0,1,6,64]:
            for domain in ['positive','nonnegative','integer']:
                self.assertEqual(len(self.compare(Subject(Equation(n,0,0,0,domain),0))),1)
                self.assertEqual(len(self.compare(Subject(Equation(n,0,0,0,domain),0,nonzero=True))),0)
        self.assertEqual(len(self.compare(Subject(Equation(0,1,0,1),0))),1)
        self.assertEqual(len(self.compare(Subject(Equation(0,1,0,0),0))),0)

    def test_pruning_does_not_multiply_independent_rates(self):
        s=Subject(Equation(2,2,1,3),5)
        a=solve(s,'modular_dfs',moduli=[4,8]);b=solve(s,'direct')
        self.assertEqual(a['solutions'],b['solutions']);self.assertGreater(int(a['pruned_leaves']),0)
        check(a,s.to_dict(),a['bounds'])

    def test_modes_and_incomplete_guarantees(self):
        s=Subject(Equation(2,1,1,0),4)
        for mode in ['exists','one']:
            r=solve(s,mode=mode);self.assertFalse(r['complete']);self.assertEqual(r['guarantee']['upper'],None)
            self.assertEqual(r['stop_reason'],'solution_found');check(r,s.to_dict(),r['bounds'])
        for mode in ['count','minimum','all']:self.assertTrue(solve(s,mode=mode)['complete'])
        r=solve(Subject(Equation(2,1,0,-1),2),mode='exists');self.assertEqual(r['existence'],'no')

    def test_all_stop_limits_and_cancellation(self):
        s=Subject(Equation(2,2,1,0),4)
        for algorithm in ALGORITHMS:
            for limits,reason in [(Limits(work=0),'candidate_limit'),(Limits(seconds=0),'time_limit'),(Limits(entries=0),'resource_limit')]:
                r=solve(s,algorithm,limits=limits);self.assertFalse(r['complete']);self.assertEqual(r['stop_reason'],reason)
                check(r,s.to_dict(),r['bounds'])
            r=solve(s,algorithm,cancel=lambda:True);self.assertEqual(r['stop_reason'],'user_interrupt')

    def test_reject_malformed_and_unsupported(self):
        s=Subject(Equation(2,1,1,0),4)
        for kw in [{'algorithm':'unknown'},{'moduli':[True]},{'moduli':[4,4]},{'bounds':[[True,2],[0,4]]},{'bounds':[[0,5],[0,4]]},{'mode':'exact-ish'},{'limits':False},{'limits':0},{'limits':Limits(work=True)},{'limits':Limits(seconds=float('nan'))}]:
            with self.assertRaises(ValueError):solve(s,**kw)
        for x in [Subject(Equation(65,1,0)),Subject(Equation(2,1,0),10**10000),Subject(Equation(1,9,0),0),Subject(Equation(2,2,2),100)]:
            with self.assertRaises(ValueError):solve(x)

    def test_large_integer_and_width_boundary(self):
        for n in [0,1,11,64]:
            s=Subject(Equation(n,2,1,2**n),2);self.compare(s)
            b=arithmetic_bound(s);self.assertLessEqual(abs(2*2**n),int(b['sum_abs']))
        s=Subject(Equation(64,1,0,2**64),2);self.assertGreater(int(s.equation.c),2**53)
        self.assertEqual(solve(s,'mitm_hash')['solutions'],[[['2'],[]]])

    def test_coverage_gaps_overlaps_empty_endpoints(self):
        for s in [Subject(Equation(2,2,1),3),Subject(Equation(1,0,0),0),Subject(Equation(2,1,1,0,'positive'),0),Subject(Equation(2,1,1,0,'integer'),2)]:
            for w in [1,2,9]:self.assertTrue(check_coverage(s,shards(s,w))['valid'])
        s=Subject(Equation(2,2,1),4);parts=shards(s,2)
        for bad in [parts[:-1],parts+[parts[0]],parts[1:]]:
            with self.assertRaises(ValueError):check_coverage(s,bad)
        bad=copy.deepcopy(parts);bad[1]['bounds'][0][0]-=1
        with self.assertRaises(ValueError):check_coverage(s,bad)

    def test_partition_solution_union_quotients(self):
        for quotient in ['ordered','side','storage']:
            s=Subject(Equation(2,2,2),3,quotient);expected=solve(s)['solutions']
            for algorithm in ALGORITHMS:
                actual=[]
                for p in shards(s,1):
                    r=solve(s,algorithm,bounds=p['bounds']);check(r,s.to_dict(),p['bounds']);actual.extend(r['solutions'])
                self.assertEqual(sorted(actual),expected)

    def test_interrupt_resume_every_shard_and_binding(self):
        s=Subject(Equation(2,2,2),3,'storage')
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'check.json'
            for stops in [0,1,1,1,1,1]:
                out=run(s,path,implementation_sha=SHA,input_hashes=HASH,width=1,stop_after=stops)
            self.assertTrue(out['complete'])
            actual=sorted(w for r in out['completed'] for w in r['solutions'])
            self.assertEqual(actual,solve(s)['solutions'])
            for kwargs in [{'implementation_sha':'3'*40},{'input_hashes':{'input':'4'*64}},{'algorithm':'direct'},{'width':2}]:
                args={'implementation_sha':SHA,'input_hashes':HASH,'width':1,**kwargs}
                with self.assertRaises(ValueError):run(s,path,**args)
            value=json.loads(path.read_text());value['completed'][0]['solutions']=[];path.write_text(json.dumps(value))
            with self.assertRaises(ValueError):run(s,path,implementation_sha=SHA,input_hashes=HASH,width=1)

    def test_mid_shard_discard_exception_and_atomicity(self):
        s=Subject(Equation(2,2,1),3)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'c.json'
            out=run(s,p,implementation_sha=SHA,input_hashes=HASH,limits=Limits(work=0));self.assertEqual(out['completed'],[])
            with patch('operations.search_runs.solve',side_effect=RuntimeError('injected')):
                with self.assertRaises(RuntimeError):run(s,p,implementation_sha=SHA,input_hashes=HASH,limits=Limits(work=0))
            self.assertEqual(json.loads(p.read_text())['stop_reason'],'exception')
            atomic_write(p,{'old':True});before=p.read_bytes()
            def crash():raise RuntimeError('before replace')
            with self.assertRaises(RuntimeError):atomic_write(p,{'new':True},before_replace=crash)
            self.assertEqual(p.read_bytes(),before);self.assertFalse(list(Path(tmp).glob('*.tmp')))
        # Abort during actual prefix expansion, discard that unfinished shard,
        # then resume with identical configuration and compare the full set.
        for stop_tick in [2,7,19,43]:
            with tempfile.TemporaryDirectory() as tmp:
                path=Path(tmp)/'mid.json';calls=[0]
                def interrupted():
                    calls[0]+=1
                    if calls[0]>=stop_tick:raise KeyboardInterrupt()
                    return False
                partial=run(s,path,implementation_sha=SHA,input_hashes=HASH,width=1,cancel=interrupted)
                self.assertFalse(partial['complete'])
                self.assertEqual(partial['stop_reason'],'user_interrupt')
                final=run(s,path,implementation_sha=SHA,input_hashes=HASH,width=1)
                self.assertTrue(final['complete'])
                actual=sorted(w for r in final['completed'] for w in r['solutions'])
                self.assertEqual(actual,solve(s)['solutions'])

    def test_tampered_results_rejected(self):
        s=Subject(Equation(1,2,1),2);r=solve(s)
        for mutate in [lambda z:z['solutions'].pop(),lambda z:z.update(complete=True,stop_reason='time_limit'),lambda z:z['guarantee'].update(upper='999'),lambda z:z.update(candidate_total='0'),lambda z:z['subject']['equation'].update(c='1'),lambda z:z['solutions'].append(z['solutions'][0])]:
            bad=copy.deepcopy(r);mutate(bad)
            with self.assertRaises(ValueError):check(bad,s.to_dict(),r['bounds'])

    def test_easy_inverse_dominance_control(self):
        from powersum.easy_inverse import recover
        for n in [4,5,11,12,13,17,18,64]:
            for z in itertools.combinations_with_replacement(range(5),3):
                self.assertEqual(recover(sum(a**n for a in z),n,3,4),z)
        with self.assertRaises(ValueError):recover(10,2,3,4)
        self.assertIsNone(recover(2,11,1,4))

    def test_existing_mathematical_map_agrees_with_search(self):
        from powersum.maps import query
        for n,p,q,c in itertools.product([0,1,2,3,6],range(3),range(2),[-1,0,1]):
            for quotient in ['ordered','side','storage']:
                subject=Subject(Equation(n,p,q,c),3,quotient)
                record=query(subject);result=solve(subject,'mitm_hash')
                self.assertEqual(record['guarantee']['lower'],result['guarantee']['lower'])
                self.assertEqual(record['guarantee']['upper'],result['guarantee']['upper'])
                self.assertEqual(record['existence'],result['existence'])

    def test_extension_dependencies_and_cycle_rejection(self):
        from verification.phase3_dependencies import query
        from verification.dependencies import closure
        result=query(['T212'])
        self.assertIn('T302',result['affected_nodes_union'])
        self.assertIn('C096',result['affected_nodes_union'])
        with self.assertRaises(ValueError):closure([{'id':'A','dependencies':['B']},{'id':'B','dependencies':['A']}],[])
