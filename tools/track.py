#!/usr/bin/env python3
"""操作の時刻の記録と、確認項目。

  track.py log open|test|submit <問題ID> [終了コード]   F6 / F4 / F8 のスクリプトが呼ぶ
  track.py after-test <問題ID> <終了コード>             全部 AC なら確認項目を表示
"""
import json
import sys
from datetime import datetime, timedelta

import contest

IDLE = timedelta(minutes=60)  # 時刻を保存していない練習では、これより長い空きを数えない
CHECKLIST = (  # 先頭の計算量は、A と B では表示しない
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


def cmd_log(event, task, rc=None):
    cid = task.split("_")[0]
    path = log_path(cid)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"at": contest.now().isoformat(), "event": event, "task": task}
    if rc is not None:
        data["rc"] = int(rc)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(data) + "\n")
    return 0


def cmd_after_test(task, rc):
    cid = task.split("_")[0]
    cmd_log("result", task, rc)
    if int(rc) == 0 and contest.allowed("checklist"):
        print("提出前の確認:")
        for item in CHECKLIST[1:] if task.split("_")[1] in ("a", "b") else CHECKLIST:
            print(f"  - {item}")
    return 0


def main(argv):
    if len(argv) in (3, 4) and argv[0] == "log" and argv[1] in ("open", "test", "submit"):
        return cmd_log(*argv[1:])
    if len(argv) == 3 and argv[0] == "after-test":
        return cmd_after_test(*argv[1:])
    print(__doc__, file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
