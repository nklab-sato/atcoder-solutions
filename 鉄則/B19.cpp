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
  for (int i = 0; i < (int)v.size(); i++) os << v[i] << (i + 1 < (int)v.size() ? " " : "");
  return os;
}
template<class T, class U> ostream& operator<<(ostream& os, const pair<T,U>& p) {
  return os << "(" << p.first << "," << p.second << ")";
}

struct FastIO {
  FastIO() { ios::sync_with_stdio(false); cin.tie(nullptr); }
} fastio_init;

int main() {
  int n;
  ll W;
  cin >> n >> W;
  vll w(n), v(n);
  rep(i, n) cin >> w[i] >> v[i];

  // 価値の合計の最大値 (N <= 100, v_i <= 1000 なので最大 100,000)
  const int MAX_V = 100000;

  // dp[i][j] := i番目まで見て、価値の合計が j になるときの「重さの最小値」
  // 最初は到達不可能を表す LINF で埋める
  vvll dp(n + 1, vll(MAX_V + 1, LINF));
  dp[0][0] = 0; // 何も選ばなければ、価値 0・重さ 0

  for (int i = 1; i <= n; i++) {
    rep(j, MAX_V + 1) {
      // 1. i番目の品物を選ばない場合
      dp[i][j] = dp[i - 1][j];

      // 2. i番目の品物を選ぶ場合（現在の価値 j が v[i-1] 以上のとき）
      if (j >= v[i - 1]) {
        chmin(dp[i][j], dp[i - 1][j - v[i - 1]] + w[i - 1]);
      }
    }
  }

  // 答えの探し方：
  // 価値 j が大きい方から見ていき、最小の重さが W 以下である最大の j が答え
  int ans = 0;
  for (int j = MAX_V; j >= 0; j--) {
    if (dp[n][j] <= W) {
      ans = j;
      break;
    }
  }

  cout << ans << endl;
  return 0;
}