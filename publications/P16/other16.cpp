// Alternate all-moduli check. Compile with -O3 -std=c++17, assertions enabled.
// Reads the finite list made independently by cases.py.
#include <algorithm>
#include <cassert>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
#include <set>
using namespace std;
using V=vector<int>;
int power(long long x,int m,int n){
    long long y=1;
    for(;m;m>>=1,x=x*x%n) if(m&1)y=y*x%n;
    return int(y);
}
// Pair like signs only. In the least favorable split there are floor((k-1)/2)
// such pairs and one or two singletons. Each represented coset has size r.
bool easy(int m,int k,int p){
    int d=gcd(m,p-1),r=(p-1)/d, pairs=(k-1)/2;
    const int need=(d-(k-2*pairs)+pairs-1)/pairs;
    set<int> labels{1};
    // For speed sample actual powers of small bases. No generator is needed.
    for(int x=1;x<=min(p-1,5*need+30);x++){
        int s=1+power(x,m,p);
        if(s<p)labels.insert(power(s,r,p));
        if(int(labels.size())>=need)return true;
    }
    return false;
}
// S is invariant under H. S+/-R = S union H*(S+/-1), including composite levels.
V add(const V& S,const V& H,int n,int sign){
    V out=S;
    vector<char> have(n,0);
    for(int v:S)have[v]=1;
    for(int v:S){
        int x=(v+sign+n)%n;
        if(have[x])continue;
        for(int h:H){
            int y=(long long)h*x%n;
            if(!have[y]){
                have[y]=1;
                out.push_back(y);
            }
        }
    }
    return out;
}
long long direct=0,quick=0,ramified=0;
int maxDirect=0;
V check(int m,int k,int n){
    // Enumerate *all* bases, including nonunits, at every direct level.
    V H;
    vector<char> seen(n,0);
    for(int x=0;x<n;x++){
        int a=power(x,m,n);
        if(!a||seen[a])continue;
        assert(gcd(a,n)==1);
        seen[a]=1; H.push_back(a);
    }
    assert(seen[1]);
    V pass(k,0);
    if(H.size()<=2){
        assert(H.size()==1||seen[n-1]);
        for(int a=1;a<k;a++)pass[a]=(int(H.size())*k>=n-1);
        return pass;
    }
    vector<V> sums(1,V{0});
    for(int i=1;i<=k;i++){
        sums.push_back(add(sums.back(),H,n,1));
        if(int(sums.back().size())==n)break;
    }
    for(int a=1;a<k;a++){
        if(seen[n-1])pass[a]=(int(sums.back().size())==n);
        else if(a>=int(sums.size())||k-a>=int(sums.size())||
                int(sums[a].size()+sums[k-a].size())>n)pass[a]=1;
        else {
            V S=sums[a];
            for(int j=0;j<k-a&&int(S.size())!=n;j++)S=add(S,H,n,-1);
            pass[a]=int(S.size())==n;
        }
    }
    return pass;
}
int main(){
#ifdef NDEBUG
#error Assertions are required
#endif
    ifstream in("cases.txt");
    int m,k,lo,hi,w,small,fields,rows=0,narrow=0,top=0;
    V balanced;
    while(in>>m>>k>>lo>>hi>>w>>small>>fields){
        assert(++rows+2==m);
        V lower=check(m,k-1,w);
        assert(count(lower.begin(),lower.end(),1)==0);
        V good(k,1);
        for(int j=0;j<small+fields;j++){
            int n; in>>n; assert(in);
            if(j>=small){
                if(easy(m,k,n)){quick++;continue;}
                direct++;maxDirect=max(maxDirect,n);
            }else ramified++;
            V result=check(m,k,n);
            for(int i=1;i<k;++i)good[i]&=result[i];
        }
        for(int a=1;a<k;a++)assert(good[a]==(lo<=a&&a<=hi));
        if(lo>1)++narrow;
        if(lo==hi)balanced.push_back(m);
        if(4*k>=3*m)top++;
    }
    assert(rows==998&&direct+quick==95439&&ramified==2125);
    cout<<"Rows "<<rows<<" lower checks "<<rows<<" restricted "<<narrow<<" top "<<top<<'\n';
    cout<<"Balanced only";for(int x:balanced)cout<<' '<<x;cout<<'\n';
    cout<<"Unramified fields: same-sign pairs "<<quick<<", explicit "<<direct
        <<", largest explicit "<<maxDirect<<"\nPASS\n";
}
