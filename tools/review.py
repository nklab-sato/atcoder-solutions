#!/usr/bin/env python3
"""終了後の復習。

使い方:
  ./review.sh 490          records/abc490.md を作り（2回目からは空欄だけを埋め）、一覧も出す
  ./review.sh              今日解き直す問題と、次回気をつけることを出す
  ./review.sh done 490 c   C を解き直せたことを記録する
"""
import json
import re
import sys
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import date, timedelta

import contest
import precheck
import track

STEPS = (1, 7, 30)  # コンテストの何日後に解き直すか
SOLVED, LATE, FAILED, UNTRIED = "解けた", "終了後に解けた", "解けなかった", "未挑戦"
AUTO, MANUAL = ("結果", "時間", "誤答"), ("原因", "手がかり")
FIELDS = (*AUTO, *MANUAL, "解き直し")
GUIDE = """<!--
自動: 結果・時間・誤答（空欄のときだけ埋める。手で直した内容は上書きしない）
自分で書く:
  原因     誤答や、解けなかった原因。「、」で区切る。例: 計算量、オーバーフロー、境界・添字、読み違い、初期化、解法に気づけない、実装
  手がかり 気づくべきだった手がかり（制約、言い回しなど）
結果は 解けた / 終了後に解けた / 解けなかった / 未挑戦。「解けた」と「未挑戦」以外を、解き直しの対象にする
-->"""


def records_dir():
    return contest.ROOT / "records"


# ---- 記録の読み書き ------------------------------------------------------------

def parse(text):
    """{"date": 日付, "problems": {"A": {項目: 値}}}"""
    m = re.search(r"^# \w+ \((\d{4}-\d\d-\d\d)\)", text, re.M)
    if not m:
        raise ValueError("1行目が「# abc490 (2026-12-26)」の形ではありません")
    problems, current = {}, None
    for line in re.sub(r"<!--.*?-->", "", text, flags=re.S).splitlines():
        if h := re.match(r"## (\w+)\s*$", line):
            current = problems.setdefault(h[1].upper(), {})
        elif current is not None and (f := re.match(r"- ([^:：]+)[:：]\s*(.*?)\s*$", line)):
            current[f[1].strip()] = f[2]
    return {"date": date.fromisoformat(m[1]), "problems": problems}


def fill(text, name, values):
    """name の問題の空欄だけを埋める。問題がなければ末尾に足す"""
    pattern = re.compile(rf"^## {re.escape(name)}[ \t]*\n(?:(?!## ).*(?:\n|\Z))*", re.M)
    m = pattern.search(text)
    if not m:
        block = f"## {name}\n" + "".join(f"- {k}: {values.get(k, '')}".rstrip() + "\n" for k in FIELDS)
        return text.rstrip("\n") + "\n\n" + block
    block = m[0]
    for key, value in values.items():
        block = re.sub(rf"^- {key}[:：][ \t]*$", lambda _: f"- {key}: {value}", block, count=1, flags=re.M)
    return text[:m.start()] + block + text[m.end():]


def load_records():
    records = {}
    for path in sorted(records_dir().glob("*.md")):
        if not contest.ID_RE.fullmatch(path.stem):
            continue  # old.md など、コンテストごとの記録ではないもの
        try:
            records[path.stem] = parse(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            print(f"⚠ {path.name} を読めません: {e}")
    return records


# ---- 自動で取れる情報 ------------------------------------------------------------

def fetch_submissions(cid, start):
    """AtCoder Problems から、そのコンテストの自分の提出を1回だけ取る。取れなければ None"""
    user = contest.config().get("review", "user", fallback="").strip()
    if not user:
        return None
    query = urllib.parse.urlencode({"user": user, "from_second": int(start.timestamp())})
    req = urllib.request.Request("https://kenkoooo.com/atcoder/atcoder-api/v3/user/submissions?" + query,
                                 headers={"User-Agent": "atcoder-review-script"})
    try:
        with urllib.request.urlopen(req, timeout=15) as res:
            return [{"task": s["problem_id"], "at": s["epoch_second"], "result": s["result"]}
                    for s in json.load(res) if s["contest_id"] == cid]
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"⚠ AtCoder Problems から正誤を取得できません（{e}）。結果と誤答は手で書いてください")
        return None


def verdict(subs, start, end, tried):
    """(結果, 誤答の回数, 最初のACまでの分)。まだ判定できなければ None を入れる"""
    subs = sorted(subs, key=lambda s: s["at"])
    if any(s["result"] in ("WJ", "WR", "Judging") or "/" in s["result"] for s in subs):
        return None, None, None
    inside = [s for s in subs if start.timestamp() <= s["at"] < end.timestamp()]
    ac = next((s for s in inside if s["result"] == "AC"), None)
    wrong = sum(s["result"] not in ("AC", "CE") and (ac is None or s["at"] < ac["at"]) for s in inside)
    if ac:
        return SOLVED, wrong, int((ac["at"] - start.timestamp()) // 60)
    if any(s["result"] == "AC" for s in subs):
        return LATE, wrong, None
    return (FAILED if inside or tried else UNTRIED), wrong, None


def collect(cid, span):
    """問題ごとの自動項目"""
    start, end = span
    events = track.read_log(cid)
    during = [e for e in events if start <= e["at"] < end]
    subs = fetch_submissions(cid, start)
    if subs == []:  # 1件もないときは、反映前かユーザー名の間違いと区別できない
        print("⚠ AtCoder Problems にまだ提出がありません（反映待ちか、config.ini の user の間違い）")
        subs = None
    template = contest.ROOT / "library" / "template.cpp"
    folder = contest.ROOT / cid[:3].upper() / cid[3:]
    files = {p.stem.upper(): p for p in folder.glob("*.cpp") if re.fullmatch(r"[A-Za-z]", p.stem)}
    names = {"A", "B", "C", "D"} if cid.startswith("abc") else {"A"}
    names |= set(files) | {x["task"].split("_")[1].upper() for x in [*during, *(subs or [])]}

    values = {}
    for name in sorted(names):
        task = f"{cid}_{name.lower()}"
        tried = any(e["task"] == task for e in during) or (
            name in files and precheck.normalize(files[name]) != precheck.normalize(template))
        result = wrong = ac = None
        if subs is not None:
            mine = [s for s in subs if s["task"] == task]
            sent = sum(e["task"] == task and e["event"] == "submit" and e.get("rc") == 0 for e in during)
            if len(mine) >= sent:  # 手元の提出回数より少なければ、反映待ちとして空欄にする
                result, wrong, ac = verdict(mine, start, end, tried)
        until = min(end, start + timedelta(minutes=ac)) if ac is not None else end
        worked = track.spent([e for e in during if e["at"] <= until], until, span).get(task)
        time_text = ""
        if worked is not None:
            time_text = f"{worked.total_seconds() / 60:.0f}分"
        if ac is not None:
            time_text += f"（開始から{ac}分で正解）"
        v = {"結果": result or "", "時間": time_text, "誤答": "" if wrong is None else str(wrong)}
        values[name] = {k: x for k, x in v.items() if x}
    return values


def update_record(cid):
    span = track.contest_span(cid)
    if not span:
        contest.cmd_register(cid)
        span = track.contest_span(cid)
        if not span:
            return 1
    if contest.now() < span[1]:
        print(f"{cid} はまだ終わっていません（{contest.fmt(span[1])} まで）")
        return 1
    path = records_dir() / f"{cid}.md"
    if path.exists():
        text = path.read_text(encoding="utf-8")
        parse(text)  # 壊れていたら、書き換えずに止まる
    else:
        text = f"# {cid} ({span[0].astimezone(contest.JST).date()})\n\n{GUIDE}\n"
    for name, values in collect(cid, span).items():
        text = fill(text, name, values)
    path.parent.mkdir(exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print(f"記録: {path.relative_to(contest.ROOT)}（原因と手がかりを書いてください）")
    empty = [n for n, p in parse(text)["problems"].items() if not p.get("結果")]
    if empty:
        print(f"⚠ 結果が空欄: {', '.join(empty)}。手で書くか、しばらくしてからもう一度実行してください")
    return 0


# ---- 解き直しと集計 --------------------------------------------------------------

def next_due(base, done):
    """次に解き直す日。3回終わっていれば None"""
    if len(done) >= len(STEPS):
        return None
    k = len(done)
    due = base + timedelta(days=STEPS[k])
    if k:  # 前回が遅れたら、その分だけ後ろにずらす
        due = max(due, max(done) + timedelta(days=STEPS[k] - STEPS[k - 1]))
    return due


def redo_list(records):
    items = []
    for cid, r in records.items():
        for name, p in r["problems"].items():
            if p.get("結果") not in (LATE, FAILED):
                continue
            done = [date.fromisoformat(d) for d in re.findall(r"\d{4}-\d\d-\d\d", p.get("解き直し", ""))]
            due = next_due(r["date"], done)
            if due:
                items.append((due, cid, name, len(done) + 1, p.get("手がかり", "")))
    return sorted(items)


def split_causes(text):
    return [c.strip() for c in re.split(r"[、,，/／;；]", text) if c.strip()]


def cautions(records, recent):
    """直近の記録で多い原因を最大3つ: (原因, 問題の一覧, 一番新しい手がかり)"""
    latest = sorted(records.items(), key=lambda x: x[1]["date"], reverse=True)[:recent]
    found = defaultdict(list)
    for cid, r in latest:
        for name, p in r["problems"].items():
            for cause in dict.fromkeys(split_causes(p.get("原因", ""))):
                found[cause].append((f"{cid} {name}", p.get("手がかり", "")))
    ranked = sorted(found.items(), key=lambda x: -len(x[1]))[:3]  # 同数なら新しいものが先
    return [(c, [i for i, _ in items], next((h for _, h in items if h), "")) for c, items in ranked]


def show_summary():
    records, today = load_records(), contest.now().date()
    if not records:
        print("まだ記録がありません。コンテストのあとに ./review.sh 490 のように実行してください")
        return 0
    items = redo_list(records)
    print("\n■ 今日までに解き直す問題")
    for due, cid, name, nth, _ in [i for i in items if i[0] <= today] or []:
        late = (today - due).days
        print(f"  {cid} {name}（{nth}回目{f'、{late}日遅れ' if late else ''}） → 解けたら ./review.sh done {cid} {name.lower()}")
    if not any(i[0] <= today for i in items):
        print("  なし")
    later = [i for i in items if i[0] > today]
    if later:
        print("  このあと: " + "、".join(f"{d:%m/%d} {cid} {name}" for d, cid, name, *_ in later[:5]))

    print("\n■ 次回気をつけること")
    top = cautions(records, contest.config().getint("review", "recent", fallback=10))
    for i, (cause, where, hint) in enumerate(top, 1):
        print(f"  {i}. {cause}（{len(where)}問: {', '.join(where[:4])}{' ほか' if len(where) > 4 else ''}）")
        if hint:
            print(f"     手がかり: {hint}")
    if not top:
        print("  原因がまだ書かれていません（records/ の「原因」に書くと集計します）")
    return 0


def cmd_done(cid, name):
    path, name = records_dir() / f"{cid}.md", name.upper()
    if not path.exists() or name not in parse(path.read_text(encoding="utf-8"))["problems"]:
        print(f"{cid} {name} の記録がありません", file=sys.stderr)
        return 1
    text, today = path.read_text(encoding="utf-8"), contest.now().date().isoformat()
    m = re.search(rf"^## {re.escape(name)}[ \t]*\n(?:(?!## ).*\n)*?- 解き直し[:：][ \t]*(.*)$", text, re.M)
    if not m:
        print(f"{path.name} の {name} に「- 解き直し:」の行がありません", file=sys.stderr)
        return 1
    if today in m[1]:
        print("今日の分は記録済みです")
        return 0
    value = f"{m[1].strip()}, {today}" if m[1].strip() else today
    line = text.rfind("- 解き直し", m.start(), m.end())
    path.write_text(text[:line] + f"- 解き直し: {value}" + text[m.end():], encoding="utf-8")
    print(f"{cid} {name}: 解き直しを記録しました（{len(re.findall(r'[0-9]{4}-', value))}回目）")
    return 0


def contest_id(text):
    text = text.lower()
    cid = f"abc{text}" if re.fullmatch(r"\d{3}", text) else text
    return cid if contest.ID_RE.fullmatch(cid) else None


def main(argv):
    if contest.judge(contest.load_state(), contest.now())[1]:
        print("コンテスト中（または時刻が不明な時間帯）のため、終わってから実行してください")
        return 1
    if not argv:
        return show_summary()
    done = argv[0] == "done"
    cid = contest_id(argv[1] if done and len(argv) == 3 else argv[0])
    if not cid or len(argv) != (3 if done else 1):
        print(__doc__, file=sys.stderr)
        return 1
    try:
        return cmd_done(cid, argv[2]) if done else update_record(cid) or show_summary()
    except ValueError as e:
        print(f"records/{cid}.md を読めないため、変更しませんでした: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
