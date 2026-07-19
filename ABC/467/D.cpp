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
  int px, py, qx, qy, rx, ry, sx, sy;
  
  while (n--) {
    ll px, py, qx, qy, rx, ry, sx, sy;
    cin >> px >> py >> qx >> qy >> rx >> ry >> sx >> sy;

    // L1: a1*X + b1*Y = c1 (線分PQの垂直二等分線)
    ll a1 = px - qx;
    ll b1 = py - qy;
    ll c1 = px * px - qx * qx + py * py - qy * qy;

    // L2: a2*X + b2*Y = c2 (線分RSの垂直二等分線)
    ll a2 = rx - sx;
    ll b2 = ry - sy;
    ll c2 = rx * rx - sx * sx + ry * ry - sy * sy;

    // 行列式 (a1*b2 - a2*b1)
    // これが 0 でなければ傾きが異なり、必ず1つの交点を持つ
    ll det = a1 * b2 - a2 * b1;

    if (det != 0) {
      cout << "Yes" << endl;
    } else {
      // 平行な場合、2つの直線が「全く同じ直線」かを判定する
      // a1/a2 = c1/c2 かつ b1/b2 = c1/c2 であるか？（クロス掛けで判定）
      // ※座標が最大10^9の場合、c1*a2 等は10^27になり64bit整数を溢れるため __int128_t を使用
      __int128_t A1 = a1, B1 = b1, C1 = c1;
      __int128_t A2 = a2, B2 = b2, C2 = c2;

      YN(A1 * C2 == A2 * C1 && B1 * C2 == B2 * C1);
    }
  }
  return 0;
}
