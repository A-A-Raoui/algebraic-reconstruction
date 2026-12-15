#include <algorithm>
#include <cstdint>
#include <iostream>
#include <vector>

using Z = std::int64_t;
constexpr Z p = 1000003;

Z inverse(Z a) {
    return a == 1 ? 1 : p - (p / a) * inverse(p % a) % p;
}

int main() {
    std::ios::sync_with_stdio(false);
    int n, m;
    if (!(std::cin >> n >> m) || n < 1 || n > 7741 || m < 0) return 1;
    std::vector<std::vector<int>> pivot(n);
    for (int i = 0; i < m; ++i) {
        std::vector<Z> row(n);
        int length;
        if (!(std::cin >> length) || length < 0 || length > n) return 1;
        for (int j = 0; j < length; ++j) {
            int index;
            Z value;
            if (!(std::cin >> index >> value) || index < 0 || index >= n || value < 0) return 1;
            row[index] = value % p;
        }
        for (int col = 0; col < n; ++col) {
            Z a = row[col] % p;
            if (!a) continue;
            if (pivot[col].empty()) {
                pivot[col].resize(n);
                std::cout << "p " << i+1 << ' ' << col+1 << ' ' << a << '\n';
                Z factor = inverse(a);
                for (int j = col; j < n; ++j)
                    pivot[col][j] = (row[j] % p) * factor % p;
                break;
            }
            Z factor = p - a;
            for (int j = col + 1; j < n; ++j)
                row[j] += factor * pivot[col][j];
        }
    }
    for (int f = 0; f < n; ++f) {
        if (!pivot[f].empty()) continue;
        std::vector<Z> x(n);
        x[f] = 40;
        for (int i = n - 1; i >= 0; --i) {
            if (pivot[i].empty()) continue;
            Z dot = 0;
            for (int j = i+1; j < n; ++j) dot += pivot[i][j]*x[j];
            x[i] = (p - dot % p) % p;
        }
        std::cout << f;
        for (Z a : x) std::cout << ' ' << (a > p/2 ? a-p : a);
        std::cout << '\n';
    }
}
