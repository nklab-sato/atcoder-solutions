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
  ll n, m, k, x, y;
  cin >> n >> m >> k >> x >> y;
  vll a(n);
  cin >> a;
  sort(all(a));
  vll b(m);
  cin >> b;
  sort(all(b));
  // Aの累積和を計算（二分探索用）
  // sum_a[i] = Aを安い方からi個買うときの合計金額
  vector<ll> sum_a(n + 1, 0);
  for(int i = 0; i < n; ++i) {
    sum_a[i + 1] = sum_a[i] + a[i];
  }
  
  ll ans = 0;
  ll current_b_sum = 0;   // Bをi個買った時の合計金額
  ll current_y_used = 0;  // Bをi個買った時に消費したKドル紙幣の枚数
  
  // Bを 0個 〜 m個 買う場合を全探索
  for(int i = 0; i <= m; ++i) {
    if (i > 0) {
      current_b_sum += b[i - 1];
      current_y_used += (b[i - 1] + k - 1) / k;
    }
    
    // Kドル紙幣の必要枚数がYを超えたら、これ以上Bは買えないのでループを抜ける
    if (current_y_used > y) break;
    
    // AとBの合計金額の上限は X + K * Y
    ll total_money = x + k * y;
    
    if (current_b_sum > total_money) break; // Bだけで予算オーバーの場合
    
    // Aに使える残りのお金
    ll rem_money = total_money - current_b_sum;
    
    // 残りのお金でAを最大何個買えるかを二分探索で求める
    // upper_boundで rem_money を超える最初のイテレータを探し、インデックスを計算
    ll a_cnt = upper_bound(sum_a.begin(), sum_a.end(), rem_money) - sum_a.begin() - 1;
    
    // Bの個数(i) + Aの個数(a_cnt) の最大値を更新
    ans = max(ans, (ll)i + a_cnt);
  }
  cout << ans << endl;
  return 0;
}
