#!/usr/bin/env bash
# 使い方: submit.sh ABC/489/D.cpp
#   --auto を付けると、F4 からの自動提出（止める理由があれば提出しない。もう一度押しても通さない）
# 開いている問題のタブに渡して提出し、結果をここに表示する。タブは切り替えない（ロボット確認などが必要なときを除く）。
# その問題のタブがないときは別の AtCoder のタブから提出し、それもなければ提出ページを開く
set -euo pipefail

mode=check
if [[ "$1" == --auto ]]; then
  mode=auto
  shift
fi
file=$(realpath "$1")
num=$(basename "$(dirname "$file")")                    # 489
kind=$(basename "$(dirname "$(dirname "$file")")")      # ABC
name=$(basename "$file"); name=${name%.*}               # D

contest="${kind,,}${num}"                               # abc489
task="${contest}_${name,,}"                             # abc489_d

if [[ ! "$task" =~ ^(abc|arc|agc)[0-9]{3}_[a-z][0-9]?$ ]]; then
  echo "提出先を判定できません: $file (ABC/489/D.cpp の形にしてください)" >&2
  exit 1
fi

# 改行を LF に統一（$(...) で末尾の改行は落ちる）
code=$(tr -d '\r' < "$file")
if [[ -z "$code" ]]; then
  echo "ファイルが空です: $file" >&2
  exit 1
fi

# 提出前チェック。問題があれば止まる（同じ内容のまま、もう一度実行すると提出する）
check_rc=0
python3 "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/tools/precheck.py" "$mode" "$file" "$task" || check_rc=$?
if [[ $check_rc -eq 3 ]]; then
  exit 1
elif [[ $check_rc -ne 0 && $mode == auto ]]; then
  echo "提出前チェックを実行できなかったので、自動では提出しません。提出するなら F8" >&2
  exit 1
elif [[ $check_rc -ne 0 ]]; then
  echo "提出前チェックを実行できませんでした。チェックなしで続けます。" >&2
fi

# ブラウザ側で「クリップボードの中身がこのファイルか」を照合するためのハッシュ
hash=$(printf '%s' "$code" | sha256sum | cut -d' ' -f1)

echo "Task: ${task}, File: ${file}"

# ブラウザに渡して提出し、ジャッジの結果を表示する
F8_CODE="$code" F8_CONTEST="$contest" F8_TASK="$task" F8_HASH="$hash" \
  python3 "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/tools/submitter.py"
