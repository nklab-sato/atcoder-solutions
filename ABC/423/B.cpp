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
  vector<int> array;
  
  int first_one = -1;
  int last_one = -1;
  
  rep(i, n){
    int c;
    cin >> c;
    array.pb(c);
    
    // 1が入力されたら位置を記録
    if (c == 1) {
      if (first_one == -1) {
        first_one = i; // 最初の1の位置
      }
      last_one = i;    // 最後の1の位置（上書きし続ける）
    }
  }
  
  // 1が1つもなかった場合
  if (first_one == -1) {
    cout << 0 << endl;
  } else {
    // 挟まれた空間の大きさを計算
    cout << last_one - first_one << endl;
  }
}
