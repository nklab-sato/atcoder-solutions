#!/usr/bin/env bash
# 使い方: submit.sh ABC/489/D.cpp
#   --auto を付けると、F4 からの自動提出（止める理由があれば提出しない。もう一度押しても通さない）
# 開いている問題のタブに渡して提出し、そのタブを提出一覧に切り替える。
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

# 終了コード: 0=提出済み 10=ページを開いて続行 11=タブ側で続行 12=結果不明 13=実行中 14=結果不明(タブは切替済み)
rc=0
F8_CODE="$code" F8_CONTEST="$contest" F8_TASK="$task" F8_HASH="$hash" python3 - <<'PY' || rc=$?
import json, os, sys, time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit

EXACT_SEC, PICKUP_SEC, RESULT_SEC = 3, 6, 20  # 最初の3秒はその問題のタブだけを待つ
job = {k: os.environ["F8_" + k.upper()] for k in ("code", "contest", "task", "hash")}
state = {"taken": False, "result": None}
started = time.monotonic()

class Handler(BaseHTTPRequestHandler):
    def reply(self, status, body=b""):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        # 独自ヘッダーがない要求（他のWebサイトからなど）は断る
        if self.headers.get("X-F8-Submit") == "1":
            return True
        self.reply(403)
        return False

    def do_GET(self):
        if not self.allowed():
            return
        url = urlsplit(self.path)
        exact = parse_qs(url.query).get("task") == [job["task"]]
        waited = time.monotonic() - started >= EXACT_SEC
        if url.path != "/job" or state["taken"] or not (exact or waited):
            return self.reply(204)
        state["taken"] = True  # 渡すのは1回だけ（二重提出の防止）
        self.reply(200, json.dumps(job).encode())

    def do_POST(self):
        if not self.allowed():
            return
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        self.reply(200)
        state["result"] = json.loads(body)

    def log_message(self, *args):
        pass

class Server(HTTPServer):
    def handle_error(self, request, client_address):
        pass

try:
    server = Server(("127.0.0.1", 48917), Handler)
except OSError:
    print("前の提出を処理中です。")
    sys.exit(13)

def serve_until(key, seconds):
    end = time.monotonic() + seconds
    while not state[key] and time.monotonic() < end:
        server.timeout = max(0.05, end - time.monotonic())
        server.handle_request()
    return state[key]

if not serve_until("taken", PICKUP_SEC):
    print("AtCoder のタブから応答がありません。")
    sys.exit(10)
result = serve_until("result", RESULT_SEC)
if not result:
    print("提出の結果を確認できませんでした。")
    sys.exit(12)
print(result["message"])
switched = result.get("switched")
if result["status"] == "submitted":
    sys.exit(0)
if result["status"] == "open":
    sys.exit(11 if switched else 10)
sys.exit(14 if switched else 12)
PY

# 提出した時刻を記録する（復習の記録に使う）
if [[ $rc -ne 13 ]]; then
  python3 "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/tools/track.py" log submit "$task" "$rc" 2>/dev/null || true
fi

open_url() { powershell.exe -NoProfile -Command "Start-Process '$1'"; }
case $rc in
  0) echo "結果: https://atcoder.jp/contests/${contest}/submissions/me" ;;
  10)
    printf '%s' "$code" | iconv -f UTF-8 -t UTF-16LE | clip.exe
    open_url "https://atcoder.jp/contests/${contest}/submit?taskScreenName=${task}#f8=${hash}"
    echo "提出ページを開きました。" ;;
  11) echo "Chrome の ${task} のタブを提出ページに切り替えました。そこで続けてください。" ;;
  13) exit 1 ;;
  14)
    echo "Chrome の ${task} のタブを提出一覧に切り替えました。提出されているか確認してください。"
    exit 1 ;;
  *)
    open_url "https://atcoder.jp/contests/${contest}/submissions/me"
    echo "二重提出を避けるため、提出一覧を開きました。提出されているか確認してください。"
    exit 1 ;;
esac