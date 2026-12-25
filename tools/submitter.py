#!/usr/bin/env python3
"""提出するコードを Chrome のユーザースクリプトに渡し、ジャッジの結果を表示する。submit.sh が呼ぶ。

渡した後にもう1つの窓口（VERDICT_PORTS）で結果を待つので、待っている間も次の問題を提出できる。
環境変数: F8_CODE F8_CONTEST F8_TASK F8_HASH
"""
import json
import os
import re
import secrets
import select
import subprocess
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit

import track

PORT = 48917
VERDICT_PORTS = range(48918, 48928)
EXACT_SEC, PICKUP_SEC, RESULT_SEC = 3, 6, 20  # 最初の3秒はその問題のタブだけを待つ
OPEN_SEC, SILENT_SEC = 300, 30  # 提出ページでの操作を待つ時間と、結果の連絡が途切れたとみなす時間
COLORS = {"AC": 32, "TLE": 33}


class Server(HTTPServer):
    def handle_error(self, request, client_address):
        pass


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

    def body(self):
        return json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))

    def log_message(self, *args):
        pass


def hand_over(job):
    """コードをタブに渡し、(終了コード, タブからの返事) を返す

    0=提出済み 10=ページを開いて続行 11=タブ側で続行 12=結果不明 13=実行中 14=結果不明(タブは切替済み)
    """
    state = {"taken": False, "result": None}
    started = time.monotonic()

    class JobHandler(Handler):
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
            result = self.body()
            self.reply(200)
            state["result"] = result

    try:
        server = Server(("127.0.0.1", PORT), JobHandler)
    except OSError:
        print("前の提出を処理中です。")
        return 13, {}

    def serve_until(key, seconds):
        end = time.monotonic() + seconds
        while not state[key] and time.monotonic() < end:
            server.timeout = max(0.05, end - time.monotonic())
            server.handle_request()
        return state[key]

    with server:
        if not serve_until("taken", PICKUP_SEC):
            print("AtCoder のタブから応答がありません。")
            return 10, {}
        result = serve_until("result", RESULT_SEC)
    if not result:
        print("提出の結果を確認できませんでした。")
        return 12, {}
    print(result["message"])
    switched = result.get("switched")
    if result["status"] == "submitted":
        return 0, result
    if result["status"] == "open":
        return (11 if switched else 10), result
    return (14 if switched else 12), result


def open_verdict_server(key, reports):
    class VerdictHandler(Handler):
        def do_POST(self):
            if not self.allowed():
                return
            report = self.body()
            if report.get("key") != key:  # 前の提出を見ているタブには、やめてもらう
                return self.reply(410)
            self.reply(200)
            reports.append(report)

    for port in VERDICT_PORTS:
        try:
            return Server(("127.0.0.1", port), VerdictHandler)
        except OSError:
            continue
    return None


def show_progress(text):
    if sys.stdout.isatty():
        print(f"\r\033[K{text}", end="", flush=True)


def wait_verdict(server, reports, task, first_sec):
    """ジャッジの結果を表示する。端末に入力があれば待つのをやめ、入力は次のコマンドに残す"""
    letter = task.split("_")[1].upper()
    keyboard = [sys.stdin] if sys.stdin and sys.stdin.isatty() else []
    deadline = time.monotonic() + first_sec
    while time.monotonic() < deadline:
        ready = select.select([server, *keyboard], [], [], deadline - time.monotonic())[0]
        if keyboard and keyboard[0] in ready:
            show_progress("")
            print("結果を待つのをやめました（提出は済んでいれば、そのまま有効です）")
            return
        if server not in ready:
            break
        server.handle_request()
        while reports:
            report = reports.pop(0)
            verdict = re.sub(r"[^\w/ ]", "", str(report.get("verdict", "")))[:20]
            if report.get("final"):
                detail = re.sub(r"[^\w ]", "", str(report.get("detail", "")))[:40]
                show_progress("")
                if verdict:
                    print(f"{letter} 問題: \033[{COLORS.get(verdict, 31)}m{verdict}\033[0m  {detail}".rstrip())
                else:
                    print("提出が受け付けられなかった可能性があります。Chrome で確認してください。")
                return
            show_progress(f"{letter} 問題: ジャッジ中 {verdict}")
            deadline = time.monotonic() + SILENT_SEC
    show_progress("")
    print("ジャッジの結果を確認できませんでした。提出一覧で確認してください。")


def open_url(url):
    subprocess.run(["powershell.exe", "-NoProfile", "-Command", f"Start-Process '{url}'"], check=True)


def main():
    job = {k: os.environ["F8_" + k.upper()] for k in ("code", "contest", "task", "hash")}
    base, task = f"https://atcoder.jp/contests/{job['contest']}", job["task"]
    mine = f"{base}/submissions/me"
    reports, key = [], secrets.token_hex(8)
    verdicts = open_verdict_server(key, reports)
    if verdicts:
        job.update(port=verdicts.server_address[1], key=key)

    rc, result = hand_over(job)
    if rc == 13:
        return 1
    try:  # 提出した時刻を記録する（復習の記録に使う）
        track.cmd_log("submit", task, rc)
    except OSError:
        pass

    if rc in (12, 14):
        if rc == 14:
            print(f"Chrome の {task} のタブを提出一覧に切り替えました。提出されているか確認してください。")
        else:
            open_url(mine)
            print("二重提出を避けるため、提出一覧を開きました。提出されているか確認してください。")
        return 1
    if rc == 0:
        print(f"結果: {mine}")
    elif rc == 11:
        print("Chrome のタブで提出ページを開きました。「私はロボットではありません」などが出ていたら、そこで続けてください。")
    else:
        subprocess.run(["clip.exe"], input=job["code"].encode("utf-16-le"), check=True)
        watch = f"&f8watch={job['port']}.{key}" if verdicts else ""
        open_url(f"{base}/submit?taskScreenName={task}{watch}#f8={job['hash']}")
        print("提出ページを開きました。そこで続けてください。")
    if verdicts and (rc == 10 or result.get("watch")):  # 古いユーザースクリプトは結果を送らない
        wait_verdict(verdicts, reports, task, SILENT_SEC if rc == 0 else OPEN_SEC)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n中断しました。提出されているかは、提出一覧で確認してください。")
        sys.exit(130)
