# vector 使い方まとめ

## vector関連の型エイリアス

| 記法 | 実体 | 用途 |
|---|---|---|
| `vi` | `vector<int>` | intのリスト |
| `vll` | `vector<ll>`（`ll` = `long long`） | long longのリスト |
| `vvi` | `vector<vector<int>>` | 2次元int配列（グリッド、隣接リストなど） |
| `vvll` | `vector<vector<ll>>` | 2次元long long配列 |
| `vpii` | `vector<pair<int,int>>` | (int, int)のペアのリスト（座標、辺など） |
| `vpll` | `vector<pair<ll,ll>>` | (ll, ll)のペアのリスト |
| `V<T>` | `vector<T>` | 任意の型のvectorを短く書くためのエイリアス |

例で使うマクロの意味：`pb`=`push_back`、`em`=`emplace_back`、`fi`/`se`=`pair`の`first`/`second`、`all(x)`=`x.begin(), x.end()`、`rall(x)`=`x.rbegin(), x.rend()`、`sz(x)`=`int(x.size())`。

## `V<T>` の使い方

`V<T>` は `vector<T>` を短く書くためのテンプレートエイリアス。`vi`や`vpii`のように名前が決まっていない型のvectorを作りたいときに使う。

```cpp
V<int> v(n);          // vector<int> v(n); と同じ（viと書けるならviの方が短い）
V<double> v(n);       // vector<double> v(n);（小数を扱いたいとき）
V<string> v(n);       // vector<string> v(n);（文字列のリスト）
V<char> v(n);         // vector<char> v(n);
V<bool> v(n);         // vector<bool> v(n);（ただし特殊化されており、参照が取れない点に注意）
V<pii> v(n);          // vector<pair<int,int>> v(n); と同じ（vpiiと書ける場合はvpiiの方が短い）
V<V<int>> v(n);       // vector<vector<int>> v(n); と同じ（vviと書ける場合はvviの方が短い）
```

**使い分けの目安：**
- `int`のvector→`vi`、`ll`のvector→`vll`、`pii`のvector→`vpii`のように、テンプレートに**専用の短縮名がある型**はそちらを優先する
- `double`, `string`, `char`, `bool`, 独自の`struct`など、専用の短縮名が**ない型**のvectorを作るときに`V<T>`を使う

```cpp
struct Edge { int to; ll cost; };
V<Edge> edges(m);      // 独自構造体のvectorも V<T> で簡潔に書ける
```

計算量：`V<T> v(n)`の初期化は他のvectorと同様 $O(n)$（各要素のデフォルト構築コストが$O(1)$の場合）。

---

## 1. 宣言・初期化

```cpp
vi v;              // 空のvector
vi v(n);           // 要素数nで初期化（各要素は0）
vi v(n, -1);       // 要素数nで初期化（各要素を-1に）
vi v = {1, 2, 3};  // 初期値を直接指定
```

**計算量：**
- `vi v;`（空で作る）：$O(1)$
- `vi v(n)` / `vi v(n, x)`：要素数n個の初期化が走るため $O(n)$
- `vi v = {1,2,3}`：初期化リストの要素数を$k$として $O(k)$

## 2. 要素の追加

```cpp
vi v;
v.push_back(5);    // 末尾に5を追加
v.pb(5);           // ↑と同じ（テンプレートの pb マクロ）
v.emplace_back(5); // 末尾に5を追加（コピー無しで直接構築、pairやstructで有利）
v.em(5);           // ↑と同じ（テンプレートの em マクロ）
```

添字アクセスでも入れられる（事前にサイズ確保が必要）。

```cpp
vi v(n);
v[0] = 5;
v[1] = 10;
```

**計算量：**
- `push_back` / `emplace_back`：ならし $O(1)$（内部でメモリ拡張が発生した回だけ一時的に $O(n)$。n回の`push_back`合計では $O(n)$）
- 添字アクセス `v[i]`：$O(1)$
- `v.insert(it, x)`（先頭や途中への挿入）：挿入位置以降の要素をずらす必要があり $O(n)$
- `v.erase(it)`（途中の削除）：同様に $O(n)$

## 3. 一括入力・デバッグ出力

テンプレートに `cin >> vector`、`cerr << vector` のオーバーロードを追加済みなので、
1要素ずつ書かなくてよい。

```cpp
int n; cin >> n;
vi v(n);
cin >> v;          // v[0]~v[n-1]をまとめて入力
cerr << v;         // [1,2,3] の形でデバッグ出力
```

**計算量：** どちらも $O(n)$。

## 4. `vvi`（2次元vector）

「intのリスト」を複数まとめて持つ。行ごとの要素数が違っても良い（可変長）。

```cpp
vvi g(n);              // n行、各行は空のvi
g[0].pb(1);
g[0].pb(2);
// g[0] == [1, 2]

vvi grid(n, vi(m));       // n×m、初期値は全て0
vvi grid(n, vi(m, -1));   // n×m、初期値を-1で埋める
```

**主な用途：**
- グリッド問題（`grid[y][x]`のようにアクセス）
- グラフの隣接リスト（`g[u]`にuから行ける頂点を`push_back`していく）
- 2次元累積和 など

**計算量：**
- `vvi grid(n, vi(m))`の初期化：$O(nm)$
- アクセス `g[i][j]`：$O(1)$
- 全要素の走査（二重for）：$O(nm)$（n行×m列の場合）
- 隣接リストとしての全走査：頂点数$V$、辺数$E$として $O(V+E)$

## 5. `vpii`（pairのvector）

「(int, int)のペア」を1つの要素として複数持つ。各要素は必ず2つのintの組。

```cpp
vpii p(n);
p[0] = {1, 2};
p.pb({3, 4});
// p == [(1,2), (3,4)]

// first/secondでのアクセス
cout << p[0].fi << " " << p[0].se << endl;  // 1 2 （fi/seはテンプレートのマクロ）
```

**主な用途：**
- 座標のリスト `(x, y)`
- 辺のリスト `(u, v)`
- 「値とインデックス」のペア `(value, index)`（ソート後も元のインデックスを追いたい時など）

**計算量：**
- `vpii p(n)`の初期化：$O(n)$
- アクセス `p[i]` / `p[i].fi` / `p[i].se`：$O(1)$
- `pb({a,b})`：ならし $O(1)$

## 6. `vvi` と `vpii` の違い

| | `vvi` | `vpii` |
|---|---|---|
| 中身 | intのvector（可変長） | intのペア（常に2個固定） |
| イメージ | 「行ごとに好きな数だけ値を持てるリストのリスト」 | 「2個1組のデータがn個並んだリスト」 |
| 典型例 | グラフの隣接リスト、グリッド | 辺のリスト、座標のリスト |
| アクセス例 | `g[i][j]`（i行j列目） | `p[i].fi`, `p[i].se`（i番目のペアの1個目・2個目） |
| 要素数を後から増やす | `g[i].pb(x)`（行の中に追加） | `p.pb({a,b})`（新しいペアを追加） |
| 全要素走査の計算量 | $O(nm)$（二重ループ） | $O(n)$（一重ループ） |

**判断の目安：**
- 「1つのグループに何個入るか分からない・可変」→ `vvi`
- 「常に2つで1セット」→ `vpii`

## 7. ソート・走査での注意点

```cpp
vi v = {3, 1, 2};
sort(all(v));            // 昇順ソート

vpii p = {{2,1}, {1,5}};
sort(all(p));            // firstを優先して昇順ソート（同じならsecondで比較）
// p == [(1,5), (2,1)]

vvi g(3);
g[0].pb(1);
for (int x : g[0]) cout << x << " ";  // 範囲for文で1行分をなめる
```

`vpii`はデフォルトで`first`優先、同値なら`second`で比較してソートされる（`pair`の標準の比較演算子による）。

**計算量：**
- `sort(all(v))` / `sort(all(p))`：要素数nに対して $O(n \log n)$（比較コストが$O(1)$の場合）
- 範囲for文での全走査：$O(n)$（vviの各行の場合はその行の要素数分）

## 8. 計算・カウント系
`<numeric>` や `<algorithm>` を使う。

- **`accumulate(all(v), 0)`**：配列の要素の総和を求める。初期値を`0ll`にすると`long long`型で計算され、オーバーフローを防げる。計算量 $O(n)$。
- **`count(all(v), x)`**：配列の中に値`x`がいくつあるか数える。計算量 $O(n)$。
- **`count_if(all(v), 判定関数)`**：条件を満たす要素の数を数える。判定関数にはラムダ式を渡すのが主流。計算量 $O(n)$（判定関数の呼び出し1回が$O(1)$の場合）。

## 9. 最大値・最小値系
`<algorithm>`に含まれる。戻り値はイテレータなので、値を取るには先頭に`*`をつける。

- **`*max_element(all(v))`**：配列内の最大値を取得する。計算量 $O(n)$。
- **`*min_element(all(v))`**：配列内の最小値を取得する。計算量 $O(n)$。

## 10. 並び替え・変形系
配列の中身を直接書き換える。`<algorithm>`に含まれる。

- **`sort(all(v))`**：昇順にソートする。計算量 $O(n \log n)$。
- **`sort(all(v), greater<int>())`**：降順にソートする。計算量 $O(n \log n)$。
- **`reverse(all(v))`**：要素の並びを反転させる（ソートではなく現在の並びを逆にするだけ）。計算量 $O(n)$。
- **`v.erase(unique(all(v)), v.end())`**：重複を削除してユニークな要素だけにする。事前に`sort`が必須（隣り合う重複しか削除できないため）。`unique`自体は $O(n)$、`erase`部分も $O(n)$だが、事前の`sort`が $O(n \log n)$かかるため全体では $O(n \log n)$。

## 11. 二分探索系（ソート済み配列であること）
計算量 $O(\log N)$ で検索する。`<algorithm>`に含まれる。

- **`binary_search(all(v), x)`**：`x`が存在するかを`true`/`false`で返す。計算量 $O(\log n)$。
- **`lower_bound(all(v), x) - v.begin()`**：`x`以上となる最初の要素のインデックスを返す。計算量 $O(\log n)$。
- **`upper_bound(all(v), x) - v.begin()`**：`x`より大きい最初の要素のインデックスを返す。計算量 $O(\log n)$。

※ いずれも事前に`sort`（$O(n \log n)$）が済んでいることが前提。未ソートの配列に対して使うと正しい結果が得られない。

## 12. 判定関数（ラムダ式）の書き方

### 12.1 基本形
```cpp
[](引数の型 変数名) { return 条件式; }
```

例：偶数だけを数える
```cpp
vi v = {1, 2, 3, 4, 5, 6};
int even_count = count_if(all(v), [](int x) {
    return x % 2 == 0;
});
// even_count == 3
```
計算量：`count_if`全体で $O(n)$（ラムダ式呼び出し自体は $O(1)$ × n回）。

例：絶対値の小さい順にソート（引数を2つにすると比較関数になる）
```cpp
vi v = {3, -1, -4, 2};
sort(all(v), [](int a, int b) {
    return abs(a) < abs(b);
});
// v == {-1, 2, 3, -4}
```
計算量：$O(n \log n)$（比較関数自体が $O(1)$ の場合）。

### 12.2 外の変数を使う場合（キャプチャ）
外側の変数（`main`内で受け取った基準値など）を条件式で使いたいときは `[&]`（参照キャプチャ）を使う。

```cpp
int n, k;
cin >> n >> k;
vi v(n);
for (int i = 0; i < n; i++) cin >> v[i];

int over_k = count_if(all(v), [&](int x) {
    return x > k;
});
```

迷ったら常に `[&]` を使えば、外の変数をすべて利用できるため安全。キャプチャ自体のコストは無視できる（$O(1)$）。

### 12.3 通常の関数として定義する書き方
処理が長く複雑な場合は、`main`の外に通常の関数として定義し、関数名をそのまま渡すこともできる。

```cpp
bool isEven(int x) {
    return x % 2 == 0;
}

int main() {
    vi v = {1, 2, 3, 4, 5};
    int cnt = count_if(all(v), isEven);
    cout << cnt << endl;
}
```
計算量：ラムダ式版と同じく $O(n)$。