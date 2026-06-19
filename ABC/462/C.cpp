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
#define pb push_back
#define debug(x) cout << #x << " = " << x << '\n'
const int INF = (int)1e9;
const ll LINF = (ll)4e18;
const ld EPS = 1e-12;
const ld PI = acosl(-1.0L);
struct FastIO {
  FastIO() { ios::sync_with_stdio(false); cin.tie(nullptr); }
} fastio_init;

int main() {
  int n;
  cin >> n;
  vector<int> array(n, 0);
  rep(i, n){
    int x,y;
    cin >> x >> y;
    array[x-1] = y;
  }
  int ans=0;
  int min=INF;
  rep(i, n){
    if(array[i] < min){
      ans++;
      min = array[i];
    }
  }
  cout << ans << endl;
  return 0;
}
