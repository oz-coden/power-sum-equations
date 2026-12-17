// Exhaustive search of prime fields by distinct power images.
// Build with -DLOW to restrict the index to 48 and use the degree cutoff.
#include <iostream>
#include <vector>
using namespace std;
using I = long long;

int power(I x, int n, int p) {
    I y=1;
    while (n) {
        if (n&1) y=y*x%p;
        x=x*x%p;
        n>>=1;
    }
    return int(y);
}

int main() {
#ifdef LOW
    constexpr int limit=48*48*48*48, max_index=48;
#else
    constexpr int limit=3000000, max_index=limit;
#endif
    vector<bool> composite(limit+1);
    vector<int> seen(limit+1);
    int stamp=0;
    for (int p=3; p<=limit; p+=2) {
        if (composite[p]) continue;
        if (p<=limit/p)
            for (int i=p*p; i<=limit; i+=2*p) composite[i]=true;
        int n=p-1;
        vector<int> factors;
        for (int j=2; j<=n/j; ++j) {
            if (n%j) continue;
            factors.push_back(j);
            while (n%j==0) n/=j;
        }
        if (n>1) factors.push_back(n);
        int g=2;
        for (;; ++g) {
            bool primitive=true;
            for (int f:factors)
                if (power(g,(p-1)/f,p)==1) { primitive=false; break; }
            if (primitive) break;
        }
        int odd=p-1;
        while (odd%2==0) odd/=2;
        auto test=[&](int d) {
            int b=(p-1)/d;
            if (b>max_index || d<3 || d>I(b)*b*b) return;
            I w=power(g,b,p), x=1;
            int a=1, c=2;
            ++stamp;
            seen[1]=stamp;
            for (int j=0; j<=(d-1)/2 && a<b; ++j,x=x*w%p) {
                int z=power(x+1,d,p);
                if (seen[z]!=stamp) { ++a; seen[z]=stamp; }
            }
            ++stamp;
            seen[1]=seen[p-1]=stamp;
            x=w;
            for (int j=1; j<=(d-1)/2 && c<=a; ++j,x=x*w%p) {
                int z=power(x-1,d,p);
                if (seen[z]!=stamp) {
                    c+=2;
                    seen[z]=seen[p-z]=stamp;
                }
            }
            if (c<a) cout<<p<<' '<<b<<' '<<d<<' '<<a<<' '<<c<<'\n';
        };
        for (int i=1; i<=odd/i; i+=2) {
            if (odd%i) continue;
            test(i);
            if (i*i!=odd) test(odd/i);
        }
    }
}
