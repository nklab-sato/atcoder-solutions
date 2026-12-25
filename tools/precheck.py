#!/usr/bin/env python3
"""提出前の機械的なチェックと、サンプル結果の記録。AIは使わない。

  precheck.py begin <ファイル> <問題ID>     test_runner.sh がコンパイル前に呼ぶ（その時点の内容を記録）
  precheck.py end   <問題ID> <終了コード>   test_runner.sh がサンプル実行後に呼ぶ
  precheck.py check <ファイル> <問題ID>     submit.sh が呼ぶ（終了コード 3 = 止める）
  precheck.py auto  <ファイル> <問題ID>     F4 からの自動提出で submit.sh が呼ぶ（同上）
"""
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import contest

STOP = 3
LAST_KNOWN_ABC = 489  # 2026-12-20 に終了。これ以前は、時刻を保存していなくても過去問とみなす
CONFIRM_SEC = (1, 600)  # 警告のあと、この秒数の間に F8 を押すと提出する（1秒未満は連打とみなす）


def normalize(path):
    """submit.sh が提出する内容と同じにする"""
    return Path(path).read_bytes().replace(b"\r", b"").rstrip(b"\n").decode("utf-8", "replace")


def digest(code):
    return hashlib.sha256(code.encode()).hexdigest()


def reference_url():
    return contest.config().get("reference", "url", fallback="").strip()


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


def is_over(cid, contests, t):
    """終わったと分かっているコンテストか。時刻を保存していない ABC は、番号で判断する"""
    c = contests.get(cid)
    if c:
        return bool(c["end"] and c["end"] <= t)
    number = lambda k: int(k[3:]) if re.fullmatch(r"abc\d+", k) else 0
    started = [number(k) for k, v in contests.items() if v["start"] and v["start"] <= t]
    # ABC は番号順に1つずつ開催されるので、後の回が始まっていれば終わっている
    return 0 < number(cid) and (number(cid) <= LAST_KNOWN_ABC or number(cid) < max(started, default=0))


def find_problems(path, task, t):
    code, problems = normalize(path), []
    cid = task.split("_")[0]
    state = contest.load_state() or {"contests": {}}

    # 参照URL: 規約の対象は開催中だけなので、終わったと分かっているコンテストでは確認しない
    if not is_over(cid, state["contests"], t):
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


def sent_hashes(task):
    try:
        return json.loads((contest.STATE_DIR / "sent" / f"{task}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []


def mark_sent(task, code):
    """提出に進めた内容を、送る前に覚えておく（途中で止めても、F4 で二重に提出しないように）"""
    hashes = [h for h in sent_hashes(task) if h != digest(code)]
    contest.write_json(contest.STATE_DIR / "sent" / f"{task}.json", [*hashes, digest(code)])


def committed(path):
    """git に入っている内容のままか（過去の解答を試しただけで、提出し直さないように）"""
    path = Path(path).resolve()
    def git(*args):
        return subprocess.run(["git", "-C", str(path.parent), *args, "--", path.name],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
    try:
        return git("ls-files", "--error-unmatch") == 0 and git("diff", "--quiet", "HEAD") == 0
    except OSError:
        return False


CHECKLIST = (
    "制約と計算量: N の上限で何回ループするか（10^8 を超えないか）",
    "オーバーフロー: 掛け算と合計は ll か",
    "N=1 や最小の入力で正しく動くか",
    "添字の範囲: 0 未満や N 以上を読まないか",
)


def wait_enter():
    """空の Enter だけを提出とみなす（F4 / F6 を押したときに入る文字では提出しない）"""
    try:
        import termios
        termios.tcflush(sys.stdin, termios.TCIFLUSH)  # テスト中に押したキーを捨てる
    except (ImportError, OSError, ValueError, termios.error):
        pass
    if contest.allowed("checklist"):
        print("提出前の確認:", *(f"  - {item}" for item in CHECKLIST), sep="\n")
    try:
        return input("Enter で提出 / Ctrl+C でやめる: ") == ""
    except (EOFError, KeyboardInterrupt):
        print()
        return False


def cmd_auto(path, task):
    """F4 からの自動提出。確認の押し直しは受け付けず、F8 に任せる"""
    if contest.config().get("submit", "after_test", fallback="off").strip().lower() != "on":
        return STOP
    code, problems = find_problems(path, task, contest.now())
    if digest(code) in sent_hashes(task):
        problems.append("同じ内容を一度提出に進めている")
    elif committed(path):
        problems.append("commit 済みの解答から変わっていない")
    if problems:
        print(f"\033[33m自動では提出しません: {' / '.join(problems)}。提出するなら F8\033[0m")
        return STOP
    if task.split("_")[1] not in ("a", "b"):  # C からは、確認項目を見てから提出する
        if not wait_enter():
            print("提出をやめました。提出するなら F8")
            return STOP
        if digest(normalize(path)) != digest(code) or digest(code) in sent_hashes(task):
            print("待っている間に、内容が変わったか F8 で提出に進んだので、提出しません")
            return STOP
    mark_sent(task, code)
    return 0


def cmd_check(path, task):
    t = contest.now()
    code, problems = find_problems(path, task, t)
    pending = contest.STATE_DIR / "pending" / f"{task}.json"
    if not problems:
        pending.unlink(missing_ok=True)
        mark_sent(task, code)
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
        mark_sent(task, code)
        print(f"警告を確認済みとして提出します: {' / '.join(problems)}")
        return 0
    contest.write_json(pending, {"hash": digest(code), "problems": problems, "at": t.isoformat()})
    print(f"\033[33m提出を止めました: {' / '.join(problems)}。このまま出すなら、もう一度 F8\033[0m")
    return STOP


if __name__ == "__main__":
    commands = {"begin": cmd_begin, "end": cmd_end, "check": cmd_check, "auto": cmd_auto}
    if len(sys.argv) == 4 and sys.argv[1] in commands:
        sys.exit(commands[sys.argv[1]](*sys.argv[2:]))
    print(__doc__, file=sys.stderr)
    sys.exit(1)
