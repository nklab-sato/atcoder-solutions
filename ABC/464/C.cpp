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

  vector<int> A(n), D(n), B(n);
  // events[d] には、d日目に色が変化する鳥のインデックスを格納する
  vector<vector<int>> events(m + 1);

  vector<int> cnt(n + 1, 0); // 各色が現在何羽いるかをカウントする配列
  int ans = 0;               // 現在存在する色の種類数

  // 入力の受け取りと初期状態の構築
  for (int i = 0; i < n; i++) {
    cin >> A[i] >> D[i] >> B[i];
    
    // 最初はすべての鳥が色 A[i] だとしてカウント
    if (cnt[A[i]] == 0) {
      ans++; // 初めて登場した色なら種類数を+1
    }
    cnt[A[i]]++;
    
    // 色の変化を予定として登録 (D[i] は 1 以上 M 以下)
    events[D[i]].push_back(i);
  }

  // 1日目からM日目までシミュレーション
  for (int d = 1; d <= m; d++) {
    // d日目に色が変化する鳥についてのみ処理
    for (int i : events[d]) {
      int old_color = A[i];
      int new_color = B[i];

      // 色が変わらない場合はスキップ（A_i = B_i の場合の最適化）
      if (old_color == new_color) continue;

      // 古い色を減らす
      cnt[old_color]--;
      if (cnt[old_color] == 0) {
        ans--; // その色の鳥がいなくなったら種類数を-1
      }

      // 新しい色を増やす
      if (cnt[new_color] == 0) {
        ans++; // その色が新たに登場したら種類数を+1
      }
      cnt[new_color]++;
    }
    
    // d日目の結果を出力
    cout << ans << "\n";
  }
  return 0;
}
