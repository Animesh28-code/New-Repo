#include <bits/stdc++.h>
using namespace std;

#define int long long
#define endl '\n'
#define all(x) x.begin(), x.end()

const int MOD = 1e9 + 7;

int power(int base, int exp) {
    int res = 1;
    base %= MOD;
    while (exp > 0) {
        if (exp % 2 == 1) res = (res * base) % MOD;
        base = (base * base) % MOD;
        exp /= 2;
    }
    return res;
}

int modInverse(int n) {
    return power(n, MOD - 2);
}

void solve() {
    int n;
    if (!(cin >> n)) return;
    vector<int> a(n + 1);
    for (int i = 1; i <= n; ++i) {
        cin >> a[i];
    }

    map<int, int> block_count;
    int last_val = -1;
    int T = 0;
    for (int i = 1; i <= n; ++i) {
        if (a[i] != last_val) {
            block_count[a[i]]++;
            last_val = a[i];
        }
        if (i < n && a[i] != a[i+1]) {
            T++;
        }
    }

    int U = block_count.size();

    if (T == U - 1) {
        cout << "YES\n";
        return;
    }

    if (T - U + 1 > 4) {
        cout << "NO\n";
        return;
    }

    set<int> broken;
    for (auto const& [val, count] : block_count) {
        if (count > 1) {
            broken.insert(val);
        }
    }

    vector<int> P_broken;
    for (int i = 1; i < n; ++i) {
        if (a[i] != a[i+1]) {
            if (broken.count(a[i]) || broken.count(a[i+1])) {
                P_broken.push_back(i);
                P_broken.push_back(i+1);
            }
        }
    }

    sort(P_broken.begin(), P_broken.end());
    P_broken.erase(unique(P_broken.begin(), P_broken.end()), P_broken.end());

    for (int i : P_broken) {
        for (int j = 1; j <= n; ++j) {
            if (i == j) continue;

            vector<int> rel_k;
            if (i > 1) rel_k.push_back(i - 1);
            if (i < n) rel_k.push_back(i);
            if (j > 1) rel_k.push_back(j - 1);
            if (j < n) rel_k.push_back(j);

            sort(rel_k.begin(), rel_k.end());
            rel_k.erase(unique(rel_k.begin(), rel_k.end()), rel_k.end());

            int old_trans = 0;
            for (int k : rel_k) {
                if (a[k] != a[k+1]) old_trans++;
            }

            swap(a[i], a[j]);

            int new_trans = 0;
            for (int k : rel_k) {
                if (a[k] != a[k+1]) new_trans++;
            }

            swap(a[i], a[j]);

            if (T - old_trans + new_trans == U - 1) {
                cout << "YES\n";
                return;
            }
        }
    }

    cout << "NO\n";
}

int32_t main() {
    ios::sync_with_stdio(false);
    cin.tie(0);
    int t;
    cin >> t;
    while(t--) solve();
    return 0;
}