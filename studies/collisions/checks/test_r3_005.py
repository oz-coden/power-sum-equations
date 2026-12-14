import collections,copy,csv,gzip,hashlib,io,json,pathlib,subprocess,tempfile,unittest,zipfile
from experiments.r3_005 import intersection,fibers,monotonicity_certificate
from verification.r3_005_exports import positive,validate_csv,check_bundle
from verification.r3_005_checker import check,ROOT
class CollisionTests(unittest.TestCase):
 def test_integer_formula_and_fibers(self):
  for p in range(5):
   for q in range(5):
    D={(u-x,v-y) for u,v in positive(p) for x,y in positive(q)};V,h,encoded,bits=fibers(37,26,p+q,p);C=collections.Counter((u+26*v)%37 for u,v in D)
    self.assertEqual(intersection(p+q,p,[(0,0)]),len(D));self.assertEqual(V,len(D));self.assertEqual(encoded,''.join(str(C[r]) for r in range(37)))
 def test_small_norm_classification(self):
  for x in range(-5,6):
   for y in range(-5,6):
    N=x*x-x*y+y*y
    self.assertNotEqual(N,2)
    if N==3:self.assertIn((x,y),[(1,-1),(-1,1),(1,2),(-1,-2),(2,1),(-2,-1)])
 def test_pure_boundary_polynomial(self):
  for a in range(2,18):
   for b in range(1,a):
    if not(a-b)%3:continue
    k=a+b-2;u=(a,-b);v=(b,a+b);w=(a+b,a);E=3*intersection(k,k,[(0,0),u]);F=intersection(k,k,[(0,0),u,w])+intersection(k,k,[(0,0),v,w]);self.assertEqual(1+3*k*(k+1)//2-E+F,a*a+a*b+b*b-3)
 def test_norm_power_construction(self):
  for a,b,l in [(2,1,7),(3,1,13),(3,2,19)]:
   x,y=1,0
   for h in range(1,5):
    x,y=x*a-y*b,x*b+y*a+y*b;self.assertEqual(x*x+x*y+y*y,l**h);self.assertEqual(__import__('math').gcd(x,y),1)
    orbit=set();u,v=x,y
    for _ in range(6):orbit.update([(u,v),(u+v,-v)]);u,v=-v,u+v
    self.assertTrue(any(u>v>0 and __import__('math').gcd(v,l**h)==1 and (u-v)%3 for u,v in orbit))
 def test_old_scope_counterexample(self):
  with zipfile.ZipFile(ROOT/'verification/evidence/r3-004/browser-exports.zip') as z:rows=list(csv.DictReader(io.StringIO(z.read('127-12-12.csv').decode())))
  C=collections.Counter(int(r['residue']) for r in rows);self.assertGreater(max(C.values()),3);self.assertNotEqual(sum(t*(t-1)//2 for t in C.values()),len(rows)-len(C))
 def test_spline_certificates(self):
  from verification.r3_004_checker import independent
  for M,m,a,b in [(37,12,4,3),(127,42,7,6)]:
   data=independent(M,m)
   for k,row in enumerate(data['rows']):
    cert=monotonicity_certificate(a,b,k);g=list(map(len,row));self.assertEqual(cert['holds'],all(g[p]<=g[p+1] for p in range(k//2)))
    for p,d in zip(cert['critical_p'],cert['differences']):self.assertEqual(d,g[p+1]-g[p])
  for args in [(True,1,2),(4,3,-1),(4,3,7)]:
   with self.assertRaises(ValueError):monotonicity_certificate(*args)
 def test_e01_rebound_residue(self):
  src=ROOT/'verification/evidence/r3-004/browser-exports.zip'
  with tempfile.TemporaryDirectory() as td,zipfile.ZipFile(src) as z:
   target=pathlib.Path(td)/'rebound.zip'
   with zipfile.ZipFile(target,'w') as out:
    for n in z.namelist():
     b=z.read(n)
     if n=='37-2-2.csv':
      rows=list(csv.DictReader(io.StringIO(b.decode())));rows[0]['residue']=str((int(rows[0]['residue'])+1)%37);s=io.StringIO();w=csv.DictWriter(s,rows[0].keys(),lineterminator='\n');w.writeheader();w.writerows(rows);b=s.getvalue().encode()
     out.writestr(n,b)
   digest=hashlib.sha256(target.read_bytes()).hexdigest();self.assertEqual(len(digest),64)
   with self.assertRaises(AssertionError):check_bundle(target)
 def test_e01_other_semantics(self):
  with zipfile.ZipFile(ROOT/'verification/evidence/r3-004/browser-exports.zip') as z:raw=z.read('37-2-2.csv');v=json.loads(z.read('37-2-2.json'))
  self.assertEqual(validate_csv(raw,v),43)
  rows=list(csv.DictReader(io.StringIO(raw.decode())))
  for kind in ['coefficient','duplicate','missing','boolean_subject']:
   rr=copy.deepcopy(rows);vv=copy.deepcopy(v)
   if kind=='coefficient':rr[0]['positive_counts']='-1;0;0'
   if kind=='duplicate':rr[1]=rr[0]
   if kind=='missing':rr.pop()
   if kind=='boolean_subject':vv['p']=True
   b=io.StringIO();w=csv.DictWriter(b,rows[0].keys(),lineterminator='\n');w.writeheader();w.writerows(rr)
   with self.assertRaises((AssertionError,ValueError)):validate_csv(b.getvalue().encode(),vv)
 def test_rebound_new_data(self):
  D=ROOT/'datasets/r3-005';m=json.loads((D/'manifest.json').read_text());F=[json.loads(l) for l in gzip.decompress((D/'families.jsonl.gz').read_bytes()).splitlines()];S=[json.loads(l) for l in gzip.decompress((D/'collisions.jsonl.gz').read_bytes()).splitlines()]
  for kind in ['same_count_image','same_histogram_fiber','pair_excess','subject','boolean','missing']:
   with self.subTest(kind=kind),tempfile.TemporaryDirectory() as td:
    f,s,mm=copy.deepcopy(F),copy.deepcopy(S),copy.deepcopy(m)
    if kind=='same_count_image':s[0]['residues_hex']='2';s[0]['fibers_0123']='01'+s[0]['fibers_0123'][2:]
    if kind=='same_histogram_fiber':s[0]['fibers_0123']='01'+s[0]['fibers_0123'][2:]
    if kind=='pair_excess':next(r for r in s if r['triple_count'])['pair_count']=next(r for r in s if r['triple_count'])['excess']
    if kind=='subject':s[0]['family_id']='R35F-37-12'
    if kind=='boolean':f[0]['complete']=1
    if kind=='missing':s.pop(0)
    out=pathlib.Path(td)
    for name,rows in [('families',f),('collisions',s)]:
     d=next(d for d in mm['datasets'] if d['id']==name);raw=b''.join(json.dumps(r,sort_keys=True,separators=(',',':')).encode()+b'\n' for r in rows);buf=io.StringIO();w=csv.DictWriter(buf,d['fields'],lineterminator='\n');w.writeheader()
     for r in rows:w.writerow({k:json.dumps(v,separators=(',',':')) if isinstance(v,(list,dict,bool)) else str(v) for k,v in r.items()})
     cr=buf.getvalue().encode();(out/d['path']).write_bytes(gzip.compress(raw,compresslevel=1,mtime=0));(out/d['csv']).write_bytes(gzip.compress(cr,compresslevel=1,mtime=0));d.update(rows=len(rows),sha256=hashlib.sha256(raw).hexdigest(),csv_sha256=hashlib.sha256(cr).hexdigest())
    (out/'manifest.json').write_text(json.dumps(mm))
    with self.assertRaises((AssertionError,KeyError,ValueError)):check(out)
 def test_frozen_plan(self):
  import pathlib,subprocess
  root=pathlib.Path(__file__).resolve().parents[1]
  p='research/r3-005/plan.json'
  self.assertEqual((root/p).read_bytes(),subprocess.check_output(['git','show','b647b0964b012d2ee414df4fd8dddec835f895eb:'+p],cwd=root))
if __name__=='__main__':unittest.main()
