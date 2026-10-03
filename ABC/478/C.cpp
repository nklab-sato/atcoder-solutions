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
  int n, k;
  cin >> n >> k;
  vi a(n);
  cin >> a;
  vector<bool> pref(n + 1, false);
  pref[0] = true; 
  pref[1] = true;
  for (int i = 1; i < n; i++) {
    if (a[i - 1] <= a[i]) pref[i + 1] = true;
    else break;
  }

  // suff[i]: a[i] から a[n-1] までのサフィックスが昇順なら true
  vector<bool> suff(n + 1, false);
  suff[n] = true; 
  suff[n - 1] = true;
  for (int i = n - 2; i >= 0; i--) {
    if (a[i] <= a[i + 1]) suff[i] = true;
    else break;
  }

  // 長さ K の区間内の要素を管理する multiset (常にソートされた状態になる)
  multiset<int> window;
  for (int i = 0; i < k; i++) window.insert(a[i]);

  // i は無視する（ソートする）区間の開始位置
  for (int i = 0; i <= n - k; i++) {
    bool ok = true;
    
    // 1. 左側が昇順か、右側が昇順か
    if (!pref[i]) ok = false;
    if (!suff[i + k]) ok = false;
    
    // 2. 境界のチェック
    if (ok) {
      // i > 0 のとき、左側の末尾要素 <= 区間内の最小値 か
      if (i > 0 && a[i - 1] > *window.begin()) ok = false;
      
      // 右側に要素が残っているとき、区間内の最大値 <= 右側の先頭要素 か
      if (i + k < n && *window.rbegin() > a[i + k]) ok = false;
    }
    
    if (ok) {
      cout << "Yes" << endl;
      return 0;
    }
    
    // 次のステップに進む前に、スライディングウィンドウを更新 (O(log K))
    if (i + k < n) {
      window.erase(window.find(a[i])); // 左端を消す (※値を直接eraseすると同値が全部消えるのでイテレータを渡す)
      window.insert(a[i + k]);         // 新しい右端を入れる
    }
  }
  cout << "No" << endl;
  return 0;
}
