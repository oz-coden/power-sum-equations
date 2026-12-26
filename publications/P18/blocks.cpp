// SPDX-License-Identifier: MIT
// A positive output s certifies all splits at length k using s-term blocks.
// Zero sends the prime to the exact calculation. Input and output order agree.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <vector>
using U = std::uint64_t;
using W = __uint128_t;
struct Row {U d,k,r;};
U power(U x,U e,U p) {
    U y=1;
    while (e) {
        if (e&1) y=W(y)*x%p;
        x=W(x)*x%p;
        e>>=1;
    }
    return y;
}
bool exceeds(U a,U c,U limit) {
    W u=1;
    while (c--) {u*=a; if (u>limit) return true;}
    return false;
}
U certify(Row row) {
    const auto [d,k,r]=row;
    const U p=d*r+1;
    if (r<=7) return 0;
    U terms[129]={};
    for (U a=1;a<=128;a++) terms[a]=power(a,d,p);
    // A deterministic sequence of choices. Only actual distinct tags count.
    U state=r;
    auto next=[&]() {
        state^=state<<13; state^=state>>7; state^=state<<17;
        return terms[state%129];
    };
    for (U s : {3,5,7,9,11,13}) {
        U c=(k+1)/s-1; // minimum of floor(i/s)+floor((k-i)/s)
        if (c<2) break;
        U need=(d+c-1)/c;
        if (s==3) {
            U t=1;
            while (t<=r && !exceeds(t,c,r*r)) ++t;
            if (t<=r) need=std::min(need,(t*d+r-1)/r);
            U n=std::min<U>(129,r+1);
            if (n*(n+1)/2<need) continue;
        }
        U cap=1;
        while (cap<2*need) cap*=2;
        std::vector<U> seen(cap);
        U found=0;
        for (U trial=0;trial<4*need;trial++) {
            U z=1;
            for (U j=1;j<s;j++) z+=next();
            z%=p;
            if (!z) continue;
            U tag=power(z,r,p);
            U h=(tag^(tag>>23))&(cap-1);
            while (seen[h] && seen[h]!=tag) h=(h+1)&(cap-1);
            if (!seen[h]) {
                seen[h]=tag;
                if (++found==need) return s;
            }
        }
    }
    return 0;
}
int main() {
    std::ios::sync_with_stdio(false);
    std::vector<Row> rows;
    Row x;
    while (std::cin>>x.d>>x.k>>x.r) rows.push_back(x);
    std::vector<U> answer(rows.size());
#ifdef _OPENMP
#pragma omp parallel for schedule(dynamic,64)
#endif
    for (long i=0;i<(long)rows.size();++i) answer[i]=certify(rows[i]);
    for (U y:answer) std::cout<<y<<'\n';
}
