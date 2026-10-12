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
  int n, l, r;
  cin >> n;
  string s, t;
  cin >> s >> t;
  vpii hantei;
  rep(i, sz(s)){
    if(s[i]==t[0]){
      bool tmp=true;
      for(int j=i+1; j<=i+sz(t)-1; ++j){
        if(s[j]!=t[j-i]){
          tmp=false;
          break;
        }
      }
      if(tmp){
        hantei.pb({i, i+sz(t)-1});
      }
    }
  }
  rep(i, n){
    cin >> l >> r;
    bool kotae=false;
    l--;r--;
    for(int j=lower_bound(all(hantei), make_pair(l, 0)) - hantei.begin(); j<sz(hantei); j++){
      if(l <= hantei[j].fi && hantei[j].se <= r){
        kotae=true;
        break;
      }
      else if(r<hantei[j].fi) break;
    }
    YN(kotae);
  }
  return 0;
}
