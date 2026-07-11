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
  ll x,y;
  cin >> x >> y;
  ll tmp = x+y;
  rep(i, 8){
    ll array[10];
    ll j=0;
    ll k=1;
    while(tmp!=0){
      array[j] = tmp%10;
      j++;
      if(tmp/10==0) break;
      k*=10;
      tmp/=10;
    }
    if(j!=0) tmp=0;
    ll l=0;
    while(j--){
      tmp+=array[l]*k;
      l++;
      k/=10;
    }
    x=y;
    y=tmp;
    tmp = x+y;
  }
  cout << y << endl;
  return 0;
}
