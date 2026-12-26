// Meet in the middle on x^3-w^3 and y^3 +/- z^3. The two input
// witness files are not used to generate the minima.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <utility>
#include <vector>
using integer = std::int64_t;
using Entry = std::pair<integer,int>;
constexpr int H=1384, C=10000;
using Table = std::vector<Entry>;

void compress(Table& a) {
    std::sort(a.begin(),a.end());
    a.erase(std::unique(a.begin(),a.end(),[](Entry l, Entry r) {
        return l.first == r.first;
    }),a.end());
}
void solve(const Table& a, const Table& b, int p) {
    std::array<int,2*C+1> best;
    best.fill(H+1);
    auto it = b.begin();
    for (auto u=a.rbegin(); u!=a.rend(); ++u) {
        while(it!=b.end() && u->first+it->first < -C) ++it;
        for(auto v=it; v!=b.end() && u->first+v->first<=C; ++v) {
            auto& h=best[C+u->first+v->first];
            h=std::min(h,std::max(u->second,v->second));
        }
    }
    for(int n=-C;n<=C;++n)
        std::cout<<p<<','<<n<<','<<best[n+C]<<'\n';
}
int main() {
    Table diff, sum;
    std::array<integer,H+1> t;
    for (int i=0;i<=H;++i) {
        t[i]=integer(i)*i*i;
        for (int j=0;j<=i;++j) {
            sum.emplace_back(t[i]+t[j],i);
            diff.emplace_back(t[i]-t[j],i);
            if(i!=j) diff.emplace_back(t[j]-t[i],i);
        }
    }
    compress(diff);
    compress(sum);
    solve(diff,diff,2);
    solve(diff,sum,3);
}
