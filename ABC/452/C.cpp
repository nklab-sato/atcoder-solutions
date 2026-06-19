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
  vector<int> arrayA;
  vector<int> arrayB;
  rep(_, n){
    int a,b;
    cin >> a >> b;
    arrayA.push_back(a);
    arrayB.push_back(b);
  }
  int m;
  cin >> m;
  vector<string> arrayS;
  rep(_, m){
    string s;
    cin >> s;
    arrayS.push_back(s);
  }
  rep(i, m){
    if(arrayS[i].size()!=n) cout << "No" << endl;
    else{
      rep(j, n){
        
      }
    }
  }
  cout << x << endl;
  return 0;
}
