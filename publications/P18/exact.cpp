// SPDX-License-Identifier: MIT
// Exact local thresholds. Inputs are small primes left by the block test.
#include <algorithm>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
int main() {
    int m,k,p;
    while (cin>>m>>k>>p) {
        if (p<3 || p>20000000) return 1;
        int d=gcd(m,p-1), r=(p-1)/d;
        vector<int> H;
        for (int a=1;(int)H.size()<r && a<p;++a) {
            long long y=1,x=a;
            for (int n=d;n;n>>=1) {
                if (n&1) y=y*x%p;
                x=x*x%p;
            }
            if (find(H.begin(),H.end(),y)==H.end()) H.push_back(y);
        }
        if ((int)H.size()!=r) return 2;
        vector<int> dist(p,-1),temp(p);
        temp[0]=dist[0]=0;
        int count=1;
        for (int i=0;i<count;++i) {
            int x=temp[i];
            for (int h:H) {
                int y=x-h;
                if (y<0) y+=p;
                if (dist[y]<0) {
                    dist[y]=dist[x]+1;
                    temp[count++]=y;
                }
            }
        }
        if (count!=p) return 3;
        int radius=dist[temp[p-1]];
        cout<<p<<" "<<radius;
        bool full=(p==5*m+1);
        if (full || radius>(k+1)/2) {
            // Starting from the minimum negative cost, add one positive slot.
            for (int i=1;i<=radius;++i) {
                temp=dist; // the positive slot can be zero
                for (int h:H) {
                    for (int x=h;x<p;++x) temp[x]=min(temp[x],dist[x-h]);
                    for (int x=0;x<h;++x) temp[x]=min(temp[x],dist[x+p-h]);
                }
                dist.swap(temp);
                int f=max(1,*max_element(dist.begin(),dist.end()));
                cout<<" "<<f;
                if (f==1 || (!full && i==k/2)) break;
            }
        }
        cout<<"\n";
    }
}
