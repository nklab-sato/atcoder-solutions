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
  char c;
  cin >> h >> w;
  vector<vector<char>> array(h);
  rep(i, h){
    rep(j, w){
      cin >> c;
      array[i].pb(c);
    }
  }
  bool a=true;
  while(a){
    rep(i, array.size()){
      rep(j, array[i].size()){
        if(array[i][j]=='#') {
          a=false;
          break;
        }
      }
      if(a){
        array.erase(array.begin());
        i--;
      }
    }
  }
  a=true;
  while(a){
    rep(i, array.size()){
      rep(j, array[i].size()){
        if(array[array.size()-i-1][j]=='#') {
          a=false;
          break;
        }
      }
      if(a){
        array.erase(array.begin()+array.size()-1);
        i--;
      }
    }
  }
  a=true;
  while(a){
    rep(i, array[0].size()){
      rep(j, array.size()){
        if(array[j][i]=='#') {
          a=false;
          break;
        }
      }
      if(a){
        rep(i, array.size()){
          array[i].erase(array[i].begin());
        }
        i--;
      }else{
        break;
      }
    }
  }
  a=true;
  while(a){
    rep(i, array[0].size()){
      rep(j, array.size()){
        if(array[j][array[0].size()-i-1]=='#') {
          a=false;
          break;
        }
      }
      if(a){
        rep(i, array.size()){
          array[i].erase(array[i].begin()+array[i].size()-1);
        }
        i--;
      }else{
        break;
      }
    }
  }
  rep(i, array.size()){
    rep(j, array[i].size()){
      cout << array[i][j];
    }
    cout << endl;
  }
  return 0;
}
