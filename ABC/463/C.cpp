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
  vector<pii> array; // (l, h) の順で格納する
  rep(i, n){
    int h, l;
    cin >> h >> l;
    array.pb({l, h}); // ソートしやすいように l を first にする
  }
  
  // 1. l の昇順にソート
  sort(all(array)); 
  
  // 2. 後ろから見た h の最大値（累積Max）を事前計算
  vector<int> suf_max(n + 1, -1); // 範囲外の時のために -1 などにする
  per(i, n){
    suf_max[i] = max(suf_max[i + 1], array[i].second);
  }
  
  int q;
  cin >> q;
  
  // l の値だけを取り出した配列を作っておくと二分探索しやすい
  vector<int> l_values(n);
  rep(i, n) l_values[i] = array[i].first;
  
  rep(k, q){
    int t;
    cin >> t;
    
    // 3. 二分探索で l > t となる最初のインデックスを取得
    auto it = upper_bound(all(l_values), t);
    int idx = distance(l_values.begin(), it);
    
    // idx 以降の最大の h を出力（見つからない場合は -1）
    cout << suf_max[idx] << "\n"; // endl より \n の方が高速
  }
  return 0;
}
