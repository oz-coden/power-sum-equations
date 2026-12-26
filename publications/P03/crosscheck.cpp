// Optional independent scan for Section 7. C++17, standard library only.
// Copyright (c) 2026 Kota Ozawa. MIT license.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <vector>

using Int = std::int64_t;

int main() {
    // Through n = 60000 the radicand is below 3*10^14.
    // Floating point gives a starting guess only. Correct it on both sides.
    std::vector<std::array<Int, 6>> points;
    Int scanned = 0;
    for (Int n = 2; n <= 60000; n += 3) {
        const Int K = (n*n*n + 1)/3;
        for (Int m = 0; m <= n; ++m) {
            ++scanned;
            const Int v = K + n*m*m;
            Int z = static_cast<Int>(std::sqrt(static_cast<double>(v)));
            while (z*z > v) --z;
            while ((z+1)*(z+1) <= v) ++z;
            if (z*z == v && n+m < z)
                points.push_back({z+1, n, m, n-m, n+m, z});
        }
    }
    std::cerr << "Pairs tested: " << scanned << '\n';
    std::sort(points.begin(), points.end());
    std::cout << "H,n,m,a,b,z\n";
    for (const auto& row : points) {
        for (unsigned j = 0; j < row.size(); ++j)
            std::cout << (j ? "," : "") << row[j];
        std::cout << '\n';
    }
}
