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
  int x,y,l,r,a,b;
  cin >> x >> y >> l >> r >> a >> b;
  int sum=0;
  if(b <= l || r <= a) sum=y*(b-a);
  else if(a <= l && r <= b) sum=x*(r-l)+y*((l-a)+(b-r));
  else if(a <= l && l <= b && b <= r) sum=y*(l-a)+x*(b-l);
  else if(l <= a && b <= r) sum=x*(b-a);
  else sum=y*(b-r)+x*(r-a);
  cout << sum << endl;
  return 0;
}
