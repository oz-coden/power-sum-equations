// SPDX-License-Identifier: MIT
// Independent check via direct enumeration of doubled coefficients.
// At a shift by 0 or 1/2 they are respectively all even or all odd.
#include <iostream>
#include <vector>
using namespace std;
int p,H[5];
vector<unsigned char> seen;
void visit(int t, int a, int b, int parity, int v) {
    if (t==5) {seen[v]=1; return;}
    int lower=-b;
    if (b%2!=parity) ++lower;
    for (int z=lower;z<=a;z+=2) {
        int u=(v+z*H[t])%p;
        if (u<0) u+=p;
        visit(t+1,a-(z>0?z:0),b+(z<0?z:0),parity,u);
    }
}
vector<int> holes() {
    vector<int> result;
    for (int c=0;c<p;++c)
        if (!seen[(2*c)%p]) result.push_back(c);
    return result;
}
void test(int mod, int k, vector<int> indices) {
    p=mod;
    int n=0;
    for (long long h=1;h<p;++h) {
        long long z=h*h%p;
        if ((z*z%p)*h%p==1) {
            if (n==5) throw 1;
            H[n++]=h;
        }
    }
    if (n!=5) throw 2;
    for (int i:indices) {
        int j=k-i;
        seen.assign(p,0);
        visit(0,2*i,2*j,0,0);
        auto a=holes();
        visit(0,2*i,2*j,1,0);
        auto b=holes();
        cout<<p<<" "<<i<<" "<<j<<" "<<a.size()<<" "<<b.size();
        for (int u:a) cout<<" "<<u;
        cout<<" /";
        for (int u:b) cout<<" "<<u;
        cout<<'\n';
    }
}
int main() {
    test(66191,22,{10,11});
    test(946411,38,{17,19});
    test(6407971,62,{24,26,28,30});
    test(6407971,74,{18,19});
}
