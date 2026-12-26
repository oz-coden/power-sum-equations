# SPDX-License-Identifier: MIT
"""Compare all prime-list digests and minimal pairs across the two programs."""
from pathlib import Path
from sys import argv
a,b=(Path(s).read_text().splitlines() for s in argv[1:3])
for token,other,number in [('sha256','sha256',8),(' pairs',' corners',6)]:
    x=[s.split(token,1)[1].strip() for s in a if token in s]
    y=[s.split(other,1)[1].strip() for s in b if other in s]
    if x!=y or len(x)!=number:
        raise ValueError(token)
    print('Matched',number,token.strip(),'rows')
if a[-1]!='PASS' or b[-1]!='PASS':
    raise ValueError('incomplete')
