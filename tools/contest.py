#!/usr/bin/env python3
"""コンテストモード: 時刻の保存、状態の判定、Claude Code の hook。

使い方:
  python3 tools/contest.py status                 いまの状態を表示
  python3 tools/contest.py register abc490        公式ページを1回読んで時刻を保存（setup.sh が呼ぶ）
  python3 tools/contest.py set arc235 "2026-12-27 21:00" "2026-12-27 23:30"   日本時間で手動設定
  python3 tools/contest.py on | off               手動の on と、その取り消し
  python3 tools/contest.py install-user-hook      どのフォルダで起動しても効く hook を入れる
  python3 tools/contest.py uninstall-user-hook    それを外す
"""
import configparser
import json
import os
import re
import shutil
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE_DIR = ROOT / ".contest"
JST = timezone(timedelta(hours=9))
ID_RE = re.compile(r"(abc|arc|agc)\d{3}")

BEFORE, RUNNING, AFTER, UNKNOWN = "開始前", "開催中", "終了後", "不明"
UNRESOLVED_DAYS = 7  # 時刻を取れなかったコンテストを「不明」として扱う日数


def now():
    return datetime.now(JST)


def fmt(t):
    return t.astimezone(JST).strftime("%m/%d %H:%M")


def config():
    ini = configparser.ConfigParser(interpolation=None)
    ini.read(ROOT / "config.ini", encoding="utf-8")
    return ini


def allowed(key):
    """config.ini の [during_contest] が off の道具は、Claude Code を止める間は使わない"""
    on = config().get("during_contest", key, fallback="off").strip().lower() == "on"
    return on or not judge(load_state(), now())[1]


# ---- 保存 ----------------------------------------------------------------

def load_state():
    """保存した状態を返す。壊れていて読めないときは None"""
    path = STATE_DIR / "state.json"
    if not path.exists():
        return {"contests": {}, "manual_on": None}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        state = {"contests": {}, "manual_on": None}
        if raw.get("manual_on"):
            state["manual_on"] = datetime.fromisoformat(raw["manual_on"])
        for cid, c in raw["contests"].items():
            state["contests"][cid] = {
                k: datetime.fromisoformat(c[k]) if c.get(k) else None
                for k in ("start", "end", "saved_at")
            }
            state["contests"][cid]["source"] = c.get("source", "")
        # タイムゾーンのない時刻は比較できないので、壊れた状態として扱う
        for c in state["contests"].values():
            for k in ("start", "end", "saved_at"):
                if c[k] is not None and c[k].tzinfo is None:
                    return None
            if c["saved_at"] is None or (c["start"] is None) != (c["end"] is None):
                return None
        if state["manual_on"] and state["manual_on"].tzinfo is None:
            return None
        return state
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def save_state(state):
    def iso(v):
        return v.isoformat() if isinstance(v, datetime) else v

    write_json(STATE_DIR / "state.json", {
        "contests": {cid: {k: iso(v) for k, v in c.items()} for cid, c in state["contests"].items()},
        "manual_on": iso(state["manual_on"]),
    })


# ---- 状態の判定 ------------------------------------------------------------

def weekend_window(t):
    """土日 20:50〜24:30（日本時間）の中なら、その土日の日付を返す"""
    t = t.astimezone(JST)
    minutes = t.hour * 60 + t.minute
    if minutes >= 20 * 60 + 50:
        day = t.date()
    elif minutes < 30:
        day = t.date() - timedelta(days=1)
    else:
        return None
    return day if day.weekday() >= 5 else None


def judge(state, t):
    """(状態, 停止するか, 警告するか, 説明) を返す"""
    day = weekend_window(t)
    if state is None:
        return UNKNOWN, day is not None, True, "保存した時刻のファイルが壊れています"
    if state["manual_on"]:
        return RUNNING, True, False, "手動で on になっています（取り消し: python3 tools/contest.py off）"

    known = {cid: c for cid, c in state["contests"].items() if c["start"]}
    running = [cid for cid, c in known.items() if c["start"] <= t < c["end"]]
    if running:
        end = max(known[cid]["end"] for cid in running)
        return RUNNING, True, False, f"{', '.join(sorted(running))} は {fmt(end)} まで"

    unresolved = sorted(
        cid for cid, c in state["contests"].items()
        if not c["start"] and t - c["saved_at"] < timedelta(days=UNRESOLVED_DAYS))
    if unresolved:
        return UNKNOWN, day is not None, True, f"{', '.join(unresolved)} の時刻を取得できていません"

    if day:  # この時間帯は、その日のコンテストの時刻だけを根拠にする
        known = {cid: c for cid, c in known.items() if c["start"].astimezone(JST).date() == day}
        if not known:
            return UNKNOWN, True, True, "今日のコンテストの時刻が保存されていません"
    if not known:
        return UNKNOWN, False, True, "コンテストの時刻が保存されていません"

    upcoming = [(c["start"], cid) for cid, c in known.items() if t < c["start"]]
    if upcoming:
        start, cid = min(upcoming)
        return BEFORE, False, False, f"{cid} は {fmt(start)} に始まります"
    end, cid = max((c["end"], cid) for cid, c in known.items())
    note = f"{cid} は {fmt(end)} に終わりました"
    if day:
        return AFTER, False, True, note + "。別のコンテスト（ARC / AGC）が開催中でないか確認してください"
    return AFTER, False, False, note + "。保存していないコンテストは判定できません"


# ---- 時刻の取得と設定 --------------------------------------------------------

def parse_times(html):
    found = {}
    for key in ("startTime", "endTime"):
        m = re.search(key + r'\s*=\s*moment\("([^"]+)"\)', html)
        if not m:
            raise ValueError(f"{key} が見つかりません")
        found[key] = datetime.fromisoformat(m[1])
        if found[key].tzinfo is None:
            raise ValueError("タイムゾーンがありません")
    if found["startTime"] >= found["endTime"]:
        raise ValueError("開始と終了の順番が不正です")
    return found["startTime"], found["endTime"]


def fetch_times(cid):
    req = urllib.request.Request(f"https://atcoder.jp/contests/{cid}?lang=ja",
                                 headers={"User-Agent": "atcoder-setup-script"})
    with urllib.request.urlopen(req, timeout=8) as res:
        return parse_times(res.read().decode("utf-8", "replace"))


def usable_state():
    state = load_state()
    if state is None:  # 壊れたファイルは消さずに残し、新しく作る
        path = STATE_DIR / "state.json"
        os.replace(path, path.with_name("state.broken.json"))
        print("保存した時刻が壊れていたため、作り直します（元は .contest/state.broken.json）")
        state = load_state()
    return state


def cmd_register(cid):
    state = usable_state()
    old = state["contests"].get(cid)
    if old and old["start"]:
        print(f"{cid}: {fmt(old['start'])} 〜 {fmt(old['end'])}（保存済み）")
        return 0
    entry = {"start": None, "end": None, "saved_at": now(), "source": "official"}
    error = None
    try:
        entry["start"], entry["end"] = fetch_times(cid)
    except Exception as e:  # 通信、証明書、書式など、どの失敗でも「不明」にする
        error = e
    state["contests"][cid] = entry
    save_state(state)
    if error:
        print(f"⚠ {cid} の時刻は不明です（{error}）")
        print(f'  手動で設定: python3 tools/contest.py set {cid} "YYYY-MM-DD 21:00" "YYYY-MM-DD 22:40"')
        return 1
    print(f"{cid}: {fmt(entry['start'])} 〜 {fmt(entry['end'])}（公式ページから取得）")
    return 0


def cmd_set(cid, start, end):
    try:
        s, e = (datetime.strptime(x, "%Y-%m-%d %H:%M").replace(tzinfo=JST) for x in (start, end))
    except ValueError:
        print('時刻は "2026-12-27 21:00" の形で書いてください', file=sys.stderr)
        return 1
    if not timedelta(0) < e - s <= timedelta(hours=24):
        print("終了は、開始より後で24時間以内にしてください", file=sys.stderr)
        return 1
    state, t = usable_state(), now()
    old = state["contests"].get(cid)
    if old and old["start"] and old["start"] <= t < old["end"] and not (s <= t and e >= old["end"]):
        print(f"{cid} は開催中なので、停止が早く終わる変更はできません", file=sys.stderr)
        return 1
    state["contests"][cid] = {"start": s, "end": e, "saved_at": t, "source": "manual"}
    save_state(state)
    print(f"{cid}: {fmt(s)} 〜 {fmt(e)}（手動で設定）")
    return 0


def cmd_manual(on):
    state = usable_state()
    state["manual_on"] = now() if on else None
    save_state(state)
    return cmd_status()


def cmd_status():
    name, block, warn, note = judge(load_state(), now())
    print(f"{'⚠ ' if warn else ''}状態: {name}（{note}）")
    print(f"Claude Code: {'停止' if block else '使用可'}")
    return 0


# ---- Claude Code の hook -----------------------------------------------------

def cmd_hook(user_level):
    """終了コード 2 で止める。失敗したときも止める"""
    try:
        event = json.loads(sys.stdin.read() or "{}").get("hook_event_name", "")
        name, block, warn, note = judge(load_state(), now())
    except Exception as e:
        print(f"コンテストモードを判定できないため止めました: {e}", file=sys.stderr)
        return 2
    if block:
        print(f"コンテストモード（{name}）のため、Claude Code を止めています。{note}", file=sys.stderr)
        return 2
    # リポジトリの中では、リポジトリ側の hook が警告を出す
    project = os.environ.get("CLAUDE_PROJECT_DIR")
    duplicate = user_level and project and Path(project).resolve() == ROOT
    if warn and event == "UserPromptSubmit" and not duplicate:
        print(json.dumps({"systemMessage": f"⚠ コンテストの状態: {name}。{note}"}, ensure_ascii=False))
    return 0


HOOK_EVENTS = ("UserPromptSubmit", "UserPromptExpansion", "PreToolUse", "PreSkillShellCommand", "PostToolBatch")
MARK = "contest.py"


def has_mark(group):
    return any(MARK in h.get("command", "") for h in group.get("hooks", []))


def user_hook_command():
    script = ROOT / "tools" / MARK
    try:
        path = '"$HOME"/' + "'" + script.relative_to(Path.home()).as_posix().replace("'", "'\\''") + "'"
    except ValueError:
        path = "'" + script.as_posix().replace("'", "'\\''") + "'"
    return (f"[ -f {path} ] || {{ echo 'tools/contest.py が見つからないため止めました。"
            f"~/.claude/settings.json の hook を確認してください' >&2; exit 2; }}; "
            f"python3 {path} hook --user")


def cmd_user_hook(install):
    path = Path.home() / ".claude" / "settings.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        hooks = data.setdefault("hooks", {})
        for event in HOOK_EVENTS:
            groups = [g for g in hooks.get(event, []) if not has_mark(g)]
            if install:
                groups.append({"hooks": [{"type": "command", "command": user_hook_command(),
                                          "timeout": 10, "onFailure": "block"}]})
            if groups:
                hooks[event] = groups
            else:
                hooks.pop(event, None)
        if not hooks:
            del data["hooks"]
    except (ValueError, AttributeError, TypeError) as e:
        print(f"{path} を読めないため、変更しませんでした: {e}", file=sys.stderr)
        return 1
    backup = ""
    if path.exists():
        backup = "（変更前は settings.json.bak）"
        shutil.copy2(path, path.with_name("settings.json.bak"))
        path = path.resolve()  # シンボリックリンクなら、リンク先を書き換える
    write_json(path, data)
    print(f"{path} {'に hook を入れました' if install else 'から hook を外しました'}{backup}")
    return 0


def main(argv):
    cmd, args = (argv[0] if argv else "status"), argv[1:]
    if cmd == "hook":
        return cmd_hook("--user" in args)
    if cmd == "status" and not args:
        return cmd_status()
    if cmd in ("on", "off") and not args:
        return cmd_manual(cmd == "on")
    if cmd in ("install-user-hook", "uninstall-user-hook") and not args:
        return cmd_user_hook(cmd.startswith("install"))
    if (cmd, len(args)) in (("register", 1), ("set", 3)):
        cid = args[0].lower()
        if not ID_RE.fullmatch(cid):
            print("コンテスト名は abc490 / arc235 / agc081 の形で書いてください", file=sys.stderr)
            return 1
        return cmd_register(cid) if cmd == "register" else cmd_set(cid, *args[1:])
    print(__doc__, file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
