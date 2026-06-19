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
  string S;
  cin >> S;
  vector<char> array;
  vector<int> sum;
  int i=0;
  int j=0;
  while(i!=(int)size(S)){
    int k=(int)array.size();
    if(j==k){
      array.push_back(S[i]);
      sum.push_back((int)1);
      i++;
      j=0;
    }
    else if(S[i]==array[j]){
      sum[j]++;
      i++;
      j=0;
    }
    else j++;
  }
  int max = *max_element(sum.begin(), sum.end());
  vector<char> ans;
  rep(l, array.size()){
    if(max==sum[l]) ans.push_back(array[l]);
  }
  rep(m, size(S)){
    bool A=true;
    rep(n, ans.size()){
      if(S[m]==ans[n]) A=false;
    }
    if(A) cout << S[m];
  }
  cout << endl;
  return 0;
}
