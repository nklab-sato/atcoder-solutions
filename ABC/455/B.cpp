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
  int h, w;
  int ans=0;
  char c;
  cin >> h >> w;
  vector<vector<char>> array(h);
  rep(k, h){
    rep(l, w){
      cin >> c;
      array[k].pb(c);
    }
  }
  for(int h1=0; h1<h; h1++){
    for(int h2=h1; h2<h; h2++){
      for(int w1=0; w1<w; w1++){
        for(int w2=w1; w2<w; w2++){
          bool A=true;
          for(int i=h1; i<=h2; i++){
            for(int j=w1; j<=w2; j++){
              if(array[i][j]!=array[h1+h2-i][w1+w2-j]){
                A=false;
              }
            }
          }
          if(A) ans++;
        }
      }
    }
  }
  cout << ans << endl;
  return 0;
}
