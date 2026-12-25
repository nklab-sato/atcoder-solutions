#!/usr/bin/env python3
"""操作の記録、問題ごとの経過時間、通知、確認項目。

  track.py log open|test|submit <問題ID> [終了コード]   F6 / F4 / F8 のスクリプトが呼ぶ
  track.py after-test <問題ID> <終了コード>             F4 の最後に、経過時間と確認項目を表示
  track.py watch <コンテスト>                           時間を超えたら通知する（自動で起動する）
"""
import base64
import fcntl
import json
import shutil
import subprocess
import sys
import time
from datetime import datetime, timedelta

import contest

IDLE = timedelta(minutes=60)  # 時刻を保存していない練習では、これより長い空きを数えない
CHECKLIST = (
    "制約と計算量: N の上限で何回ループするか（10^8 を超えないか）",
    "オーバーフロー: 掛け算と合計は ll か",
    "N=1 や最小の入力で正しく動くか",
    "添字の範囲: 0 未満や N 以上を読まないか",
)


def log_path(cid):
    return contest.STATE_DIR / "log" / f"{cid}.jsonl"


def read_log(cid):
    events = []
    try:
        lines = log_path(cid).read_text(encoding="utf-8").splitlines()
    except OSError:
        return events
    for line in lines:
        try:
            e = json.loads(line)
            events.append({**e, "at": datetime.fromisoformat(e["at"])})
        except (ValueError, KeyError, TypeError):
            continue  # 書きかけの行は飛ばす
    return sorted(events, key=lambda e: e["at"])


def contest_span(cid):
    c = (contest.load_state() or {"contests": {}})["contests"].get(cid)
    return (c["start"], c["end"]) if c and c["start"] else None


def spent(events, until, span=None):
    """問題ごとの使った時間。操作と次の操作の間を、前の操作の問題に数える"""
    if span:
        events = [e for e in events if e["at"] < span[1]]
        until = min(until, span[1])
    total = {}
    for e, nxt in zip(events, [*(x["at"] for x in events[1:]), until]):
        begin = max(e["at"], span[0]) if span else e["at"]
        gap = max(nxt - begin, timedelta(0))
        total[e["task"]] = total.get(e["task"], timedelta(0)) + (gap if span or gap <= IDLE else timedelta(0))
    return total


def minutes_now(cid, task, t):
    """いま表示する経過時間（分）。開催中はコンテスト全体、それ以外は今回の練習だけを数える"""
    events, span = read_log(cid), contest_span(cid)
    if span and span[0] <= t < span[1]:
        total = spent(events, t, span)
    else:
        if span:
            events = [e for e in events if e["at"] >= span[1] or e["at"] < span[0]]
        for i in range(len(events) - 1, 0, -1):
            if events[i]["at"] - events[i - 1]["at"] > IDLE:
                events = events[i:]
                break
        total = spent(events, t)
    return total.get(task, timedelta(0)).total_seconds() / 60


def limit_minutes(task):
    ini = contest.config()
    return ini.getfloat("timer", task.split("_")[1], fallback=ini.getfloat("timer", "default", fallback=40))


def cmd_log(event, task, rc=None):
    cid = task.split("_")[0]
    path = log_path(cid)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"at": contest.now().isoformat(), "event": event, "task": task}
    if rc is not None:
        data["rc"] = int(rc)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(data) + "\n")
    if contest.allowed("timer"):
        subprocess.Popen([sys.executable, __file__, "watch", cid], stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    return 0


def cmd_after_test(task, rc):
    cid = task.split("_")[0]
    cmd_log("result", task, rc)
    if contest.allowed("timer"):
        minutes = minutes_now(cid, task, contest.now())
        limit = limit_minutes(task)
        over = "  \033[33m次の問題へ移るか決める\033[0m" if minutes >= limit else ""
        print(f"\n経過 {minutes:.0f}分 / 目安 {limit:g}分{over}")
    if int(rc) == 0 and contest.allowed("checklist"):
        print("提出前の確認:")
        for item in CHECKLIST:
            print(f"  - {item}")
    return 0


def notify(title, text):
    if shutil.which("powershell.exe"):  # WSL から Windows の通知を出す
        q = [s.replace("'", "''") for s in (title, text)]
        script = ("Add-Type -AssemblyName System.Windows.Forms,System.Drawing;"
                  "$n=New-Object System.Windows.Forms.NotifyIcon;"
                  "$n.Icon=[System.Drawing.SystemIcons]::Information;$n.Visible=$true;"
                  f"$n.ShowBalloonTip(10000,'{q[0]}','{q[1]}','Info');Start-Sleep 10;$n.Dispose()")
        cmd = ["powershell.exe", "-NoProfile", "-EncodedCommand", base64.b64encode(script.encode("utf-16-le")).decode()]
    elif shutil.which("notify-send"):
        cmd = ["notify-send", title, text]
    else:
        return
    subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, timeout=30)


def due_notice(cid, t, told):
    """今の問題が目安の時間を超えていたら、通知の文を返す。told に通知した回数を残す"""
    events = read_log(cid)
    if not events:
        return None
    task = events[-1]["task"]
    minutes = minutes_now(cid, task, t)
    limit = limit_minutes(task)
    times = int(minutes // limit) if limit > 0 else 0
    if times <= told.get(task, 0):
        return None
    told[task] = times
    return f"{task.split('_')[1].upper()} 問題に {minutes:.0f}分", f"目安は {limit:g}分です。次の問題へ移るか決めてください"


def cmd_watch(cid):
    """コンテストごとに1つだけ動く。終了後か、しばらく操作がないと終わる"""
    with (contest.STATE_DIR / f"watch-{cid}.lock").open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return 0
        told = {}
        due_notice(cid, contest.now(), told)  # 起動した時点で超えている分は通知しない
        while contest.allowed("timer"):
            events, t, span = read_log(cid), contest.now(), contest_span(cid)
            if not events or t - events[-1]["at"] > IDLE or (span and events[-1]["at"] < span[1] <= t):
                break
            notice = due_notice(cid, t, told)
            if notice:
                notify(*notice)
            time.sleep(5)
    return 0


def main(argv):
    if len(argv) in (3, 4) and argv[0] == "log" and argv[1] in ("open", "test", "submit"):
        return cmd_log(*argv[1:])
    if len(argv) == 3 and argv[0] == "after-test":
        return cmd_after_test(*argv[1:])
    if len(argv) == 2 and argv[0] == "watch":
        return cmd_watch(argv[1])
    print(__doc__, file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
