# C++ データ構造・アルゴリズム 使い方まとめ

## vector関連の型エイリアス

| 記法 | 実体 | 用途 |
| --- | --- | --- |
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

* `int`のvector→`vi`、`ll`のvector→`vll`、`pii`のvector→`vpii`のように、テンプレートに**専用の短縮名がある型**はそちらを優先する
* `double`, `string`, `char`, `bool`, 独自の`struct`など、専用の短縮名が**ない型**のvectorを作るときに`V<T>`を使う

```cpp
struct Edge { int to; ll cost; };
V<Edge> edges(m);      // 独自構造体のvectorも V<T> で簡潔に書ける
```

**計算量：** `V<T> v(n)`の初期化は他のvectorと同様 $O(n)$（各要素のデフォルト構築コストが $O(1)$ の場合）。

---

## 1. 宣言・初期化

```cpp
vi v;              // 空のvector
vi v(n);           // 要素数nで初期化（各要素は0）
vi v(n, -1);       // 要素数nで初期化（各要素を-1に）
vi v = {1, 2, 3};  // 初期値を直接指定
```

**計算量：**

* `vi v;`（空で作る）：$O(1)$
* `vi v(n)` / `vi v(n, x)`：要素数n個の初期化が走るため $O(n)$
* `vi v = {1,2,3}`：初期化リストの要素数をkとして $O(k)$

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

* `push_back` / `emplace_back`：ならし $O(1)$（内部でメモリ拡張が発生した回だけ一時的に $O(n)$。n回の`push_back`合計では $O(n)$）
* 添字アクセス `v[i]`：$O(1)$
* `v.insert(it, x)`（先頭や途中への挿入）：挿入位置以降の要素をずらす必要があり $O(n)$
* `v.erase(it)`（途中の削除）：同様に $O(n)$

## 3. 一括入力・デバッグ出力

テンプレートに `cin >> vector`、`cerr << vector` のオーバーロードを追加済みなので、1要素ずつ書かなくてよい。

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

vvi grid(n, vi(m));        // n×m、初期値は全て0
vvi grid(n, vi(m, -1));    // n×m、初期値を-1で埋める
```

**主な用途：**

* グリッド問題（`grid[y][x]`のようにアクセス）
* グラフの隣接リスト（`g[u]`にuから行ける頂点を`push_back`していく）
* 2次元累積和 など

**計算量：**

* `vvi grid(n, vi(m))`の初期化：$O(nm)$
* アクセス `g[i][j]`：$O(1)$
* 全要素の走査（二重for）：$O(nm)$（n行×m列の場合）
* 隣接リストとしての全走査：頂点数V、辺数Eとして $O(V+E)$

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

* 座標のリスト `(x, y)`
* 辺のリスト `(u, v)`
* 「値とインデックス」のペア `(value, index)`（ソート後も元のインデックスを追いたい時など）

**計算量：**

* `vpii p(n)`の初期化：$O(n)$
* アクセス `p[i]` / `p[i].fi` / `p[i].se`：$O(1)$
* `pb({a,b})`：ならし $O(1)$

## 6. `vvi` と `vpii` の違い

|  | `vvi` | `vpii` |
| --- | --- | --- |
| 中身 | intのvector（可変長） | intのペア（常に2個固定） |
| イメージ | 「行ごとに好きな数だけ値を持てるリストのリスト」 | 「2個1組のデータがn個並んだリスト」 |
| 典型例 | グラフの隣接リスト、グリッド | 辺のリスト、座標のリスト |
| アクセス | `g[i][j]`（i行j列目） | `p[i].fi`, `p[i].se`（i番目のペアの1個目・2個目） |
| 追加 | `g[i].pb(x)`（行の中に追加） | `p.pb({a,b})`（新しいペアを追加） |
| 走査計算量 | $O(nm)$（二重ループ） | $O(n)$（一重ループ） |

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

* `sort(all(v))` / `sort(all(p))`：要素数nに対して $O(n \log n)$
* 範囲for文での全走査：$O(n)$

## 8. 計算・カウント系（`<numeric>`, `<algorithm>`）

* **`accumulate(all(v), 0ll)`**：配列の総和。初期値を`0ll`にすると`long long`型で計算されオーバーフローを防げる。計算量 $O(n)$。
* **`count(all(v), x)`**：配列の中に値`x`がいくつあるか数える。計算量 $O(n)$。
* **`count_if(all(v), 判定関数)`**：条件を満たす要素の数を数える。計算量 $O(n)$。

## 9. 最大値・最小値系（`<algorithm>`）

戻り値はイテレータなので、値を取るには先頭に`*`をつける。

* **`*max_element(all(v))`**：配列内の最大値を取得する。計算量 $O(n)$。
* **`*min_element(all(v))`**：配列内の最小値を取得する。計算量 $O(n)$。

## 10. 並び替え・変形系（`<algorithm>`）

* **`sort(all(v))`**：昇順にソート。計算量 $O(n \log n)$。
* **`sort(all(v), greater<int>())`**：降順にソート。計算量 $O(n \log n)$。
* **`reverse(all(v))`**：現在の並びを反転させる。計算量 $O(n)$。
* **`v.erase(unique(all(v)), v.end())`**：重複を削除してユニークな要素だけにする。事前に`sort`が必須。全体で $O(n \log n)$。

## 11. 二分探索系（`<algorithm>`）

計算量 $O(\log n)$ で検索する。**事前に`sort`されていることが必須条件。**

* **`binary_search(all(v), x)`**：`x`が存在するかを`true`/`false`で返す。
* **`lower_bound(all(v), x) - v.begin()`**：`x`**以上**となる最初の要素のインデックスを返す。
* **`upper_bound(all(v), x) - v.begin()`**：`x`**より大きい**最初の要素のインデックスを返す。

## 12. 判定関数（ラムダ式）の書き方

```cpp
vi v = {1, 2, 3, 4, 5, 6};
int even_count = count_if(all(v), [](int x) {
    return x % 2 == 0;
});
```

外側の変数（`main`内で受け取った変数など）を使いたいときは `[&]`（参照キャプチャ）を使う。

```cpp
int k; cin >> k;
int over_k = count_if(all(v), [&](int x) {
    return x > k;
});
```

---

## 13. `set`（集合・名簿）

「同じ要素は1つだけ」「常にソートされる」「検索が爆速」という特徴を持つデータ構造。重複の除去や、「過去に出現したか？」の管理に使う。

```cpp
set<int> s;

s.insert(5);       // 追加
s.insert(3);
s.insert(5);       // 重複は無視される（中身は {3, 5} のまま）

if (s.count(3)) {  // 存在確認（1なら存在、0なら不在）
    cout << "3は存在する" << endl;
}
if (s.find(3) != s.end()) {  // ↑と同じ意味の別の書き方
    cout << "3は存在する" << endl;
}

s.erase(3);        // 削除
```

**計算量：**

* `insert`（追加）：$O(\log n)$
* `count`（検索）：$O(\log n)$
* `erase`（削除）：$O(\log n)$
※ 要素の順番を気にしない場合は、より高速な `unordered_set<int>`（平均 $O(1)$）も使える。

## 14. `map`（連想配列・辞書）

任意の型（文字や巨大な数字）をインデックス（キー）として使える拡張配列。「どの要素が何個あるか」のカウントに非常に便利。

```cpp
map<int, int> mp;   // <キーの型, 値の型>

mp[1000000000]++;   // 巨大な数字でもそのままインデックスにできる
mp[1000000000]++;
mp[5] = 10;         // 値の代入

cout << mp[1000000000] << endl;  // 2 が出力される

// 範囲for文で「キーと値」を順番に取り出せる（キーの昇順に自動ソートされる）
for (auto p : mp) {
    cout << p.fi << " : " << p.se << endl;
}
```

**計算量：**

* `mp[key]`（アクセス・追加）：$O(\log n)$

**⚠️ 存在確認の罠：** 存在確認のつもりで`mp[key]`にアクセスすると、そのキーが無い場合でも**自動的に要素が追加されてしまう**（デフォルト値0で挿入され、`mp.size()`が増える）。存在確認だけしたい場合は`count`か`find`を使うこと。

```cpp
if (mp.count(1000000000)) { ... }              // 安全：追加されない
if (mp.find(1000000000) != mp.end()) { ... }   // 安全：追加されない
if (mp[1000000000] > 0) { ... }                // 危険：無ければ0で挿入されてしまう
```

※ キーの順番を気にしない場合は `unordered_map<int, int>`（平均 $O(1)$）も使える。

## 15. `priority_queue`（優先度付きキュー・魔法の列）

常に「一番大きい要素（または小さい要素）」を先頭にキープし続けるデータ構造。最大値・最小値を次々に取り出したい場面で使う。

```cpp
// 常に「最大値」が先頭に来る（デフォルト）
priority_queue<int> pq;

pq.push(10);
pq.push(50);
pq.push(20);

cout << pq.top() << endl;  // 一番大きい 50
pq.pop();                  // 50 を削除
cout << pq.top() << endl;  // 次に大きい 20

// 常に「最小値」が先頭に来るようにする場合の宣言（重要）
priority_queue<int, vector<int>, greater<int>> min_pq;
```

**`pii`と組み合わせた使い方（ダイクストラ法などのグラフアルゴリズムで頻出）**

`(コスト, 頂点番号)`のような`pii`を入れておくと、`pair`の比較演算子により自動的に`first`（コスト）でソートされる。

```cpp
// (距離, 頂点) の組を、距離が小さい順に取り出す最小優先度付きキュー
priority_queue<pii, vpii, greater<pii>> pq;

pq.push({0, 0});      // 距離0で頂点0からスタート
while (!pq.empty()) {
    auto [dist, v] = pq.top();  // 構造化束縛でdist, vに分解
    pq.pop();
    // ここでdistが最小の頂点vを処理する
}
```

**計算量：**

* `push`（追加）：$O(\log n)$
* `pop`（最大/最小の取り出し・削除）：$O(\log n)$
* `top`（最大/最小を見るだけ）：$O(1)$
* `empty`（空かどうかの確認）：$O(1)$
※ 配列を毎回 `sort` する $O(n \log n)$ よりも圧倒的に速く処理できる。