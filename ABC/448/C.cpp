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
  int n, q;
  cin >> n >> q;
  vector<pair<int, int>> array(n);
  rep(i, n){
    cin >> array[i].first;
    array[i].second = i+1;
  }
  sort(array.begin(), array.end());
  rep(j, q){
    int k;
    cin >> k;
    vector<int> B(k);
    rep(l, k) cin >> B[l];
    int i=0;
    int l=0;
    while(true){
      if(B[l]==array[i].second){
        i++;
        l=0;
      }else{
        l++;
        if(l==k){
          cout << array[i].first << endl;
          break;
        }
      }
    }
  }
  return 0;
}
