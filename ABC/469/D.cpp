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
  ll n, m;
  cin >> n >> m;
  vll deg(n+1, 0);
  vpll array;
  ll a, b;
  rep(i, m){
    cin >> a >> b;
    array.pb({a, b});
    deg[a]++;
    deg[b]++;
  }
  // ステップ1：deg[u] + deg[v] >= m となるペアを二分探索で数える
  vll sorted_deg = deg;
  // 1-indexed なので 1〜n の範囲をソート
  sort(sorted_deg.begin() + 1, sorted_deg.end());

  ll ans = 0;
  for (int i = 1; i <= n; i++) {
    ll target = m - sorted_deg[i];
    // i より後ろの範囲で、足して m 以上になる要素の位置を探す
    auto it = lower_bound(sorted_deg.begin() + i + 1, sorted_deg.end(), target);
    // it から末尾までの個数を足す
    ans += distance(it, sorted_deg.end());
  }

  // ステップ2：重複して数えてしまった辺(過剰カウント)を補正する
  // 同一の辺（多重辺）が存在する場合も考慮してソートしてまとめる
  sort(all(array));
  int i = 0;
  while (i < m) {
    int j = i;
    while (j < m && array[j] == array[i]) {
      j++;
    }
    ll c = j - i; // 頂点 u, v を結ぶ辺の数
    ll u = array[i].fi;
    ll v = array[i].se;

    // u と v が異なる頂点であり、
    // 「単純な足し算では M 以上だった」が「共通の辺を引いたら M 未満になってしまった」場合
    if (u != v && deg[u] + deg[v] >= m && deg[u] + deg[v] - c < m) {
      ans--; // 余分に数えていたので 1 引く
    }

    i = j;
  }
  cout << ans << endl;
  return 0;
}
