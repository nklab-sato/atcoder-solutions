// 参照URL: https://github.com/nklab-sato/atcoder-solutions
#include <bits/stdc++.h>
using namespace std;
using ll = long long;
using ull = unsigned long long;
using ld = long double;
using pii = pair<int, int>;
using pll = pair<ll, ll>;
using vi = vector<int>;
using vll = vector<ll>;
using vvi = vector<vi>;
using vvll = vector<vll>;
using vpii = vector<pii>;
using vpll = vector<pll>;
template<class T> using V = vector<T>;
#define rep(i, a) for (int i = (0); i < (a); ++i)
#define rep2(i, a, b) for (int i = (a); i < (b); ++i)
#define per(i, a) for (int i = (a) - 1; i >= (0); --i)
#define per2(i, a, b) for (int i = (b) - 1; i >= (a); --i)
#define all(x) (x).begin(), (x).end()
#define rall(x) (x).rbegin(), (x).rend()
#define sz(x) int((x).size())
#define YN(cond) cout << ((cond) ? "Yes" : "No") << '\n'
#define pb push_back
#define em emplace_back
#define fi first
#define se second
#define el '\n'
#define debug(x) cerr << #x << " = " << (x) << '\n'
const int INF = 1001001001;
const ll LINF = 1001001001001001001LL;
const ld EPS = 1e-12;
const ld PI = acosl(-1.0L);
const ll MOD1 = 1000000007;
const ll MOD2 = 998244353;
template<class T> inline bool chmax(T& a, T b) { if (a < b) { a = b; return 1; } return 0; }
template<class T> inline bool chmin(T& a, T b) { if (a > b) { a = b; return 1; } return 0; }
template<class T> istream& operator>>(istream& is, vector<T>& v) {
  for (auto& x : v) is >> x;
  return is;
}
template<class T> ostream& operator<<(ostream& os, const vector<T>& v) {
  for (int i = 0; i < (int)v.size(); i++) os << v[i] << (i + 1 < (int)v.size() ? " " : "");
  return os;
}
template<class T, class U> istream& operator>>(istream& is, pair<T, U>& p) {
  return is >> p.first >> p.second;
}
template<class T, class U> ostream& operator<<(ostream& os, const pair<T, U>& p) {
  return os << p.first << " " << p.second;
}

struct FastIO {
  FastIO() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cout << fixed << setprecision(15);
  }
} fastio_init;

int main() {
  ll n;
  cin >> n;
  ll key, c, x, k;
  vpll a;
  ll kesu=0;
  rep(i, n){
    cin >> key;
    if(key==1){
      cin >> c >> x;
      a.pb({c, x});
    }else{
      ll sum=0;
      cin >> k;
      while(k>0){
        ll tmp=min(a[kesu].fi, k);
        sum+=a[kesu].se*tmp;
        k-=tmp;
        a[kesu].fi-=tmp;
        if(a[kesu].fi==0) kesu++;
      }
      cout << sum << el;
    }
  }
  return 0;
}
