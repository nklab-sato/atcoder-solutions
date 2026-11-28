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
  char a[5][5];
  int maru=0;
  int bingo=0;
  rep(i, 5){
    maru = 0;
    rep(j, 5){
      cin >> a[i][j];
      if(a[i][j]=='o') maru++;
    }
    if(maru>bingo) bingo=maru;
  }
  rep(j, 5){
    maru = 0;
    rep(i, 5){
      cin >> a[i][j];
      if(a[i][j]=='o') maru++;
    }
    if(maru>bingo) bingo=maru;
  }
  maru = 0;
  if(a[0][0]=='o') maru++;
  if(a[1][1]=='o') maru++;
  if(a[2][2]=='o') maru++;
  if(a[3][3]=='o') maru++;
  if(a[4][4]=='o') maru++;
  if(maru>bingo) bingo=maru;
  maru = 0;
  if(a[0][4]=='o') maru++;
  if(a[1][3]=='o') maru++;
  if(a[2][2]=='o') maru++;
  if(a[3][1]=='o') maru++;
  if(a[4][0]=='o') maru++;
  if(maru>bingo) bingo=maru;
  cout << 5-bingo << endl;
  return 0;
}
