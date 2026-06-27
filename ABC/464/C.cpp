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
  int n, m;
  cin >> n >> m;
  vector<pair<int,pii>> array;
  rep(i, n){
    int a,d,b;
    cin >> a >> d >> b;
    array.pb({d,{a,b}});
  }
  sort(all(array));
  for(int i=1;i<=m;i++){
    vector<int> tmp;
    int u=0;
    while(u!=n && array[u].fi<=i){
      tmp.pb(array[u].se.se);
      u++;
    }
    if(u!=n){
      for(int v=u;v<array.size();v++){
        tmp.pb(array[v].se.fi);
      }
    }
    sort(all(tmp));
    tmp.erase(unique(all(tmp)), tmp.end());
    cout << tmp.size() << endl;
  }
  return 0;
}
