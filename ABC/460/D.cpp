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
  cin >> h >> w;
  vector<vector<char>> array(h);
  vector<vector<char>> ans(h);
  rep(i, h){
    rep(j, w){
      char c;
      cin >> c;
      array[i].push_back(c);
    }
  }
  rep(i, 1000){
    copy(array.begin(), array.end(), ans.begin());
    rep(i, h){
      rep(j, w){
        if(array[i][j]=='.'){
          bool a=false;
          for(int k=max(0,i-1); k<=min(i+1,h-1); k++){
            for(int l=max(0,j-1); l<=min(j+1,w-1); l++){
              if(array[k][l]=='#') a=true;
            }
          }
          if(a) ans[i][j]='#';
        }else ans[i][j]='.';
      }
    }
    copy(ans.begin(), ans.end(), array.begin());
  }
  rep(i, h){
    rep(j, w){
      cout << ans[i][j];
    }
    cout << endl;
  }
  return 0;
}
