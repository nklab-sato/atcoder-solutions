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
  int n, m;
  cin >> n >> m;
  vector<int> A(n), B(m);
  rep(_, n) cin >> A[_];
  rep(_, m) cin >> B[_];
  sort(A.begin(), A.end());
  sort(B.begin(), B.end());
  int ans=0;
  while(n-- && B.size()>0){
    if(2*A[n]>=B[B.size()-1]){
      ans++;
    }else{
      n++;
    }
    B.pop_back();
  }
  cout << ans << endl;
  return 0;
}
