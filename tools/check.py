#!/usr/bin/env python3
"""開始前チェック。結果は OK / 要対応 / 確認できない の3種類"""
import configparser
import json
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime
from email.utils import parsedate_to_datetime
from pathlib import Path

import contest
import precheck

OK, NG, NA = "OK", "要対応", "確認できない"
COLOR = {OK: "32", NG: "31", NA: "33"}
ROOT = contest.ROOT
MIN_CLAUDE = (2, 1, 295)  # hook の onFailure: "block" に対応した版

# chat.disableAIFeatures で止まる拡張
STOPPED_BY_SETTING = {"github.copilot", "github.copilot-chat"}
CLAUDE_EXT = "anthropic.claude-code"  # hook で止める
AI_EXT = re.compile(
    r"copilot|codeium|windsurf|tabnine|continue\.continue|claude-dev|cline|roo-?code|kilo-?code|chatgpt|gpt|codex|"
    r"gemini|amazon-q|codewhisperer|supermaven|cody|sourcegraph\.amp|blackbox|augment|lingma|codegeex|bito|"
    r"marscode|intellicode|cursor|aider|ollama|llm|deepseek|windows-ai-studio|(^|[.-])ai([.-]|$)", re.I)

results = []


def add(level, title, detail="", fix=""):
    results.append(level)
    print(f"[\033[{COLOR[level]}m{level}\033[0m] {title}{'： ' + detail if detail else ''}")
    if fix and level != OK:
        print(f"    → {fix}")


def run(*cmd, timeout=15):
    """(成功したか, 出力)。コマンドがない、時間切れ、失敗はどれも False"""
    try:
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
        return r.returncode == 0, r.stdout
    except (OSError, subprocess.TimeoutExpired):
        return False, ""


def read_jsonc(path):
    """コメントと末尾カンマのある JSON を読む"""
    text = re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/', lambda m: m[1] or "", path.read_text(encoding="utf-8"), flags=re.S)
    text = re.sub(r'("(?:\\.|[^"\\])*")|,(?=\s*[}\]])', lambda m: m[1] or "", text)
    return json.loads(text)


# ---- 各チェック --------------------------------------------------------------

def check_time():
    name, block, warn, note = contest.judge(contest.load_state(), contest.now())
    if name in (contest.BEFORE, contest.RUNNING) and not warn:
        add(OK, "コンテストの時刻", f"{name}。{note}")
    else:
        add(NA, "コンテストの時刻", f"{name}。{note}",
            '今日のコンテストを保存する: ./setup.sh 番号、または python3 tools/contest.py register arc235')


def check_vscode():
    path = ROOT / ".vscode" / "settings.json"
    try:
        s = read_jsonc(path)
    except (OSError, ValueError):
        return add(NG, "AI補完の停止設定", ".vscode/settings.json を読めない", "git checkout -- .vscode/settings.json")
    if s.get("chat.disableAIFeatures") is True and s.get("editor.inlineSuggest.enabled") is False:
        add(OK, "AI補完の停止設定", "VS Code でこのフォルダを開いているときに有効")
    else:
        add(NG, "AI補完の停止設定", "停止の設定が外れている", "git checkout -- .vscode/settings.json")


def list_extensions():
    ok, out = run("code", "--list-extensions", "--show-versions", timeout=30)
    ext = dict(re.findall(r"^([\w-]+\.[\w.-]+)@(\S+)$", out, re.M)) if ok else {}
    return {k.lower(): v for k, v in ext.items()}


def check_extensions(ext):
    if not ext:
        return add(NA, "AI拡張機能", "拡張機能の一覧を取得できない", "VS Code の拡張機能画面で、AI系の拡張が無効か見る")
    found = [e for e in sorted(ext) if e not in STOPPED_BY_SETTING and e != CLAUDE_EXT and AI_EXT.search(e)]
    if found:
        add(NG, "AI拡張機能", "設定だけでは止まらない可能性がある: " + ", ".join(found),
            "拡張機能画面で「無効にする（ワークスペース）」を選ぶ。無効化済みなら対応不要（一覧では区別できない）")
    else:
        add(OK, "AI拡張機能", "既知のAI拡張は見つからない")


def hook_problems(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return ["設定ファイルがない"]
    except (OSError, ValueError):
        return ["設定ファイルを読めない"]
    missing = []
    for event in contest.HOOK_EVENTS:
        hooks = [h for g in data.get("hooks", {}).get(event, []) if not g.get("matcher") for h in g.get("hooks", [])]
        if not any(contest.MARK in h.get("command", "") and h.get("onFailure") == "block" for h in hooks):
            missing.append(event)
    return [f"{', '.join(missing)} の hook がない"] if missing else []


def hooks_disabled():
    """優先順位は local > project > user"""
    for path in (ROOT / ".claude/settings.local.json", ROOT / ".claude/settings.json",
                 Path.home() / ".claude/settings.json"):
        try:
            value = json.loads(path.read_text(encoding="utf-8")).get("disableAllHooks")
        except (OSError, ValueError, AttributeError):
            continue
        if value is not None:
            return value is True
    return False


def check_hooks():
    problems = hook_problems(ROOT / ".claude" / "settings.json")
    if hooks_disabled():
        problems.append("disableAllHooks が true")
    if problems:
        add(NG, "Claude Code の停止（このフォルダ）", "、".join(problems),
            "git checkout -- .claude/settings.json。.claude/settings.local.json の disableAllHooks も消す")
    else:
        add(OK, "Claude Code の停止（このフォルダ）", "hook の設定あり。フォルダを信頼済みにしているときだけ動く")
    problems = hook_problems(Path.home() / ".claude" / "settings.json")
    if problems:
        add(NG, "Claude Code の停止（サブフォルダと別フォルダ）", "、".join(problems),
            "python3 tools/contest.py install-user-hook")
    else:
        add(OK, "Claude Code の停止（サブフォルダと別フォルダ）")


def check_claude_version(ext):
    versions = {}
    ok, out = run("claude", "--version")
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", out) if ok else None
    if m:
        versions["CLI"] = m[0]
    m = re.search(r"\d+\.\d+\.\d+", ext.get(CLAUDE_EXT, ""))
    if m:
        versions["VS Code 拡張"] = m[0]
    need = ".".join(map(str, MIN_CLAUDE))
    if not versions:
        return add(NA, "Claude Code の版", "版を取得できない（未インストールなら対応不要）",
                   f"claude --version が {need} 以上か見る")
    text = ", ".join(f"{k} {v}" for k, v in versions.items())
    old = [k for k, v in versions.items() if tuple(map(int, v.split("."))) < MIN_CLAUDE]
    if old:
        add(NG, "Claude Code の版", f"{text}。hook の故障時に止められない", f"{need} 以上に更新する（claude update など）")
    else:
        add(OK, "Claude Code の版", text)


def check_url():
    """参照URLを開く。サーバーの時刻も返す"""
    url = precheck.reference_url()
    template = ROOT / "library" / "template.cpp"
    first = template.read_text(encoding="utf-8").split("\n")[0] if template.exists() else ""
    if not url.startswith("https://") or not re.search(re.escape(url) + r"(?![\w.-])", first):
        return add(NG, "参照URL", "config.ini と library/template.cpp の先頭が一致しない", "同じURLにそろえて push する")
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "atcoder-check"}), timeout=10) as r:
            add(OK, "参照URL", f"{url} を開ける")
            return parsedate_to_datetime(r.headers["Date"]) if r.headers["Date"] else None
    except urllib.error.HTTPError as e:
        if e.code == 404:
            add(NG, "参照URL", "404。非公開か、URLが違う", "GitHub でリポジトリが Public か見る")
        else:
            add(NA, "参照URL", f"HTTP {e.code}", "ブラウザのシークレットウィンドウで開けるか見る")
    except (OSError, ValueError) as e:
        add(NA, "参照URL", f"接続できない（{e}）", "ブラウザのシークレットウィンドウで開けるか見る")


def check_clock(server_time):
    if server_time is None:
        return add(NA, "このPCの時計", "比べる相手の時刻を取得できない", "date の表示と時計を見比べる")
    diff = abs((contest.now() - server_time).total_seconds())
    if diff > 60:
        add(NG, "このPCの時計", f"約{diff:.0f}秒ずれている。開催中かどうかを正しく判定できない",
            "PowerShell で wsl --shutdown を実行し、開き直す")
    else:
        add(OK, "このPCの時計", "ずれは1分以内")


def published_files():
    """公開版と一致させる必要があるファイル（手元と origin/main のどちらかにあるもの）"""
    local = [p.relative_to(ROOT).as_posix() for p in (ROOT / "library").rglob("*") if p.is_file()]
    _, out = run("git", "ls-tree", "-r", "-z", "--name-only", "origin/main", "--", "library")
    return sorted(set(local) | {n for n in out.split("\0") if n} | {"cheatsheet.html"})


def differs(rev, files):
    """rev の内容と手元が違うファイル。rev が手元にないときは None"""
    if not run("git", "cat-file", "-e", f"{rev}^{{commit}}")[0]:
        return None
    bad = []
    for f in files:
        ok, blob = run("git", "rev-parse", "--verify", "-q", f"{rev}:{f}")
        ok2, mine = run("git", "hash-object", "--", f)
        if not ok or not ok2 or blob != mine:
            bad.append(f)
    return bad


def pushes():
    """GitHub が記録した main への push（新しい順）。取得できなければ None"""
    m = re.fullmatch(r"https://github\.com/([\w.-]+/[\w.-]+?)/?", precheck.reference_url())
    if not m:
        return None
    req = urllib.request.Request(f"https://api.github.com/repos/{m[1]}/activity?ref=refs/heads/main&per_page=100",
                                 headers={"User-Agent": "atcoder-check", "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return [(datetime.fromisoformat(a["timestamp"].replace("Z", "+00:00")), a["after"]) for a in json.load(r)]
    except (OSError, ValueError, KeyError, TypeError):
        return None


def contest_start(t):
    """今の（または次の）コンテストの開始時刻"""
    state = contest.load_state() or {"contests": {}}
    starts = [c["start"] for c in state["contests"].values() if c["start"] and t < c["end"]]
    return min(starts) if starts else None


def check_published():
    title = "再利用コードの公開（library/ とチートシート）"
    if not run("git", "fetch", "-q", "origin", "main", timeout=30)[0]:
        return add(NA, title, "origin/main を取得できない", "通信を確認して、もう一度実行する")
    files = published_files()
    bad = differs("origin/main", files)
    if bad is None:
        return add(NA, title, "origin/main を読めない", "git fetch origin main の表示を見る")
    if bad:
        return add(NG, title, "origin/main と違う: " + ", ".join(bad), "main に commit して push する（または git pull）")

    add(OK, title, "origin/main と一致")

    start = contest_start(contest.now())
    title = "公開の時刻"
    history = pushes()
    if history is None:
        return add(NA, title, "GitHub の push の記録を取得できない", "GitHub の Activity 画面で main への push の時刻を見る")
    # 今の内容が、いつの push から続けて公開されているか
    since = None
    for when, sha in history:
        if differs(sha, files) != []:
            break
        since = when
    if since is None:
        add(NA, title, "今の内容を push した記録が見つからない", "GitHub の Activity 画面で main への push の時刻を見る")
    elif start is None:
        add(NA, title, f"{contest.fmt(since)} 以前に push 済み。コンテストの開始時刻が不明", "先にコンテストの時刻を保存する")
    elif since < start:
        add(OK, title, f"{contest.fmt(since)} 以前に push 済み（GitHub の記録）。開始は {contest.fmt(start)}")
    else:
        add(NG, title, f"今の内容の push は {contest.fmt(since)} で、開始（{contest.fmt(start)}）より後",
            "開始後に公開した部分は、このコンテストで使わない")


def show_rules():
    ini = configparser.ConfigParser(interpolation=None)
    ini.read(ROOT / "config.ini", encoding="utf-8")
    names = {"ai_notes": "AIが書いた説明文（チートシートの文章）を読むこと", "stress": "愚直解との比較",
             "timer": "タイマー", "checklist": "提出前の確認項目"}
    off = [v for k, v in names.items() if ini.get("during_contest", k, fallback="off").strip().lower() != "on"]
    if off:
        print("\nコンテスト中は使わないもの（config.ini で off）:")
        for v in off:
            print(f"  - {v}")


def main():
    ext = list_extensions()
    check_time()
    check_vscode()
    check_extensions(ext)
    check_hooks()
    check_claude_version(ext)
    check_clock(check_url())
    check_published()
    show_rules()
    print(f"\n{OK} {results.count(OK)} / {NG} {results.count(NG)} / {NA} {results.count(NA)}")
    return 1 if NG in results else 2 if NA in results else 0


if __name__ == "__main__":
    sys.exit(main())
