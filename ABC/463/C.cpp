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

int A(vector<pii> H, int a, int t){
if(H[a].se > t){
        return H[a].fi;
      }
      else return A(H, a+1, t);
}


int main() {
  int n,h,l,q,t;
  cin >> n;
  vector<pii> array;
  rep(i, n){
    cin >> h >> l;
    array.pb(pair(h, l));
  }
  sort(array.rbegin(), array.rend());
  cin >> q;
  rep(k, q){
    cin >> t;
    cout << A(array, 0, t) << endl;
  }
  return 0;
}
