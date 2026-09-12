# My AtCoder Solutions

AtCoderの問題を解いたコードを管理しているリポジトリです。

## 📊 現在の解答状況

どの問題に正解（AC）しているかの一覧は、以下のリンクからリアルタイムで確認できます！

👉 **[AtCoder Problems: 自分の解答表を見る](https://kenkoooo.com/atcoder/#/table/Tom_su)**

---

## 📁 フォルダ構成

* `ABC/` : AtCoder Beginner Contest の解答コード
* `ac-library/` : AtCoder Library

---

## 📝 カンニングペーパー（チートシート）

コンテスト中に見返す用のメモ。`ABC/`以下の自分の提出コードを分析して作っているので、忘れたら書いてある問題番号のコードも見返すと理解が早い。

* [`hissatu.md`](./hissatu.md) : C++の便利機能（`next_permutation`、`gcd`/`lcm`、`deque`など）のまとめ
* [`vector.md`](./vector.md) : `vector`/`set`/`map`/`priority_queue`などデータ構造ごとの使い方・計算量・ハマりどころ
* [`algorithms.md`](./algorithms.md) : 実際に解いた問題（ABC417, 445, 460, 463, 464, 466〜469 など）から抽出した典型パターン集（累積Max+二分探索、イベント駆動シミュレーション、インタラクティブ問題の作法など）

---

## 🚀 初期設定 (ローカル環境構築)

このリポジトリのコードを手元でコンパイルし、自動テストスクリプトを動かすための初期設定です。

### 1. 必要なツールのインストール

* **g++ (C++コンパイラ)**: コードのコンパイルに必要です。
* **Python 3 & pip**: 以下の自動化ツールをインストールするために必要です。
* **online-judge-tools (oj)**: AtCoderからサンプルケースを自動ダウンロード・テストするためのツールです。
```bash
pip install online-judge-tools

```



### 2. AtCoder へのログイン

`oj` コマンドで問題を取得するために、初回のみログインが必要です。

```bash
oj login https://atcoder.jp/

```

### 3. AtCoder Library (ACL) の導入

C++のコンパイル時にACLを読み込めるようにするため、リポジトリのルートディレクトリ（このREADMEがある階層）に `ac-library` を配置します。

```bash
git clone https://github.com/atcoder/ac-library.git

```

### 4. VS Code と自動テストスクリプトの連携

VS Code上で解答ファイル（例: `ABC/abc300/a.cpp`）を開いた状態から、自動で「サンプル取得 → コンパイル → テスト」を行うシェルスクリプトを使用しています。

* スクリプト内で `-I "ワークスペースのパス/ac-library"` を指定し、自動でACLをリンクしています。
* テスト実行時、末尾の改行や空白のズレは自動で許容（無視）されます。
* テスト結果は一覧表示され、**WA（不正解）などエラーになった場合のみ、詳細な原因（Diff）が出力される**ようになっています。