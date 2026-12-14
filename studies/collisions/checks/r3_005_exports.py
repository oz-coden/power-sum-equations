"""Additive semantic checks for old R3-004 exports (E01); old bytes unchanged."""
import csv,io,json,pathlib,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
def integer(s):
 if type(s)is not str:raise ValueError('integer text required')
 x=int(s)
 if str(x)!=s:raise ValueError('canonical integer required')
 return x
def positive(k):
 A={(0,0)}
 for _ in range(k):A={(u+x,v+y) for u,v in A for x,y in [(0,0),(1,0),(0,1),(-1,-1)]}
 return A
def validate_csv(raw,view):
 if type(view)is not dict or any(type(view.get(k))is not int for k in ['P','m','p','q']):raise ValueError('strict subject types required')
 P,m,p,q=[view[k] for k in ['P','m','p','q']]
 if P not in [37,127] or m!=(P-1)//3 or not 0<=p<=(6 if P==37 else 12) or not 0<=q<=(6 if P==37 else 12) or view.get('family_id')!=f'R34F-{P}-{m}':raise ValueError('bounded subject required')
 z=26 if P==37 else 107;reader=csv.DictReader(io.StringIO(raw.decode()));assert reader.fieldnames==['u','v','residue','positive_counts','negative_counts'];seen=set()
 for r in reader:
  if None in r or None in r.values():raise ValueError("exact CSV width required")
  u,v,res=[integer(r[k]) for k in ['u','v','residue']];pc=[integer(s) for s in r['positive_counts'].split(';')];nc=[integer(s) for s in r['negative_counts'].split(';')];assert len(pc)==len(nc)==3 and min(pc+nc)>=0 and sum(pc)<=p and sum(nc)<=q
  coeff=[x-y for x,y in zip(pc,nc)];assert (coeff[0]-coeff[2],coeff[1]-coeff[2])==(u,v) and 0<=res<P and res==(u+z*v)%P and (u,v) not in seen;seen.add((u,v))
 expected={(u-x,v-y) for u,v in positive(p) for x,y in positive(q)};assert seen==expected
 return len(seen)
def check_bundle(path=None):
 path=path or ROOT/'verification/evidence/r3-004/browser-exports.zip';total=0
 with zipfile.ZipFile(path) as z:
  for P,p,q in [(37,2,2),(127,4,4),(37,0,0),(127,12,12)]:
   name=f'{P}-{p}-{q}';v=json.loads(z.read(name+'.json'));total+=validate_csv(z.read(name+'.csv'),v)
 assert total==1534;return {'status':'PASS','exact_export_points':total,'scope':'new additive residual/coefficients/domain/coverage semantic layer, not general browser or whole-program proof'}
def check():
 from verification.check_r3_004_evidence import check as old
 return {**check_bundle(),'historical_hash_source_layer':old()}
if __name__=='__main__':print(json.dumps(check()))
