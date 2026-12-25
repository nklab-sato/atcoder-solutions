#!/usr/bin/env python3
"""操作の時刻の記録。

  track.py log open|test|submit <問題ID> [終了コード]   F6 / F4 / F8 のスクリプトが呼ぶ
  track.py after-test <問題ID> <終了コード>             サンプルの結果を記録する
"""
import json
import sys
from datetime import datetime, timedelta

import contest

IDLE = timedelta(minutes=60)  # 時刻を保存していない練習では、これより長い空きを数えない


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
    return cmd_log("result", task, rc)


def main(argv):
    if len(argv) in (3, 4) and argv[0] == "log" and argv[1] in ("open", "test", "submit"):
        return cmd_log(*argv[1:])
    if len(argv) == 3 and argv[0] == "after-test":
        return cmd_after_test(*argv[1:])
    print(__doc__, file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
