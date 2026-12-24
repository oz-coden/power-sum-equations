// Exact test of |R+R|-|R-R| > 2d for indices up to 84.
#include <algorithm>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using I = long long;

int power(I x, int exponent, int p) {
    I y = 1;
    while (exponent) {
        if (exponent & 1) y = y*x % p;
        x = x*x % p;
        exponent >>= 1;
    }
    return int(y);
}

int main() {
    const int limit = 84*84*84*84/12 + 1;
    vector<bool> composite(limit+1);
    for (int i=2; i*i<=limit; ++i)
        if (!composite[i])
            for (int j=i*i; j<=limit; j+=i) composite[j]=true;
    vector<int> mark(limit+1);
    int id=0, tested=0, full=0, failures=0;
    for (int b=4; b<=84; b+=2) {
        for (I d=3; 12*d<=I(b)*b*b; d+=2) {
            int p=int(b*d+1);
            if (composite[p]) continue;
            I second=p-2+(d-1)*(d-2);
            if (I(p-2)*(p-2)>(I(b)*b-12)*second) continue;
            ++tested;
            ++id;
            int count=2;
            mark[1]=mark[p-1]=id;
            // A subset proving at most two missing orbits suffices.
            for (int x=2; x<p && x<=512 && count<b-2; ++x) {
                int h=power(x,b,p);
                if (h==1) continue;
                int z=power(h-1,d,p);
                if (mark[z]!=id) {
                    count+=2;
                    mark[z]=mark[p-z]=id;
                }
            }
            if (count>=b-2) continue;
            ++full;
            // Generate H, testing the exact order via prime divisors.
            vector<int> factors;
            int n=int(d);
            for (int i=3; i*i<=n; i+=2) {
                if (n%i) continue;
                factors.push_back(i);
                while (n%i==0) n/=i;
            }
            if (n>1) factors.push_back(n);
            I w=1;
            for (int x=2; x<p; ++x) {
                w=power(x,b,p);
                if (none_of(factors.begin(),factors.end(),
                    [&](int f){return power(w,d/f,p)==1;})) break;
            }
            I h=w;
            for (int j=1; j<d && count<b-2; ++j,h=h*w%p) {
                int z=power(h-1,d,p);
                if (mark[z]!=id) {
                    count+=2;
                    mark[z]=mark[p-z]=id;
                }
            }
            if (count>=b-2) continue;
            ++id;
            mark[1]=id;
            int sums=1;
            h=1;
            for (int j=0; j<d; ++j,h=h*w%p) {
                int z=power(h+1,d,p);
                if (mark[z]!=id) {
                    ++sums;
                    mark[z]=id;
                }
            }
            if (sums>count+2) {
                cout<<p<<' '<<b<<' '<<d<<' '<<sums<<' '<<count<<'\n';
                ++failures;
            }
        }
    }
    cout<<"tested "<<tested<<" extended "<<full<<" violations "<<failures<<'\n';
    return failures!=0;
}
