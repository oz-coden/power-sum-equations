# SPDX-License-Identifier: MIT
"""Count distinct candidate primes across all eight lists."""
from collections import defaultdict
from pathlib import Path
from verify import candidates,CASES
from hashlib import sha256
def main():
    seen=defaultdict(list)
    digests=[]
    for m,k,P in CASES:
        for d in sorted({m,m//3} if m%3==0 else {m}):
            L,rs=candidates(m,k,d)
            ps=[d*r+1 for r in rs]
            digests.append(sha256(''.join(f'{p}\n' for p in ps).encode()).hexdigest())
            for p in ps:seen[p].append(m)
    reference=[s.split()[-1] for s in Path("expected.txt").read_text().splitlines() if "sha256" in s]
    if digests!=reference:raise RuntimeError('reference lists')
    repeated={p:sorted(v) for p,v in seen.items() if len(v)>1}
    print('Entries',sum(map(len,seen.values())),'distinct primes',len(seen))
    for p,v in sorted(repeated.items()):print(p,*v)
if __name__=="__main__":main()
