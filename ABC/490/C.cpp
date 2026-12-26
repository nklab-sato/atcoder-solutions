// 参照URL: https://github.com/nklab-sato/atcoder-solutions
#include <bits/stdc++.h>
using namespace std;
using ll = long long;
using ull = unsigned long long;
using ld = long double;
using pii = pair<int, int>;
using pll = pair<ll, ll>;
using vi = vector<int>;
using vll = vector<ll>;
using vvi = vector<vi>;
using vvll = vector<vll>;
using vpii = vector<pii>;
using vpll = vector<pll>;
template<class T> using V = vector<T>;
#define rep(i, a) for (int i = (0); i < (a); ++i)
#define rep2(i, a, b) for (int i = (a); i < (b); ++i)
#define per(i, a) for (int i = (a) - 1; i >= (0); --i)
#define per2(i, a, b) for (int i = (b) - 1; i >= (a); --i)
#define all(x) (x).begin(), (x).end()
#define rall(x) (x).rbegin(), (x).rend()
#define sz(x) int((x).size())
#define YN(cond) cout << ((cond) ? "Yes" : "No") << '\n'
#define pb push_back
#define em emplace_back
#define fi first
#define se second
#define el '\n'
#define debug(x) cerr << #x << " = " << (x) << '\n'
const int INF = 1001001001;
const ll LINF = 1001001001001001001LL;
const ld EPS = 1e-12;
const ld PI = acosl(-1.0L);
const ll MOD1 = 1000000007;
const ll MOD2 = 998244353;
template<class T> inline bool chmax(T& a, T b) { if (a < b) { a = b; return 1; } return 0; }
template<class T> inline bool chmin(T& a, T b) { if (a > b) { a = b; return 1; } return 0; }
template<class T> istream& operator>>(istream& is, vector<T>& v) {
  for (auto& x : v) is >> x;
  return is;
}
template<class T> ostream& operator<<(ostream& os, const vector<T>& v) {
  for (int i = 0; i < (int)v.size(); i++) os << v[i] << (i + 1 < (int)v.size() ? " " : "");
  return os;
}
template<class T, class U> istream& operator>>(istream& is, pair<T, U>& p) {
  return is >> p.first >> p.second;
}
template<class T, class U> ostream& operator<<(ostream& os, const pair<T, U>& p) {
  return os << p.first << " " << p.second;
}

struct FastIO {
  FastIO() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cout << fixed << setprecision(15);
  }
} fastio_init;

int main() {
  int w;
  cin >> w;
  vector<char> s1(w), s2(w), s1_c(w), s2_c(w);
  rep(i, w){
    cin >> s1[i];
    s1_c[i] = s1[i];
  }
  rep(i, w){
    cin >> s2[i];
    s2_c[i] = s2[i];
  }
  auto i=find(all(s1), '.');
  auto j=find(all(s2), '.');
  size_t i_i = distance(s1.begin(), i);
  size_t j_i = distance(s2.begin(), j);
  auto k=find(s1.begin()+i_i, s1.end(), '#');
  auto l=find(s2.begin()+j_i, s2.end(), '#');
  int ans=0;
  while(i!=s1.end() || j!=s2.end()){
    size_t k_i = distance(s1.begin(), k);
    size_t l_i = distance(s2.begin(), l);
    // if(i_i<j_i || (i_i==j_i && (k_i-i_i)%2==1 && (l_i-j_i)%2==0) || (i_i==j_i && (k_i-i_i)%2==(l_i-j_i)%2 && k_i<=l_i)){
    if(i_i < j_i || (i_i == j_i && (k_i == l_i || (k_i < l_i && (k_i-i_i)%2 == 1) || (k_i > l_i && (l_i-j_i)%2 == 0)))){
      s1[i_i]='#';
      ans++;
      s2[i_i]='#';
      s1[min((int)i_i+1, w-1)]='#';
    }else{
      s2[j_i]='#';
      ans++;
      s1[j_i]='#';
      s2[min((int)j_i+1, w-1)]='#';
    }
    i=find(all(s1), '.');
    j=find(all(s2), '.');
    i_i = distance(s1.begin(), i);
    j_i = distance(s2.begin(), j);
    k=find(s1.begin()+i_i, s1.end(), '#');
    l=find(s2.begin()+j_i, s2.end(), '#');
  }
  cout << ans << el;
  return 0;
}
