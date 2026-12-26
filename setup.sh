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
    PROBS=(A B C D)
else
    usage
fi

# setup.sh のあるフォルダ（リポジトリのルート）を基準にする
ROOT="$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")"
DIR_PATH="$ROOT/$CONTEST_TYPE/$CONTEST_NUM"
TEMPLATE_PATH="$ROOT/library/template.cpp"
if [ ! -s "$TEMPLATE_PATH" ]; then
    echo -e "\033[31mテンプレートがありません: $TEMPLATE_PATH\033[0m" >&2
    exit 1
fi

# ディレクトリの作成
mkdir -p "$DIR_PATH"

# 問題ファイルを作成し、テンプレートを書き込む
for prob in "${PROBS[@]}"; do
    FILE_PATH="$DIR_PATH/$prob.cpp"
    # すでにファイルが存在する場合は上書きしない（安全対策）
    if [ ! -f "$FILE_PATH" ]; then
        cat "$TEMPLATE_PATH" > "$FILE_PATH"
        echo -e "\033[32mCreated : $FILE_PATH\033[0m"
    else
        echo -e "\033[33mSkipped : $FILE_PATH (Already exists)\033[0m"
    fi
done

echo -e "\033[36m=== Setup Complete: ${CONTEST_TYPE}${CONTEST_NUM} ===\033[0m"

# VS CodeでA.cppを自動的に開く（AI補完を止める設定が効くように、フォルダごと開く）
if command -v code >/dev/null 2>&1; then
    code "$ROOT" "$DIR_PATH/A.cpp"
fi

# コンテストの開始・終了時刻を公式ページから1回だけ取得して保存する
# 取れなくてもフォルダ作成は成功とする（状態は「不明」になる）
if [ "$CONTEST_TYPE" = "ABC" ]; then
    python3 "$ROOT/tools/contest.py" register "abc$CONTEST_NUM" || true
fi
