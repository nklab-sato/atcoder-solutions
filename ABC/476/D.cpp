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
  ll ans1 = 0;
  ll point = 0;
  ll x1=x;
  ll y1=y;
  while(sz(b)>ans1 && b[ans1] <= k*y1){
    y1-=(b[ans1]+k)/k;
    x1+=k*((b[ans1]+k)/k)-b[ans1];
    ans1++;
  }
  while(sz(a)>point && a[point] <= x1){
    x1-=a[point];
    ans1++;
    point++;
  }
  struct kane { int daikin; int otsuri; };
  vector<kane> tsuri(m);
  rep(i, m){
    tsuri[i].daikin=b[i];
    tsuri[i].otsuri=b[i]%k;
  }
  sort(tsuri.begin(), tsuri.end(), [](const kane& a, const kane& b) {
    return a.otsuri > b.otsuri;
  });
  ll ans2 = 0;
  point = 0;
  while(sz(b)>point && tsuri[point].daikin > k*y){
    point++;
  }
  while(sz(b)>point && tsuri[point].daikin <= k*y){
    y-=(tsuri[point].daikin+k)/k;
    x+=tsuri[point].otsuri;
    ans2++;
    point++;
    while(sz(b)>point && tsuri[point].daikin > k*y){
      point++;
    }
  }
  point=0;
  while(sz(a)>point && a[point] <= x){
    x-=a[point];
    ans2++;
    point++;
  }
  cout << max(ans1, ans2) << endl;
  return 0;
}
