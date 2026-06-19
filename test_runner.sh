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

# テストを実行し、余計なログを削ぎ落として AC/WA/TLE 等だけを見やすく抽出する
oj t -c "$OUT_PATH" -d "$TEST_DIR" 2>&1 | awk -v cnum="$CONTEST_NUM" -v pnum="$FILENAME_NOEXT" '
/^\[INFO\] sample-/ {
    # "sample-1" の "-" で文字を分割し、後ろの数字(1)を取り出す
    split($0, arr, "-");
    snum = arr[2];
    
    # 445-A-1 のようなラベルを作成
    label = cnum "-" pnum "-" snum;
    
    # 左詰めで表示（幅は適宜調整可能）
    printf "%-10s : ", label;
}
/^\[SUCCESS\] AC/ { print "\033[32mAC\033[0m"; }
/^\[FAILURE\] WA/ { print "\033[31mWA\033[0m"; }
/^\[FAILURE\] TLE/{ print "\033[33mTLE\033[0m"; }
/^\[FAILURE\] RE/ { print "\033[31mRE\033[0m"; }
/^\[FAILURE\] MLE/{ print "\033[31mMLE\033[0m"; }
'

# ojコマンドの本来の終了コード（正解なら0、間違いがあれば1）をキャプチャ
TEST_RESULT=${PIPESTATUS[0]}