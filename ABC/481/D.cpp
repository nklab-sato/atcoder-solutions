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
  int n, m, s, t, a, b, tmp, kari;
  cin >> n >> m >> s >> t;
  s--; t--;
  kari=-1;
  vvi array(n);
  rep(i, m){
    cin >> a >> b;
    a--; b--;
    array[a].pb(b);
  }
  rep(i, n){
    sort(all(array[i]));
  }
  vi kaisuu(n, 0);
  int ans=0;
  while(true){
    if(sz(array[s])==kaisuu[s]){
      cout << kari << endl;
      return 0;
    }
    else if(count(all(array[s]), t)){
      if(array[s][0]!=t) kari=ans+1;
      else kari=ans;
    }
    tmp = kaisuu[s];
    if(tmp!=0) ans++;
    kaisuu[s]++;
    s = array[s][tmp];
    if(s==t){
      if(kari==-1) cout << ans << endl;
      else cout << min(kari, ans) << endl;
      return 0;
    }
  }
}
