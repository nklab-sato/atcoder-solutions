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
  ll n,s,l;
  cin >> n >> s >> l;
  vi array(n-1);
  cin >> array;
  
  // 1. 各街の「座標 (街1からの距離)」を累積和で計算する
  // 1-indexed (街の番号と合わせる) で扱いやすくするため、サイズは n + 1 にします
  vll X(n + 1, 0);
  for (int i = 1; i <= n - 1; ++i) {
    X[i + 1] = X[i] + array[i - 1];
  }
  
  ll ans = 0;
  
  // 2. 左端(left) と 右端(right) を全探索する
  // 訪れる区間 [left, right] は、必ずスタート地点 s を含みます
  for (int left = 1; left <= s; ++left) {
    for (int right = s; right <= n; ++right) {
      
      // スタート地点から左端、右端までの距離
      ll dist_left = X[s] - X[left];
      ll dist_right = X[right] - X[s];
      
      // パターン1: 先に左端まで行ってから、折り返して右端まで行く
      ll cost1 = dist_left * 2 + dist_right;
      
      // パターン2: 先に右端まで行ってから、折り返して左端まで行く
      ll cost2 = dist_left + dist_right * 2;
      
      // どちらか距離が短い方（効率の良い方）を採用
      ll min_cost = min(cost1, cost2);
      
      // 制限距離 l 以内に収まっていれば、答えの最大値を更新
      if (min_cost <= l) {
        chmax(ans, (ll)(right - left + 1));
      } else {
        // 右に広げれば広げるほど距離は長くなるので、
        // 制限を超えたらこれ以上 right を調べる必要はない（ちょっとした高速化）
        break;
      }
    }
  }
  
  cout << ans << '\n';
  return 0;
}
