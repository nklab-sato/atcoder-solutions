#include <bits/stdc++.h>
using namespace std;
using ll = long long;
using ull = unsigned long long;
using ld = long double;
using pii = pair<int,int>;
using pll = pair<ll,ll>;
template<class T> using V = vector<T>;
#define rep(i,a) for(int i=(0); i<(a); ++i)
#define per(i,a) for(int i=(a)-1; i>=(0); --i)
#define all(x) (x).begin(), (x).end()
#define rall(x) (x).rbegin(), (x).rend()
#define sz(x) int((x).size())
#define pb push_back
#define em emplace_back
#define fi first
#define se second
#define debug(x) cout << #x << " = " << x << '\n'
const int INF = (int)1e9;
const ll LINF = (ll)4e18;
const ld EPS = 1e-12;
const ld PI = acosl(-1.0L);
struct FastIO {
  FastIO() { ios::sync_with_stdio(false); cin.tie(nullptr); }
} fastio_init;

int main() {
  ll n, k, m;
  cin >> n >> k >> m;
  vector<pll> array(n);
  rep(i, n){
    cin >> array[i].fi >> array[i].se;
  }
  sort(array.begin(), array.end());
  sort(array.begin(), array.end(), [&](pll i, pll j) {
    return i.second > j.second;
  });
  vector<ll> C, V;
  rep(_, k){
    C.pb(array[0].fi);
    V.pb(array[0].se);
    array.erase(array.begin());
  }
  vector<ll> tmpC(k);
  copy(C.begin(), C.end(), tmpC.begin());
  tmpC.erase(unique(tmpC.begin(), tmpC.end()), tmpC.end());
  ll size = tmpC.size();
  while(size < m){
    C.pop_back();
    V.pop_back();
    C.insert(C.begin(), array[0].fi);
    V.insert(V.begin(), array[0].se);
    array.erase(array.begin());
    vector<ll> tmpC(k);
    copy(C.begin(), C.end(), tmpC.begin());
    tmpC.erase(unique(tmpC.begin(), tmpC.end()), tmpC.end());
    size = tmpC.size();
  }
  cout << reduce(V.begin(), V.end()) << endl;
  return 0;
}
