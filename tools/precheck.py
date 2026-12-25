#!/usr/bin/env python3
"""提出前の機械的なチェックと、サンプル結果の記録。AIは使わない。

  precheck.py begin <ファイル> <問題ID>     test_runner.sh がコンパイル前に呼ぶ（その時点の内容を記録）
  precheck.py end   <問題ID> <終了コード>   test_runner.sh がサンプル実行後に呼ぶ
  precheck.py check <ファイル> <問題ID>     submit.sh が呼ぶ（終了コード 3 = 止める）
"""
import configparser
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import contest

STOP = 3
CONFIRM_SEC = (1, 600)  # 警告のあと、この秒数の間に F8 を押すと提出する（1秒未満は連打とみなす）


def normalize(path):
    """submit.sh が提出する内容と同じにする"""
    return Path(path).read_bytes().replace(b"\r", b"").rstrip(b"\n").decode("utf-8", "replace")


def digest(code):
    return hashlib.sha256(code.encode()).hexdigest()


def reference_url():
    ini = configparser.ConfigParser(interpolation=None)
    ini.read(contest.ROOT / "config.ini", encoding="utf-8")
    return ini.get("reference", "url", fallback="").strip()


def strip_comments(code):
    """コメントを消し、文字列の中身を空にする（行の数は変えない）"""
    pattern = r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|//[^\n]*|/\*.*?\*/'
    def repl(m):
        s = m[0]
        return "\n" * s.count("\n") if s[0] == "/" else s[0] * 2
    return re.sub(pattern, repl, code, flags=re.S)


def debug_lines(code):
    body = re.sub(r"\\\n", lambda m: " \n#", strip_comments(code))  # #define の継続行も # で始める
    return [n for n, line in enumerate(body.split("\n"), 1)
            if not line.lstrip().startswith("#") and re.search(r"\bcerr\b|\bdebug\s*\(", line)]


def find_problems(path, task, t):
    code, problems = normalize(path), []
    cid = task.split("_")[0]
    state = contest.load_state() or {"contests": {}}

    # 参照URL: 規約の対象は開催中だけなので、終わったと分かっているコンテストでは確認しない
    c = state["contests"].get(cid)
    ended = c and c["end"] and c["end"] <= t
    if not ended:
        url = reference_url()
        if not url:
            problems.append("config.ini に参照URLがない")
        elif not re.search(re.escape(url) + r"(?![\w.-])", code):
            problems.append("参照URLがない")

    # 問題IDとファイルの対応
    running = [k for k, v in state["contests"].items() if v["start"] and v["start"] <= t < v["end"]]
    if running and cid not in running:
        problems.append(f"開催中は {'/'.join(running)} なのに提出先が {cid}")
    template = contest.ROOT / "library" / "template.cpp"
    if template.exists() and normalize(template) == code:
        problems.append("テンプレートのまま")
    else:
        same = [p.name for p in sorted(Path(path).parent.glob("*.cpp"))
                if p.resolve() != Path(path).resolve() and normalize(p) == code]
        if same:
            problems.append(f"{same[0]} と同じ内容")

    # サンプル
    try:
        result = json.loads((contest.STATE_DIR / "results" / f"{task}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        result = None
    if result is None:
        problems.append("サンプル未実行")
    elif result.get("hash") != digest(code):
        problems.append("変更後にサンプル未実行")
    elif result.get("rc") != 0:
        problems.append("サンプル失敗")

    lines = debug_lines(code)
    if lines:
        problems.append(f"debug 出力が残っている（{lines[0]} 行目）")
    return code, problems


def cmd_begin(path, task):
    """途中で終わったときに成功扱いにならないよう、失敗として書いておく"""
    contest.write_json(contest.STATE_DIR / "results" / f"{task}.json",
                       {"hash": digest(normalize(path)), "rc": 1, "at": contest.now().isoformat()})
    return 0


def cmd_end(task, rc):
    result = contest.STATE_DIR / "results" / f"{task}.json"
    data = json.loads(result.read_text(encoding="utf-8"))
    contest.write_json(result, {**data, "rc": int(rc)})
    return 0


def cmd_check(path, task):
    t = contest.now()
    code, problems = find_problems(path, task, t)
    pending = contest.STATE_DIR / "pending" / f"{task}.json"
    if not problems:
        pending.unlink(missing_ok=True)
        return 0
    try:
        old = json.loads(pending.read_text(encoding="utf-8"))
        age = (t - datetime.fromisoformat(old["at"])).total_seconds()
        confirmed = (old["hash"] == digest(code) and set(problems) <= set(old["problems"])
                     and CONFIRM_SEC[0] <= age <= CONFIRM_SEC[1])
    except (OSError, ValueError, KeyError, TypeError):
        confirmed = False
    if confirmed:
        pending.unlink(missing_ok=True)
        print(f"警告を確認済みとして提出します: {' / '.join(problems)}")
        return 0
    contest.write_json(pending, {"hash": digest(code), "problems": problems, "at": t.isoformat()})
    print(f"\033[33m提出を止めました: {' / '.join(problems)}。このまま出すなら、もう一度 F8\033[0m")
    return STOP


if __name__ == "__main__":
    commands = {"begin": cmd_begin, "end": cmd_end, "check": cmd_check}
    if len(sys.argv) == 4 and sys.argv[1] in commands:
        sys.exit(commands[sys.argv[1]](*sys.argv[2:]))
    print(__doc__, file=sys.stderr)
    sys.exit(1)
