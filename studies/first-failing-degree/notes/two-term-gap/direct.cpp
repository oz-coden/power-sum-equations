// Enumerate x^b directly. No generator, no inverse pairing.
#include <iostream>
#include <vector>
using namespace std;
using I=long long;

int power(I x, int n, int p) {
    if (!n) return 1;
    I t=power(x,n/2,p);
    return t*t%p*(n%2 ? x : 1)%p;
}

int main() {
    constexpr int limit=4148929; // 84^4 / 12 + 1
    vector<int> seen(limit+1), plus_id(limit+1), minus_id(limit+1);
    int tested=0, failures=0;
    for (int p=3;p<=limit;p+=2) {
        bool prime=true;
        for (int i=3;i*i<=p;i+=2)
            if (p%i==0) { prime=false; break; }
        if (!prime) continue;
        for (int b=4;b<=84;b+=2) {
            if ((p-1)%b) continue;
            int d=(p-1)/b;
            if (d<3 || d%2==0 || 12*d>b*b*b) continue;
            ++tested;
            int a=1,c=2,visited=0;
            plus_id[1]=minus_id[1]=minus_id[p-1]=tested;
            for (int x=1;x<p && c<b-2 && visited<d;++x) {
                int h=power(x,b,p);
                if (seen[h]==tested) continue;
                seen[h]=tested;
                ++visited;
                int u=power(h+1,d,p);
                if (plus_id[u]!=tested) { ++a; plus_id[u]=tested; }
                if (h==1) continue;
                int v=power(h-1,d,p);
                if (minus_id[v]!=tested) { ++c; minus_id[v]=tested; }
            }
            if (c<b-2 && visited!=d) return 2;
            if (c<b-2 && a>c+2) ++failures;
        }
    }
    cout<<"tested "<<tested<<" violations "<<failures<<'\n';
    return failures!=0;
}
