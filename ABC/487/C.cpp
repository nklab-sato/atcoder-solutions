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

// マス間の上下左右への移動を定義する
const vector<int> dx = {1, 0, -1, 0};
const vector<int> dy = {0, 1, 0, -1};

int main() {
  int n;
  cin >> n;
  vvi pan(n, vi(n));
  rep(i, n){
    rep(j, n){
      cin >> pan[i][j];
    }
  }

  // ABC007-C参考

  // 幅優先探索を実行するためのデータ構造
  // dist[x][y] はスタートマスからマス (x, y) までの最短路の長さ
  vvi dist(n, vi(n, INF));
  queue<pii> que;

  int sx=0, sy=0;
  // 初期条件
  que.push({sx, sy});
  dist[sx][sy] = 1;
  
  // 幅優先探索をスタート
  while (!que.empty()) {
    // 現在地はマス (x, y)
    auto [x, y] = que.front();
    que.pop();
    
    // 4 方向への移動を試す
    for (int dir = 0; dir < 4; ++dir) {
      int x2 = x + dx[dir];
      int y2 = y + dy[dir];
      
      // 新たなマスが場外の場合はダメ
      if (x2 < 0 || x2 >= n || y2 < 0 || y2 >= n) continue;
      
      // 現在のマスが偶数の場合
      if (dist[x][y]%2==0){
        // 今のマスよりも次のマスの方がかたさが同じか小さいとだめ
        if (pan[x2][y2] <= pan[x][y]) continue;
      }
      // 現在のマスが奇数の場合
      else{
        // 今のマスよりも次のマスの方がかたさが同じか大きいとだめ
        if (pan[x2][y2] >= pan[x][y]) continue;
      }
      
      // 新たなマスが今のマスより回数が同じか少ない場合はスキップ
      if (dist[x2][y2] !=INF) continue;
      
      // 新たなマスを訪問する
      que.push({x2, y2});
      dist[x2][y2] = dist[x][y] + 1;
      if(x2==n-1 && y2==n-1) break;
    }
  }
  if(dist[n-1][n-1]==INF) cout << -1 << el;
  else cout << dist[n-1][n-1] << el;
  return 0;
}
