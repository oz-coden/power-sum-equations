# SPDX-License-Identifier: MIT
"""Quantifier comparison at the six distinguished primes, using cyclic unions."""
def add(A,steps,p,mask):
    B=A
    for h in steps:
        B|=((A<<h)|(A>>(p-h))) & mask
    return B

for m in (13238,21878,35138,47018,189282,1281594):
    p=5*m+1
    g=next(x for x in range(2,p) if pow(x,5,p)==1)
    H={pow(g,i,p) for i in range(5)}
    neg={p-x for x in H}
    steps=H | neg
    mask,targets,k=(1<<p)-1,1,0
    while targets!=mask:
        previous=targets
        targets=add(previous,steps,p,mask)
        k+=1
    # At the same k, force one positive slot and one negative slot.
    mixed=add(add(1,H,p,mask),neg,p,mask)
    for _ in range(k-2):
        mixed=add(mixed,steps,p,mask)
    if mixed!=mask:
        raise ValueError('mixed coverage failed')
    print(m,p,k,p-previous.bit_count(),p-targets.bit_count())
