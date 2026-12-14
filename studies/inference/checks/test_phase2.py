"""Independent finite checks of v2 definitions, maps, inference and legacy input fixes."""
import copy,itertools as it,json,math,subprocess,sys,tempfile,unittest
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from powersum import v2
from powersum.v2 import Equation as E,Subject as S,FILTERS
from powersum.maps import query,merge_guarantees,guarantee,invalidate_dependents
from powersum.map_views import slice_map,markdown
from powersum.local_v2 import request_for,generate,options
from operations.inference import node,certificate,bounded_propagation
from verification.subject_contract import power,verify_witness,parse_subject
from verification.local_v2_checker import check as local_check
from verification.inference_checker import check as inference_check
from verification.map_checker import check as map_check,direct
from powersum import modular as old_modular
from powersum.model import Equation as E1
from verification.certificate_checker import check as old_check


def oracle(e,H):
    vals=range(1,H+1) if e.domain=='positive' else range(H+1) if e.domain=='nonnegative' else range(-H,H+1)
    found=set()
    def rec(prefix,total):
        if len(prefix)==e.k:
            if total==e.c:found.add((prefix[:e.p],prefix[e.p:]))
            return
        sign=1 if len(prefix)<e.p else -1
        for z in vals:rec(prefix+(z,),total+sign*power(z,e.n))
    rec((),0)
    return found


class Phase2Tests(unittest.TestCase):
    def test_v2_boxes_and_zero_convention(self):
        checked=0
        for n in range(5):
            for k in range(5):
                for p in range(k+1):
                    for c in (-3,0,1,4):
                        for dom in ('nonnegative','positive'):
                            for H in (0,1,3):
                                e=E(n,p,k-p,c,dom)
                                self.assertEqual(v2.reference_solutions(e,H),oracle(e,H));checked+=1
                                if n==0:self.assertEqual(len(oracle(e,H)),((H+1 if dom=='nonnegative' else H)**k) if c==2*p-k else 0)
        self.assertEqual(checked,1800)
        self.assertEqual(E(0,1,0,1).value((0,),()),1)
        self.assertTrue(E(0,0,0,0).is_solution((),()))
        with self.assertRaises(ValueError):E1(0,1,0,1,'nonnegative').value((0,),())
        for n in (1,2,5):
            a=v2.properties(E(n,1,1), (0,),(0,))
            self.assertEqual((a['primitive'],a['height'],a['gcd'],a['indecomposable']),(False,0,0,False))
        self.assertTrue(v2.properties(E(0,1,1),(0,),(0,))['indecomposable'])
        self.assertIsNone(v2.properties(E(2,0,0),(),())['primitive'])
        self.assertFalse(S(E(2,0,0),nonzero=True).contains((),()))

    def test_low_request_validation_and_cli(self):
        req=old_modular.request_for(E1(2,1,1),2)
        self.assertEqual(old_modular.enumerate_residue_tuples(req)['accepted'],[[0,0],[1,1]])
        malformed=[]
        for v in ['false','true',0,1,None,[],{}]:malformed.append({**req,'primitive':v})
        for field,value in [('modulus',True),('modulus',2.0),('bounds',{}),('extra',1)]:malformed.append({**req,field:value})
        bad=copy.deepcopy(req);bad['equation']['c']='00';malformed.append(bad)
        bad=copy.deepcopy(req);bad['equation']['n']=True;malformed.append(bad)
        for bad in malformed:
            with self.assertRaises(ValueError):old_modular.enumerate_residue_tuples(bad)
            with self.assertRaises(ValueError):old_modular.generate(bad)
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'request.json'
            path.write_text(json.dumps({**req,'primitive':'false'}))
            run=subprocess.run([sys.executable,'-m','operations','residue-tuples',str(path)],cwd=ROOT,capture_output=True,text=True)
            self.assertNotEqual(run.returncode,0)
            path.write_text(json.dumps(req))
            run=subprocess.run([sys.executable,'-m','operations','residue-tuples',str(path)],cwd=ROOT,capture_output=True,text=True,check=True)
            self.assertEqual(json.loads(run.stdout)['accepted'],[[0,0],[1,1]])
        with self.assertRaises(ValueError):old_modular.passes_congruences(E1(2,1,1),(1,),(2,),[2],primitive=1)
        self.assertFalse(old_modular.passes_congruences(E1(2,1,1),(1,),(2,),iter([2])))
        cert=old_modular.generate(req);cert['generation']['method']='unverified descriptive string'
        self.assertTrue(old_check(cert,req)['valid'])

    def test_subject_strict_types(self):
        s=S(E(0,1,0,1),0).to_dict()
        self.assertEqual(S.from_dict(s).to_dict(),s)
        bads=[]
        for key,val in [('zero_power','undefined'),('schema_version','1'),('height',True),('height','-1'),('extra',0)]:bads.append({**s,key:val})
        for k in FILTERS:
            b=copy.deepcopy(s);b['filters'][k]='false';bads.append(b)
            b=copy.deepcopy(s);b['filters'][k]=0;bads.append(b)
        for b in bads:
            with self.assertRaises(ValueError):S.from_dict(b)
            with self.assertRaises(ValueError):parse_subject(b)
        for args in [(True,1,0,0),(0,True,0,1),(0,1,0,1.0)]:
            with self.assertRaises(ValueError):E(*args)
        with self.assertRaises(ValueError):E(1,1,0).value((False,),())

    def test_transformations(self):
        checked=0
        for n in (0,1,2,3,4,6):
            for k in range(4):
                for p in range(k+1):
                    for z in it.product(range(3),repeat=k):
                        x,y=z[:p],z[p:];e=E(n,p,k-p,sum(power(a,n) for a in x)-sum(power(a,n) for a in y))
                        ex,xx,yy=v2.exchange(e,x,y);self.assertEqual(v2.exchange(ex,xx,yy),(e,x,y))
                        for t in (1,2):
                            et,a,b=v2.scale(e,x,y,t);self.assertTrue(et.is_solution(a,b))
                            self.assertEqual(v2.properties(et,a,b)['indecomposable'],v2.properties(e,x,y)['indecomposable'])
                        et,a,b=v2.append_common(e,x,y,[0,2]);self.assertTrue(et.is_solution(a,b))
                        et,a,b=v2.cancel_common(et,a,b);self.assertTrue(et.is_solution(a,b))
                        for sign in (-1,1):
                            et,a,b=v2.append_single(e,x,y,0,sign);self.assertTrue(et.is_solution(a,b))
                        e2=E(n,1,0,power(2,n));et,a,b=v2.compose(e,x,y,e2,(2,),());self.assertTrue(et.is_solution(a,b))
                        if n:
                            et,a,b=v2.pad_zero(e,x,y,1,1);self.assertTrue(et.is_solution(a,b))
                            et,a,b=v2.remove_zero(et,a,b);self.assertTrue(et.is_solution(a,b))
                        else:
                            with self.assertRaises(ValueError):v2.pad_zero(e,x,y,1,0)
                        if z and any(z):
                            et,a,b=v2.gcd_reduce(e,x,y);self.assertTrue(et.is_solution(a,b));self.assertEqual(math.gcd(*a,*b),1)
                        else:
                            with self.assertRaises(ValueError):v2.gcd_reduce(e,x,y)
                        if n%2==0:
                            et,a,b=v2.lower_degree(e,x,y,2);self.assertTrue(et.is_solution(a,b))
                            self.assertEqual(v2.lift_degree(et,a,b,2),(e,x,y))
                        checked+=1
        self.assertEqual(checked,852)
        with self.assertRaises(ValueError):v2.lift_degree(E(1,1,0,2),(2,),(),2)
        self.assertEqual(v2.nth_root(10**100,64),36)
        self.assertEqual(v2.nth_root(17,10**8),1)

    def test_support_and_gcd_counts(self):
        support=gcd_cases=0
        for n in (1,2,3,6):
            for k in range(5):
                for p in range(k+1):
                    q=k-p
                    for c in (-3,0,1,4):
                        H=2;expected=len(oracle(E(n,p,q,c),H));actual=0
                        for a in range(p+1):
                            for b in range(q+1):actual+=math.comb(p,a)*math.comb(q,b)*len(oracle(E(n,a,b,c,'positive'),H))
                        self.assertEqual(actual,expected);support+=1
        for n in (1,2,3):
            for p,q in [(1,0),(1,1),(2,1),(2,2)]:
                for c in (-4,0,4):
                    for H in range(4):
                        actual=int(c==0)
                        for d in range(1,H+1):
                            if c%d**n==0:actual+=sum(math.gcd(*x,*y)==1 for x,y in oracle(E(n,p,q,c//d**n),H//d))
                        self.assertEqual(actual,len(oracle(E(n,p,q,c),H)));gcd_cases+=1
        self.assertEqual((support,gcd_cases),(240,144))

    def test_linear_and_constant_sets(self):
        for H in range(4):
            for k in range(5):
                for p in range(k+1):
                    for c in range(-5,6):self.assertEqual(v2.linear_count(p,k-p,c,H),len(oracle(E(1,p,k-p,c),H)))
        from powersum.maps import square_difference
        for c in range(-40,41):
            if not c:continue
            for domain in ['nonnegative','positive']:
                expected=oracle(E(2,1,1,c,domain),abs(c)+1)
                self.assertEqual(square_difference(c,domain),expected)
                allowed=c%4!=2 and (domain=='nonnegative' or abs(c) not in [1,4])
                self.assertEqual(bool(expected),allowed)
        self.assertEqual(oracle(E(3,2,0,43),3),set())
        self.assertTrue(E(3,2,0,344).is_solution((1,7),()))

    def test_local_v2_direct_and_independent(self):
        checked=0
        for n in (0,1,2,3,6):
            for p,q in [(0,0),(1,0),(1,1),(2,1)]:
                for m in [2,3,4,7,9]:
                    for primitive,nonzero in it.product([False,True],repeat=2):
                        for dom in ['nonnegative','positive']:
                            for H in [None,0,2]:
                                s=S(E(n,p,q,4,dom),H,primitive=primitive,nonzero=nonzero)
                                req=request_for(s,m);cert=generate(req);self.assertTrue(local_check(cert,req)['valid'])
                                vals=range(1,(m if H is None else H)+1) if dom=='positive' else range((m if H is None else H)+1)
                                direct_targets=set()
                                for z in it.product(vals,repeat=p+q):
                                    if primitive and math.gcd(m,*z)!=1 or nonzero and not any(z):continue
                                    direct_targets.add((sum(power(a,n) for a in z[:p])-sum(power(a,n) for a in z[p:]))%m)
                                self.assertEqual(cert['condition']['admissible_targets'],sorted(direct_targets));checked+=1
        self.assertEqual(checked,2400)
        # Distinguish actual zero from a nonzero multiple of the modulus.
        s=S(E(0,1,0,1),nonzero=True);req=request_for(s,3)
        self.assertIn([0,0],options(s,3));self.assertIn([0,1],options(s,3))
        self.assertTrue(local_check(generate(req),req)['valid'])

    def test_local_v2_malformed(self):
        req=request_for(S(E(3,3,0,4)),9);original=generate(req);bad=[]
        for field,value in [('schema_version','1'),('kind','other'),('extra',1)]:bad.append({**original,field:value})
        for field,value in [('zero_power','undefined'),('domain','positive'),('height','2')]:
            a=copy.deepcopy(original);a['request']['subject'][field]=value;bad.append(a)
        for key in FILTERS:
            a=copy.deepcopy(original);a['request']['subject']['filters'][key]='false';bad.append(a)
        a=copy.deepcopy(original);a['evidence']['layers'].pop();bad.append(a)
        a=copy.deepcopy(original);a['evidence']['coordinate_options'].remove([0,1]);bad.append(a)
        a=copy.deepcopy(original);a['evidence']['layers'][0][0][2]=False;bad.append(a)
        a=copy.deepcopy(original);a['condition']['target_feasible']=True;bad.append(a)
        a=copy.deepcopy(original);a['condition']['admissible_targets'].append(4);bad.append(a)
        a=copy.deepcopy(original);a['generation']={};bad.append(a)
        for a in bad:
            with self.assertRaises(ValueError):local_check(a,req)
        self.assertEqual(len(bad),17)
        changed=copy.deepcopy(original);changed['generation']['method']='Unauthenticated descriptive provenance'
        self.assertFalse(local_check(changed,req)['provenance_authenticated'])

    def test_global_map_guards_and_bounds(self):
        checked=0
        for n in range(5):
            for k in range(5):
                for p in range(k+1):
                    for c in (-3,0,1,4):
                        for dom in ['positive','nonnegative']:
                            for flag in [None,*FILTERS]:
                                s=S(E(n,p,k-p,c,dom),**({flag:True} if flag else {}));r=query(s)
                                self.assertTrue(map_check(r)['valid'])
                                finite=S(s.equation,2,s.quotient,**{k:getattr(s,k) for k in FILTERS})
                                if r['guarantee']['upper'] is not None:self.assertLessEqual(v2.count(finite),int(r['guarantee']['upper']))
                                checked+=1
        self.assertEqual(checked,3600)
        self.assertEqual(query(S(E(6,5,1),primitive=True))['display'],'5↑')
        self.assertEqual(query(S(E(6,5,1,0,'positive')))['unknown_reason'],'open_in_cited_literature')
        self.assertEqual(query(S(E(2,4,1,-17)))['display'],'○')
        fifth=query(S(E(5,4,1,0,'positive')))
        self.assertTrue(any('R004' in claim['reference_ids'] for claim in fifth['claims']))
        self.assertTrue(map_check(fifth)['valid'])

    def test_finite_map_counts(self):
        checked=0
        for n in range(4):
            for k in range(4):
                for p in range(k+1):
                    for c in (-2,0,3):
                        for dom in ['positive','nonnegative']:
                            for H in [0,2]:
                                for flag in [None,'primitive','indecomposable']:
                                    s=S(E(n,p,k-p,c,dom),H,**({flag:True} if flag else {}));r=query(s)
                                    self.assertTrue(map_check(r)['valid']);self.assertEqual(int(r['guarantee']['lower']),v2.count(s));self.assertEqual(r['guarantee']['upper'],r['guarantee']['lower']);checked+=1
        self.assertEqual(checked,1440)

    def test_maps_contradictions_views_and_tampering(self):
        for pair in [[guarantee(1),guarantee(0,0)],[guarantee(1,None,True),guarantee(0,9)],[guarantee(7,3)]]:
            with self.assertRaises(ValueError):merge_guarantees(pair)
        s=S(E(2,1,1));r=query(s)
        for field,value in [('display','×'),('existence','no'),('necessary_conditions',[{'condition':'false','proof_id':'T215'}])]:
            b=copy.deepcopy(r);b[field]=value
            with self.assertRaises(ValueError):map_check(b)
        b=copy.deepcopy(r);b['claims'][0]['guarantee']['infinite']=False
        with self.assertRaises(ValueError):map_check(b)
        with self.assertRaises(ValueError):slice_map('n','k',[1],[2],fixed={'c':0})
        a=slice_map('n','k',[0,1],[0,1],fixed={'c':0},split_quantifier='exists_split')
        b=slice_map('n','k',[0,1],[0,1],fixed={'c':0},split_quantifier='all_splits')
        self.assertEqual(a['cells'][1][0]['display'],'不可');self.assertEqual(b['cells'][1][1]['display'],'可')
        self.assertIn('不可',markdown(a))

    def test_proposition_dependencies(self):
        graph=json.loads((ROOT/'research/references/propositions.json').read_text());nodes=graph['nodes']
        affected=invalidate_dependents(nodes,['C001']);self.assertIn('T214',affected)
        bad=copy.deepcopy(nodes);bad[0]['dependencies']=[bad[0]['id']]
        with self.assertRaises(ValueError):invalidate_dependents(bad,[])
        bad=copy.deepcopy(nodes);bad[0]['dependencies']=['missing']
        with self.assertRaises(ValueError):invalidate_dependents(bad,[])
        # Logical equivalence edges are deliberately not proof dependencies.
        self.assertTrue(all(not r['is_proof_dependency'] for r in graph['logical_equivalences']))

    def test_inference_examples_and_bounded_propagation(self):
        from experiments.phase2_examples import examples
        certificates=examples();rules=set()
        for cert in certificates.values():
            subject=cert['nodes'][-1]['subject']
            self.assertTrue(inference_check(cert,subject)['valid']);rules.update(v['rule'] for v in cert['nodes'])
        self.assertEqual(len(certificates),19)
        self.assertEqual(len(rules),16)
        source=S(E(2,1,0,4));targets=[source,S(E(2,0,1,-4)),S(E(2,2,0,4))]
        generated=bounded_propagation(source,[['2'],[]],targets)
        self.assertEqual(len(generated),3)
        for cert in generated:self.assertTrue(inference_check(cert,cert['nodes'][-1]['subject'])['valid'])

    def test_inference_rejects_invalid_derivations(self):
        from experiments.phase2_examples import examples
        all_examples=examples();original=all_examples['multi-rule-chain'];expected=original['nodes'][-1]['subject'];bad=[]
        for field,value in [('schema_version','1'),('kind','other'),('root','missing'),('extra',0)]:bad.append({**original,field:value})
        a=copy.deepcopy(original);a['nodes'][-1]['claim']['witness'][0][0]='2';bad.append(a)
        a=copy.deepcopy(original);a['nodes'][1]['parameters']['a']=True;bad.append(a)
        a=copy.deepcopy(original);a['nodes'][1]['parents']=['pad'];bad.append(a)
        a=copy.deepcopy(original);a['nodes'][1]['id']='high';bad.append(a)
        a=copy.deepcopy(original);a['nodes'][2]['parameters']['d']=False;bad.append(a)
        a=copy.deepcopy(original);a['nodes'][2]['subject']['zero_power']='undefined';bad.append(a)
        a=copy.deepcopy(original);a['nodes'][2]['rule']='invented';bad.append(a)
        a=copy.deepcopy(original);a['nodes'].pop(1);bad.append(a)
        for a in bad:
            with self.assertRaises(ValueError):inference_check(a,expected)
        self.assertEqual(len(bad),12)
        other=copy.deepcopy(expected);other['height']='2'
        with self.assertRaises(ValueError):inference_check(original,other)
        # Finite-box emptiness cannot be raised to global emptiness.
        finite=all_examples['finite-local-obstruction']['nodes'][0]
        invalid=node('bad',S(E(2,1,0,4)),'empty_by_padding',['finite'],{},[finite])
        with self.assertRaises(ValueError):certificate([finite,invalid])
        # Zero-degree padding and primitive infinity by scaling are invalid.
        zero=node('zero',S(E(0,0,0)),parameters={'witness':[[],[]]})
        with self.assertRaises(ValueError):node('bad',S(E(0,1,0)),'pad_zero',['zero'],{'a':1,'b':0},[zero])
        a=node('a',S(E(2,1,1)),parameters={'witness':[['1'],['1']]})
        invalid=node('bad',S(E(2,1,1),primitive=True),'scale_infinite',['a'],{},[a])
        with self.assertRaises(ValueError):certificate([a,invalid])
        z=node('z',S(E(2,1,1)),parameters={'witness':[['0'],['0']]})
        invalid=node('bad',S(E(2,1,1)),'scale_infinite',['z'],{},[z])
        with self.assertRaises(ValueError):certificate([z,invalid])
        changed=copy.deepcopy(original);changed['generation']['method']='descriptive only'
        self.assertFalse(inference_check(changed,expected)['provenance_authenticated'])


if __name__=='__main__':unittest.main(verbosity=2)
