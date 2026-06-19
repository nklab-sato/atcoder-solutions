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
  int x;
  cin >> x;
  rep(i, x){
    string s;
    cin >> s;
    if(s[0]=='a' || s[0]=='b' || s[0]=='c') cout << 2;
    else if(s[0]=='d' || s[0]=='e' || s[0]=='f') cout << 3;
    else if(s[0]=='g' || s[0]=='h' || s[0]=='i') cout << 4;
    else if(s[0]=='j' || s[0]=='k' || s[0]=='l') cout << 5;
    else if(s[0]=='m' || s[0]=='n' || s[0]=='o') cout << 6;
    else if(s[0]=='p' || s[0]=='q' || s[0]=='r' || s[0]=='s') cout << 7;
    else if(s[0]=='t' || s[0]=='u' || s[0]=='v') cout << 8;
    else cout << 9;
  }
  return 0;
}
