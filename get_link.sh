#!/bin/bash
export PATH="$HOME/.local/bin:$PATH"

# ファイルパスからコンテスト種別・番号・問題番号を抽出
FILE_PATH="$1"
BASENAME=$(basename "$FILE_PATH")
FILENAME_NOEXT="${BASENAME%.*}"
PROB_LOWER="${FILENAME_NOEXT,,}"
DIR_PATH=$(dirname "$FILE_PATH")
CONTEST_NUM=$(basename "$DIR_PATH")
CONTEST_TYPE=$(basename "$(dirname "$DIR_PATH")")   # ABC / PAST

# URLの生成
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

# クリップボードへコピー
if command -v clip.exe >/dev/null 2>&1; then
    echo -n "$URL" | clip.exe
elif command -v xclip >/dev/null 2>&1; then
    echo -n "$URL" | xclip -selection clipboard
fi

# Chromeをアプリモードで開く (WSL / Linux 対応)
CHROME_WSL="/mnt/c/Program Files/Google/Chrome/Application/chrome.exe"

if [ -f "$CHROME_WSL" ]; then
    "$CHROME_WSL" --app="$URL" >/dev/null 2>&1 &
elif command -v google-chrome >/dev/null 2>&1; then
    google-chrome --app="$URL" >/dev/null 2>&1 &
elif command -v google-chrome-stable >/dev/null 2>&1; then
    google-chrome-stable --app="$URL" >/dev/null 2>&1 &
else
    # Chromeが見つからない場合のフォールバック (標準ブラウザ)
    if command -v wslview >/dev/null 2>&1; then
        wslview "$URL"
    elif command -v explorer.exe >/dev/null 2>&1; then
        explorer.exe "$URL"
    elif command -v xdg-open >/dev/null 2>&1; then
        xdg-open "$URL" >/dev/null 2>&1
    fi
fi

# 問題を開いた時刻を記録する（経過時間と復習の記録に使う）
python3 "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/tools/track.py" log open "$TASK_ID" 2>/dev/null

# ターミナルへの出力
echo -e "\033[4;34m$URL\033[0m"
