import copy,csv,gzip,hashlib,io,itertools,json,subprocess,tempfile,unittest
from pathlib import Path
from experiments.r3_003 import profile
from verification.r3_003_checker import independent_profile,direct_images,check,ROOT
from verification.r3_002_evidence_consistency import consistent
class R33Tests(unittest.TestCase):
 def test_counterexample_standalone(self):
  r=json.loads(subprocess.check_output(['python','research/r3-003/reproduce_counterexample.py'],cwd=ROOT));self.assertEqual((r['tau_plus'],r['tau_exists'],r['gap']),(6,4,2))
 def test_third_oracle_small(self):
  for M in range(2,8):
   for m in [1,2,3,4,6]:
    R=direct_images(M,[m])[m];a=profile(sum(1<<r for r in R),M);self.assertEqual(a,independent_profile(R,M))
    for k in range(min(4,a['tau_all'])):
     for p in range(k+1):
      actual={sum(t[:p])-sum(t[p:]) for t in itertools.product(R,repeat=k)};actual={v%M for v in actual};self.assertEqual(sum(1<<r for r in actual),int(a['sets_before_tau_all'][k][p],16))
 def test_frontier_can_exceed_pure_without_assuming_H07(self):
  # Arbitrary set is a control, not an assertion that H07 fails for powers.
  A={0,1,2,5,9,10,12,59};self.assertEqual(profile(sum(1<<r for r in A),61),independent_profile(A,61))
 def test_nonunit_gap_case(self):
  R=direct_images(3125,[4])[4];self.assertIn(625,R);a=profile(sum(1<<r for r in R),3125);self.assertEqual([a[k] for k in ['tau_plus','tau_exists','tau_all']],[5,4,5])
 def test_no_equal_cardinality_alias(self):
  self.assertNotEqual(independent_profile({0,1},7),independent_profile({0,2},7))
 def test_zero_degree_is_excluded(self):
  # These new threshold profiles require 0 and1. Degree0 is the old singleton
  # contract and intentionally has no finite threshold at M>=2.
  self.assertEqual({pow(x,0,7) for x in range(7)},{1})
 def test_reject_semantic_rebinding(self):
  D=ROOT/'datasets/r3-003';manifest=json.loads((D/'manifest.json').read_text());rows=[json.loads(l) for l in gzip.decompress((D/'families.jsonl.gz').read_bytes()).splitlines()]
  for kind in ['image','set','threshold','subject','missing','bool']:
   with self.subTest(kind=kind),tempfile.TemporaryDirectory() as td:
    out=Path(td);rs=copy.deepcopy(rows);r=next(r for r in rs if r['modulus']==3 and r['m']==2)
    if kind=='image':r['image']=[0,2] # same cardinality, different exact image
    if kind=='set':r['sets_before_tau_all'][1][0]='3' # same cardinality
    if kind=='threshold':r['tau_exists']=1
    if kind=='subject':r['equivalent_degrees']=[1]
    if kind=='bool':r['complete']=1
    if kind=='missing':rs.pop(0)
    mm=copy.deepcopy(manifest)
    for p in D.iterdir():
     if p.is_file():(out/p.name).write_bytes(p.read_bytes())
    raw=b''.join(json.dumps(x,sort_keys=True,separators=(',',':')).encode()+b'\n' for x in rs);fields=mm['datasets'][0]['fields'];buf=io.StringIO();w=csv.DictWriter(buf,fieldnames=fields,lineterminator='\n');w.writeheader()
    for x in rs:w.writerow({k:json.dumps(v,separators=(',',':')) if isinstance(v,(list,dict,bool)) or v is None else str(v) for k,v in x.items()})
    cr=buf.getvalue().encode();(out/'families.jsonl.gz').write_bytes(gzip.compress(raw,mtime=0));(out/'families.csv.gz').write_bytes(gzip.compress(cr,mtime=0));d=mm['datasets'][0];d.update(rows=len(rs),sha256=hashlib.sha256(raw).hexdigest(),csv_sha256=hashlib.sha256(cr).hexdigest());(out/'manifest.json').write_text(json.dumps(mm))
    with self.assertRaises((AssertionError,KeyError,ValueError)):check(out)
 def test_missing_dataset(self):
  with tempfile.TemporaryDirectory() as td:
   D=ROOT/'datasets/r3-003';out=Path(td)
   for p in D.iterdir():
    if p.is_file() and p.name!='crt.jsonl.gz':(out/p.name).write_bytes(p.read_bytes())
   with self.assertRaises(FileNotFoundError):check(out)
 def test_evidence_summary_crosschecks(self):
  E=ROOT/'verification/evidence/r3-002';r=json.loads(gzip.decompress((E/'self-verification.json.gz').read_bytes()));b=json.loads(gzip.decompress((E/'browser.json.gz').read_bytes()));consistent(r,b)
  for kind in ['count','nested_failure','nested_length','browser_count','duplicate_view']:
   rr=copy.deepcopy(r);bb=copy.deepcopy(b)
   if kind=='count':rr['checks'][0]['result']['profiles']+=1
   if kind=='nested_failure':rr['legacy']['checks'][0]['result']['status']='FAIL'
   if kind=='nested_length':rr['legacy']['checks'].pop()
   if kind=='browser_count':bb['total_exported_rows']+=1
   if kind=='duplicate_view':bb['views'][1]['id']=bb['views'][0]['id']
   with self.assertRaises(AssertionError):consistent(rr,bb)
 def test_source_degree_contract_unchanged(self):
  from powersum.r3_additive import compute
  with self.assertRaises(ValueError):compute(65,8,2)
 def test_conversion_witness(self):
  for M,m,z in [(37,12,10),(127,42,19)]:
   R=direct_images(M,[m])[m];self.assertIn(z,R);self.assertEqual((z*z+z+1)%M,0);self.assertTrue({-r%M for r in R}<={(a+b)%M for a in R for b in R})
if __name__=='__main__':unittest.main()
