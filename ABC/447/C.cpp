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
  string S, T;
  cin >> S >> T;
  vector<char> S_A;
  vector<char> T_A;
  int ans=0;
    rep(s, size(S)){
      if(S[s]!='A') S_A.push_back(S[s]);
    }
    rep(t, size(T)){
      if(T[t]!='A') T_A.push_back(T[t]);
    }
    if(S_A!=T_A) cout << -1 << endl;
    else{
      int j=0;
      int k=0;
      int l=0;
      rep(i, S_A.size()){
        while(j!=size(S)){
          if(S_A[i]==S[j]){
            while(k!=size(T)){
              if(T_A[i]==T[k]){
                break;
              }else k++;
            }
            ans+=abs(-l+j-k);
            l+=-l+j-k;
            break;
          }else j++;
        }
      }
      cout << ans+abs(((int)size(S)-j-1)-((int)size(T)-k-1)) << endl;
    }
  return 0;
}
