import copy,csv,gzip,hashlib,io,itertools,json,subprocess,tempfile,unittest
from pathlib import Path
from verification.r3_004_checker import ROOT,independent,check
from verification.r3_004_research import positive
from verification.r3_004_evidence_consistency import deep_r4
class R34Tests(unittest.TestCase):
 def test_integer_region_and_fractional_cover(self):
  from verification.r3_004_research import check
  self.assertEqual(check()['integer_region_third_path_cases'],25)
 def test_standalone_examples(self):
  rows=[json.loads(l) for l in subprocess.check_output(['python','research/r3-004/reproduce.py'],cwd=ROOT,text=True).splitlines()];self.assertEqual([(r['P'],r['T'],r['E']) for r in rows],[(37,6,4),(127,12,8)])
 def test_smallest_prime_easy_quantifiers(self):
  r=independent(7,2);self.assertEqual((r['tau_plus'],r['tau_exists'],r['easy']),(2,2,1))
 def test_odd_unit_order_comparison(self):
  r=independent(121,22);self.assertEqual(sum(__import__('math').gcd(x,121)==1 for x in r['image']),5)
 def test_nonzero_nonunits(self):
  r=independent(343,2);self.assertEqual([x for x in r['image'] if x and x%7==0],[49,98,196])
 def test_lattice_modular_third_oracle(self):
  for p in range(4):
   for q in range(4):
    D={(u-x,v-y) for u,v in positive(p) for x,y in positive(q)};self.assertEqual({(u+26*v)%37 for u,v in D},independent(37,12)['rows'][p+q][p])
 def test_source_general_degree_cap_preserved(self):
  from powersum.r3_additive import compute
  with self.assertRaises(ValueError):compute(98,49,2)
 def test_known_deep_evidence_status(self):
  r=json.loads(gzip.decompress((ROOT/'verification/evidence/r3-002/self-verification.json.gz').read_bytes()));deep_r4(r)
  for c in r['legacy']['legacy']['checks']:
   if 'status'in c['result']:
    c['result']['status']='FAIL'
    with self.assertRaises(AssertionError):deep_r4(r)
    break
 def test_semantic_rebinding(self):
  D=ROOT/'datasets/r3-004';man=json.loads((D/'manifest.json').read_text());families=[json.loads(l) for l in gzip.decompress((D/'families.jsonl.gz').read_bytes()).splitlines()];signed=[json.loads(l) for l in gzip.decompress((D/'signed.jsonl.gz').read_bytes()).splitlines()]
  for kind in ['same_count_set','wrong_threshold','wrong_geometry','wrong_subject','boolean','missing_condition','wrong_unit_order']:
   with self.subTest(kind=kind),tempfile.TemporaryDirectory() as td:
    out=Path(td);mm=copy.deepcopy(man);ff=copy.deepcopy(families);ss=copy.deepcopy(signed)
    if kind=='same_count_set':ss[1]['residues_hex']=format(int(ss[1]['residues_hex'],16)^2^8,'x') # swap residues1 and3; cardinality unchanged
    if kind=='wrong_threshold':ff[0]['tau_exists']=1
    if kind=='wrong_geometry':ff[0]['geometry_frontier'][0]-=1
    if kind=='wrong_subject':ss[0]['family_id']='R34F-13-4'
    if kind=='boolean':ff[0]['complete']=1
    if kind=='missing_condition':ss.pop(0)
    if kind=='wrong_unit_order':ff[0]['unit_order']=5
    for name,rs in [('families',ff),('signed',ss)]:
     e=next(d for d in mm['datasets'] if d['id']==name);raw=b''.join(json.dumps(r,sort_keys=True,separators=(',',':')).encode()+b'\n' for r in rs);buf=io.StringIO();w=csv.DictWriter(buf,fieldnames=e['fields'],lineterminator='\n');w.writeheader()
     for r in rs:w.writerow({k:json.dumps(v,separators=(',',':')) if isinstance(v,(list,dict,bool)) or v is None else str(v) for k,v in r.items()})
     cr=buf.getvalue().encode();(out/(name+'.jsonl.gz')).write_bytes(gzip.compress(raw,mtime=0));(out/(name+'.csv.gz')).write_bytes(gzip.compress(cr,mtime=0));e.update(rows=len(rs),sha256=hashlib.sha256(raw).hexdigest(),csv_sha256=hashlib.sha256(cr).hexdigest())
    (out/'manifest.json').write_text(json.dumps(mm))
    with self.assertRaises((AssertionError,KeyError,ValueError)):check(out)
if __name__=='__main__':unittest.main()
