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
  ll n;
  cin >> n;
  vector<vector<int>> array(n);
  ll j=0;
  while(n--){
    rep(h, j+1){
      array[j].push_back(0);
    }
    rep(i, n){
      ll c;
      cin >> c;
      array[j].push_back(c);
    }
    j++;
  }
  rep(k, j-2){
    for(ll l=k+1; l<j-1; l++){
      for(ll m=l+1; m<j; m++){
        if(array[k][m] > array[k][l] + array[l][m]){
          cout << "Yes" << endl;
          return 0;
        }
      }
    }
  }
  cout << "No" << endl;
  return 0;
}
