#include <bits/stdc++.h>
using namespace std;
using ll = long long;
using ull = unsigned long long;
using ld = long double;
using pii = pair<int,int>;
using pll = pair<ll,ll>;
using vi = vector<int>;
using vll = vector<ll>;
using vvi = vector<vi>;
using vvll = vector<vll>;
using vpii = vector<pii>;
using vpll = vector<pll>;
template<class T> using V = vector<T>;
#define rep(i,a) for(int i=(0); i<(a); ++i)
#define per(i,a) for(int i=(a)-1; i>=(0); --i)
#define all(x) (x).begin(), (x).end()
#define rall(x) (x).rbegin(), (x).rend()
#define sz(x) int((x).size())
#define YN(cond) cout << ((cond) ? "Yes" : "No") << '\n'
#define pb push_back
#define em emplace_back
#define fi first
#define se second
#define debug(x) cerr << #x << " = " << x << '\n'
template<class T> inline bool chmax(T& a, T b) { if (a < b) { a = b; return 1; } return 0; }
template<class T> inline bool chmin(T& a, T b) { if (a > b) { a = b; return 1; } return 0; }
const int INF = (int)1e9;
const ll LINF = (ll)4e18;
const ld EPS = 1e-12;
const ld PI = acosl(-1.0L);
const ll MOD1 = 1000000007;
const ll MOD2 = 998244353;
template<class T> istream& operator>>(istream& is, vector<T>& v) {
    for (auto& x : v) is >> x;
    return is;
}
template<class T> ostream& operator<<(ostream& os, const vector<T>& v) {
    os << "[";
    for (int i = 0; i < (int)v.size(); i++) os << v[i] << (i + 1 < (int)v.size() ? "," : "");
    return os << "]";
}
template<class T, class U> ostream& operator<<(ostream& os, const pair<T,U>& p) {
    return os << "(" << p.first << "," << p.second << ")";
}

struct FastIO {
  FastIO() { ios::sync_with_stdio(false); cin.tie(nullptr); }
} fastio_init;

int main() {
  int n, m, iti, ni;
  cin >> n >> m;
  vi ans(n, 0);
  vvi daini(n);
  rep(i, m) {
    cin >> iti >> ni;
    ans[iti - 1]++;
    daini[iti - 1].pb(ni - 1);
  }
  set<pii> s;
  rep(i, n) {
    s.insert({-ans[i], i});
  }
  rep(j, n) {
    vector<pii> changed;
    auto update = [&](int v, int value) {
      s.erase({-ans[v], v});
      changed.pb({v, ans[v]});
      ans[v] = value;
      s.insert({-ans[v], v});
    };
    update(j, 0);
    for (int v : daini[j]) {
      update(v, ans[v] + 1);
    }
    cout << s.begin()->second + 1 << '\n';
    per (k, sz(changed)) {
      auto [v, old] = changed[k];
      s.erase({-ans[v], v});
      ans[v] = old;
      s.insert({-ans[v], v});
    }
  }
  return 0;
}