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
  int A[3][3]={0};
  rep(i, 3){
    rep(j, 6){
      int c;
      cin >> c;
      if(c==4) A[i][0]++;
      else if(c==5) A[i][1]++;
      else if(c==6) A[i][2]++;
    }
  }
  // 0=4, 1=5, 2=6 に対応するインデックスの配列
  vector<int> p = {0, 1, 2};
  double ans=0.0;
  do {
    ans += (A[0][p[0]] / 6.0) * (A[1][p[1]] / 6.0) * (A[2][p[2]] / 6.0);
  } while (next_permutation(p.begin(), p.end()));
  cout << ans << endl;
  return 0;
}
