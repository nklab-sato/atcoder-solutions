#include <bits/stdc++.h>
using namespace std;
using ll = long long;
using ull = unsigned long long;
using ld = long double;
using pii = pair<int,int>;
using pll = pair<ll,ll>;
using vi = vector<int>;
using vll = vector<ll>;
using vvi = vector<vi>;
using vvll = vector<vll>;
using vpii = vector<pii>;
using vpll = vector<pll>;
template<class T> using V = vector<T>;
#define rep(i,a) for(int i=(0); i<(a); ++i)
#define per(i,a) for(int i=(a)-1; i>=(0); --i)
#define all(x) (x).begin(), (x).end()
#define rall(x) (x).rbegin(), (x).rend()
#define sz(x) int((x).size())
#define YN(cond) cout << ((cond) ? "Yes" : "No") << '\n'
#define pb push_back
#define em emplace_back
#define fi first
#define se second
#define debug(x) cerr << #x << " = " << x << '\n'
template<class T> inline bool chmax(T& a, T b) { if (a < b) { a = b; return 1; } return 0; }
template<class T> inline bool chmin(T& a, T b) { if (a > b) { a = b; return 1; } return 0; }
const int INF = (int)1e9;
const ll LINF = (ll)4e18;
const ld EPS = 1e-12;
const ld PI = acosl(-1.0L);
const ll MOD1 = 1000000007;
const ll MOD2 = 998244353;
template<class T> istream& operator>>(istream& is, vector<T>& v) {
  for (auto& x : v) is >> x;
  return is;
}
template<class T> ostream& operator<<(ostream& os, const vector<T>& v) {
  os << "[";
  for (int i = 0; i < (int)v.size(); i++) os << v[i] << (i + 1 < (int)v.size() ? "," : "");
  return os << "]";
}
template<class T, class U> ostream& operator<<(ostream& os, const pair<T,U>& p) {
  return os << "(" << p.first << "," << p.second << ")";
}

struct FastIO {
  FastIO() { ios::sync_with_stdio(false); cin.tie(nullptr); }
} fastio_init;

int main() {
  int n;
  cin >> n;
  vi a(n), b(n);
  int mae=0;
  bool renzoku=true;
  cin >> a;
  rep(i, n){
    cin >> b[i];
    if(renzoku && a[i]==b[i]) mae++;
    else renzoku=false;
  }
  if(mae==n){
    cout << "Yes" << endl;
    return 0;
  }
  int chukan_1=mae;
  for(int j=mae;j<n-1;j++){
    if(a[j]==b[j+1]) chukan_1++;
    else break;
  }
  if(chukan_1==n-1 && a[n-1]==b[mae]){
    cout << "Yes" << endl;
    return 0;
  }
  int chukan_2=mae;
  for(int k=mae;k<n-1;k++){
    if(a[k+1]==b[k]) chukan_2++;
    else break;
  }
  if(chukan_2==n-1 && b[n-1]==a[mae]){
    cout << "Yes" << endl;
    return 0;
  }
  int ushiro=max(chukan_1, chukan_2)+1;
  for(int j=ushiro;j<n;j++){
    if(a[j]==b[j]) ushiro++;
    else break;
  }
  if(ushiro==n && (b[mae]==a[chukan_1] || a[mae]==b[chukan_2])){
    cout << "Yes" << endl;
    return 0;
  }
  cout << "No" << endl;
  return 0;
}
