#!/bin/bash

usage() {
    echo "Usage: ./setup.sh <Contest>"
    echo "  ABC : ./setup.sh 445     (または abc445)"
    echo "  PAST: ./setup.sh past24"
    exit 1
}

# コンテスト番号が入力されているかチェック
if [ -z "$1" ]; then
    usage
fi

ARG_LOWER="${1,,}"

# 引数からコンテスト種別・番号・作成する問題を決める
if [[ "$ARG_LOWER" =~ ^past([0-9]+)$ ]]; then
    CONTEST_TYPE="PAST"
    CONTEST_NUM="${BASH_REMATCH[1]}"
    PROBS=(A B C D E F G H I J K L M N O)
elif [[ "$ARG_LOWER" =~ ^(abc)?([0-9]+)$ ]]; then
    CONTEST_TYPE="ABC"
    CONTEST_NUM="${BASH_REMATCH[2]}"
    PROBS=(A B C)
else
    usage
fi

DIR_PATH="$HOME/atcoder/$CONTEST_TYPE/$CONTEST_NUM"

# ディレクトリの作成
mkdir -p "$DIR_PATH"

# テンプレートの定義
TEMPLATE=$(cat << 'EOF'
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
  int n;
  cin >> n;

  cout << n << el;
  return 0;
}
EOF
)

# 問題ファイルを作成し、テンプレートを書き込む
for prob in "${PROBS[@]}"; do
    FILE_PATH="$DIR_PATH/$prob.cpp"
    # すでにファイルが存在する場合は上書きしない（安全対策）
    if [ ! -f "$FILE_PATH" ]; then
        echo "$TEMPLATE" > "$FILE_PATH"
        echo -e "\033[32mCreated : $FILE_PATH\033[0m"
    else
        echo -e "\033[33mSkipped : $FILE_PATH (Already exists)\033[0m"
    fi
done

echo -e "\033[36m=== Setup Complete: ${CONTEST_TYPE}${CONTEST_NUM} ===\033[0m"

# VS CodeでA.cppを自動的に開く
if command -v code >/dev/null 2>&1; then
    code "$DIR_PATH/A.cpp"
fi
