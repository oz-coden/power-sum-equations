"""Check the residue tables and signed sums against the browser implementation."""
import copy,hashlib,json,unittest
from verification.r3_response_fixtures import KINDS,inputs,fixture
from verification.r3_response_checker import verify
class Response(unittest.TestCase):
 def test_normal_exact_contract(self):
  m,t=inputs();self.assertEqual(verify(m,{k:v for k,v in t.items() if k!='image-pool'},t['image-pool'])['rows'],48040)
def negative(kind):
 def test(self):
  m,changed,_,_=fixture(kind);_,t=inputs();tables={k:v for k,v in t.items() if k!='image-pool'};tables.update({k:v for k,v in changed.items() if k!='image-pool'})
  with self.assertRaises(ValueError):verify(m,tables,changed.get('image-pool',t['image-pool']))
 return test
for i,k in enumerate(KINDS):setattr(Response,f'test_{i:02d}_{k.replace(" ","_")}',negative(k))
if __name__=='__main__':unittest.main()
