# Claims and evidence

| Claim | Assumptions | Evidence | What it does not establish |
|---|---|---|---|
| All-image count modulo 1 is 1 | positive degree; one residue in the zero ring | definition; both notes §1; standalone script | unit-image formula at exponent 0 |
| Specified recurrence fails | p=2,k=2,e=3, I0=1 | exact four image sets; T410; original Mathar p.11 | invalidity of Seraj's general formula |
| Unique exception is (2,2,3) | p prime,k>=1,e>=k+1 | both notes §3; T412; independent ordinary proof in audit comment7591590695 | unrestricted lower exponent ranges or novelty |
| Uniform safe range e>=k+2 | same definitions | consequence of complete case split | pairwise optimal starting exponent |
| Agreement with general formula | k>=2,e>=1 | valuation-layer geometric sum; notes §4 | applying that published formula at e=0 without definition |
| Finite comparisons match | six primes,k<=16,p^e<=4096 | `verify_finite.py`; 544/510/109 checks | universal validity by enumeration alone |
| Public Zenodo list contains one version | API result retrieved 2026-12-11 | source-inspection.json; concept8283149, record8283150 | unpublished drafts, private correction, global absence of prior reports |

The proof dependency is the unit-group structure and the image partition. The incorrect unrestricted recurrence is not an assumption. The source references provide comparison and prior art. Source correspondence and proof validation are distinct from novelty or priority. The English and Japanese notes share the same mathematical contract in [theorem-contract.json](theorem-contract.json).
