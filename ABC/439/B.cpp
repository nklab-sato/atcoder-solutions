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
  int n;
  cin >> n;
  // これまでに出た数字を記録するセット
  set<int> visited;
  
  // n が 1 になるか、すでに一度出た数字（ループ）に到達するまで繰り返す
  while(n != 1 && !visited.count(n)) {
    visited.insert(n); // 現在の n を記録
    
    int wa=0;
    while(n!=0){
      wa+=(n%10)*(n%10);
      n/=10;
    }
    n=wa;
  }
  if(n==1) cout << "Yes" << endl;
  else cout << "No" << endl;
  return 0;
}
