#!/bin/bash
export PATH="$HOME/.local/bin:$PATH"

# VS Codeから渡されるファイルのフルパス
FILE_PATH="$1"
BASENAME=$(basename "$FILE_PATH")
FILENAME_NOEXT="${BASENAME%.*}"
PROB_LOWER="${FILENAME_NOEXT,,}"
DIR_PATH=$(dirname "$FILE_PATH")
CONTEST_NUM=$(basename "$DIR_PATH")
TYPE_DIR=$(dirname "$DIR_PATH")
CONTEST_TYPE=$(basename "$TYPE_DIR")      # ABC / PAST
WORKSPACE_DIR=$(dirname "$TYPE_DIR")

# コンテスト種別ごとにURLを生成
case "${CONTEST_TYPE^^}" in
    ABC)
        CONTEST_ID="abc${CONTEST_NUM}"
        TASK_ID="${CONTEST_ID}_${PROB_LOWER}"
        ;;
    PAST)
        CONTEST_ID="past${CONTEST_NUM}-open"
        TASK_ID="past${CONTEST_NUM}_${PROB_LOWER}"
        ;;
    *)
        echo -e "\033[31m未対応のフォルダです: ${CONTEST_TYPE}\033[0m"
        exit 1
        ;;
esac
URL="https://atcoder.jp/contests/${CONTEST_ID}/tasks/${TASK_ID}"

# サンプルの結果を提出前チェック（submit.sh）のために記録する
TOOLS_DIR="$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/tools"
record_result() {
    python3 "$TOOLS_DIR/precheck.py" "$@" 2>/dev/null \
        || echo "サンプルの結果を記録できませんでした。"
}

# サンプルケースは /tmp の中に問題IDごとに作成する
TEST_DIR="/tmp/test_${TASK_ID}"
OUT_PATH="/tmp/${FILENAME_NOEXT}.out"

# サンプルケースが存在しない場合のみダウンロード（余計なログは捨てる）
if [ ! -d "$TEST_DIR" ]; then
    oj d "$URL" -d "$TEST_DIR" > /dev/null 2>&1
    if [ $? -ne 0 ]; then
        echo -e "\033[31mダウンロードに失敗しました。\033[0m"
        exit 1
    fi
fi

record_result begin "$FILE_PATH" "$TASK_ID"
python3 "$TOOLS_DIR/track.py" log test "$TASK_ID" 2>/dev/null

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
TEST_RESULT=$?
record_result end "$TASK_ID" "$TEST_RESULT"

# 1行サマリーの表示
cat "$LOG_FILE" | awk -v cnum="${CONTEST_TYPE}${CONTEST_NUM}" -v pnum="$FILENAME_NOEXT" '
/^\[INFO\] sample-/ {
    split($0, arr, "-");
    snum = arr[2];
    label = cnum "-" pnum "-" snum;
    printf "%-12s : ", label;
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

# 結果の記録と確認項目（config.ini で off なら、コンテスト中は表示しない）
python3 "$TOOLS_DIR/track.py" after-test "$TASK_ID" "$TEST_RESULT" 2>/dev/null

# 全部 AC なら、そのまま提出する。C からは Enter を待つ（config.ini の [submit] after_test）。submit.sh は ABC の形だけに対応
if [ $TEST_RESULT -eq 0 ] && [ "${CONTEST_TYPE^^}" = ABC ]; then
    "$(dirname "$TOOLS_DIR")/submit.sh" --auto "$FILE_PATH"
fi
