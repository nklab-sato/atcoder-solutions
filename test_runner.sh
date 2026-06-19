#!/bin/bash
export PATH="$HOME/.local/bin:$PATH"

# VS Codeから渡されるファイルのフルパス
FILE_PATH="$1"
BASENAME=$(basename "$FILE_PATH")
FILENAME_NOEXT="${BASENAME%.*}"     
PROB_LOWER="${FILENAME_NOEXT,,}"    
DIR_PATH=$(dirname "$FILE_PATH")    
CONTEST_NUM=$(basename "$DIR_PATH") 
WORKSPACE_DIR=$(dirname $(dirname "$DIR_PATH")) 

# AtCoderのURLを自動生成
CONTEST_ID="abc${CONTEST_NUM}"
TASK_ID="${CONTEST_ID}_${PROB_LOWER}"
URL="https://atcoder.jp/contests/${CONTEST_ID}/tasks/${TASK_ID}"

# サンプルケースも /tmp の中にコンテスト名付きで作成する
TEST_DIR="/tmp/test_${CONTEST_ID}_${PROB_LOWER}"
OUT_PATH="/tmp/${FILENAME_NOEXT}.out"

# サンプルケースが存在しない場合のみダウンロード（余計なログは捨てる）
if [ ! -d "$TEST_DIR" ]; then
    oj d "$URL" -d "$TEST_DIR" > /dev/null 2>&1
    if [ $? -ne 0 ]; then
        echo -e "\033[31mダウンロードに失敗しました。\033[0m"
        exit 1
    fi
fi

# コンパイル
g++ -fdiagnostics-color=always -g "$FILE_PATH" -o "$OUT_PATH" -I "${WORKSPACE_DIR}/ac-library"
if [ $? -ne 0 ]; then
    echo -e "\033[31mコンパイルエラー！\033[0m"
    exit 1
fi

# テストを実行し、詳細ログを一時ファイルに保存しつつ結果を解析
LOG_FILE="/tmp/oj_test_last.log"

# --ignore-spaces-and-newlines を追加して末尾の空白/改行を無視
oj t -c "$OUT_PATH" -d "$TEST_DIR" --ignore-spaces-and-newlines > "$LOG_FILE" 2>&1
TEST_RESULT=${PIPESTATUS[0]}

# 1行サマリーの表示
cat "$LOG_FILE" | awk -v cnum="$CONTEST_NUM" -v pnum="$FILENAME_NOEXT" '
/^\[INFO\] sample-/ {
    split($0, arr, "-");
    snum = arr[2];
    label = cnum "-" pnum "-" snum;
    printf "%-10s : ", label;
}
/^\[SUCCESS\] AC/ { print "\033[32mAC\033[0m"; }
/^\[FAILURE\] WA/ { print "\033[31mWA\033[0m"; }
/^\[FAILURE\] TLE/{ print "\033[33mTLE\033[0m"; }
/^\[FAILURE\] RE/ { print "\033[31mRE\033[0m"; }
/^\[FAILURE\] MLE/{ print "\033[31mMLE\033[0m"; }
'

# もしテストが落ちていたら（終了コードが0以外なら）、詳細なDiffやエラー内容を表示
if [ $TEST_RESULT -ne 0 ]; then
    echo -e "\n\033[31m--- Failure Details ---\033[0m"
    # [INFO] や [SUCCESS] などの不要な一行ログは除外し、実際のDiffやエラーメッセージだけを抽出
    grep -E -v '^\[INFO\]|^\[SUCCESS\] AC' "$LOG_FILE"
fi