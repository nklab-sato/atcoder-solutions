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
  int n, s;
  cin >> n >> s;
  vi a(n);
  cin >> a;
  vvi dp(n+1, vi(s+1, 0));
  dp[0][0]=1;
  for(int i=1; i<=n; i++){
    rep(j, s+1){
      if(j<a[i-1]){
        if(dp[i-1][j]==1) dp[i][j]=1;
      }else{
        if(dp[i-1][j]==1 || dp[i-1][j-a[i-1]]==1) dp[i][j]=1;
      }
    }
  }
  if (dp[n][s] == 0) {
    cout << -1 << endl;
    return 0;
  }
  vi ans;
  int cur_sum = s; // 最初はゴールの列（s）にいる
  for (int i = n; i >= 1; i--) { // ゴール行（n）からスタート行（1）まで1行ずつ登る
    
    // 1. まず「真上」のマスが 1 かどうか確認する
    if (dp[i - 1][cur_sum] == 1) {
      // 真上から来られるなら、今回の数字 a[i-1] は使わなかったことにする
      // （行 i だけ 1 減り、列 cur_sum はそのまま）
      continue;
    }

    // 2. 真上が 0 なら、絶対に「左斜め上」から来ている（＝ a[i-1] を使った！）
    ans.pb(i);            // 使ったカードを記録
    cur_sum -= a[i - 1];   // 左斜め上に移動するので、列（残りの合計）を減らす
  }

  reverse(all(ans));
  cout << sz(ans) << endl;
  cout << ans << endl;
  return 0;
}
