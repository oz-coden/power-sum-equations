// SPDX-License-Identifier: MIT
// Third check of the distinguished primes. No inputs from earlier calculations.
// Enumerate coefficient vectors, rotate their least coordinate to position 0,
// and keep the least cost of negative terms at each EXACT positive cost.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>
#include <stdexcept>
using namespace std;
void check(bool ok){if(!ok) throw runtime_error("test failed");}
struct Test {
    int m,p,limit;
    array<int,5> r;
    vector<int> id;
    vector<vector<uint8_t>> cost;
    Test(int deg,int cap):m(deg),p(5*m+1),limit(cap),id(p,-1),
        cost(limit/2+1,vector<uint8_t>(m+1,255)) {
        check(limit<=100);
        for(int i=2;i*i<=p;i++) check(p%i);
        int g=2;
        for(;;g++){
            long long t=1;
            for(int a=0;a<5;a++) t=t*g%p;
            if(t==1) break;
            check(g<p);
        }
        r[0]=1;
        for(int i=1;i<5;i++) r[i]=(long long)g*r[i-1]%p;
        id[0]=0;
        int n=0;
        for(int x=1;x<p;x++) if(id[x]<0){
            ++n;
            for(int h:r) id[(long long)x*h%p]=n;
        }
        check(n==m);
    }
    // Since sum |z_h| <= limit <= 100, all signed partial sums fit in int.
    void enumerate(int s,int low,int a,int b,int x){
        if(s==5){
            int y=x%p;
            if(y<0)y+=p;
            auto &z=cost[a][id[y]];
            if(b<z) z=b;
            return;
        }
        int rem=limit-a-b;
        for(int z=max(-rem,low);z<=min(rem,limit/2-a);z++)
            enumerate(s+1,s==0?z:low,a+max(0,z),b+max(0,-z),x+z*r[s]);
    }
    void run(){
        enumerate(0,-limit,0,0,0);
        // Cancel opposite terms first. To allow either sign pattern for a
        // particular target, take the cheaper cost for x or for -x.
        int weak=0,missed=0,mixed=0;
        for(int x=0;x<p;x++) {
            int best=255,bestmix=255;
            for(int a=0;a<=limit/2;a++){
                int b=min(cost[a][id[x]],cost[a][id[(p-x)%p]]);
                best=min(best,a+b);
                bestmix=min(bestmix,max(1,a)+max(1,b));
            }
            mixed=max(mixed,bestmix);
            if(best>weak) {weak=best;missed=0;}
            if(best==weak) ++missed;
        }
        check(weak<=limit); cout<<"mixed "<<m<<" "<<mixed<<endl;
        cout<<"free "<<m<<" "<<p<<" "<<weak<<" "<<missed<<" 0\n";
        for(int a=1;a<=limit/2;a++)
            for(int t=0;t<=m;t++) cost[a][t]=min(cost[a][t],cost[a-1][t]);
        vector<int> threshold;
        for(auto &row:cost)threshold.push_back(*max_element(row.begin(),row.end()));
        auto success=[&](int i,int j){
            if(i==0 || j==0) return false;
            return threshold[min(i,j)]<=max(i,j);
        };
        cout<<"degree "<<m<<" prime "<<p<<" cap "<<limit<<"\n";
        int first=-1,extra=0;
        vector<pair<int,int>> frontier;
        for(int k=2;k<=limit;k++){
            int runs=0;
            vector<int> counts;
            for(int i=1;i<k;i++){
                int j=k-i;
                if(!success(i,j)) continue;
                if(counts.empty()||counts.back()!=i-1)++runs;
                counts.push_back(i);
                if(!success(i-1,j)&&!success(i,j-1))frontier.push_back({i,j});
            }
            if(k==limit)check((int)counts.size()==k-1);
            if(runs==0){check(first<0);continue;}
            if(first<0) first=k;
            extra+=runs-1;
            if(k==first||runs>1){
                cout<<"k "<<k<<" runs "<<runs<<" i";
                for(auto i:counts)cout<<" "<<i;
                cout<<"\n";
            }
        }
        sort(frontier.begin(),frontier.end());
        check(int(frontier.size())+extra==first-1);
        cout<<"pairs";
        for(auto [i,j]:frontier)cout<<" "<<i<<","<<j;
        cout<<endl;
    }
};
int main(){
    Test(13238,40).run();Test(21878,44).run();Test(35138,44).run();
    Test(47018,54).run();Test(189282,66).run();Test(1281594,100).run();
}
