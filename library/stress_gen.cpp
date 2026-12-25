// 参照URL: https://github.com/nklab-sato/atcoder-solutions
// 小さいランダム入力を1つ出力する。引数のシードが同じなら、同じ入力になる
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

mt19937_64 rng;

// l 以上 r 以下の整数
ll rnd(ll l, ll r) { return uniform_int_distribution<ll>(l, r)(rng); }

int main(int argc, char* argv[]) {
  rng.seed(argc > 1 ? atoll(argv[1]) : 0);

  // TODO: 問題の入力形式に合わせて書く。値は小さく、範囲は狭くする

  return 0;
}
