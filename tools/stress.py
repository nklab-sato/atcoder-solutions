#!/usr/bin/env python3
"""愚直解との自動比較。ランダム入力で、最初に食い違った例を表示する。

使い方: ./stress.sh ABC/490/C.cpp
  1回目: ABC/490/C_stress/ に gen.cpp（入力を作る）と naive.cpp（愚直解）のひな形を作る
  2回目から: 3つをコンパイルして比べる
"""
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import contest

NAIVE_LIMIT = 10  # 愚直解と生成器の1回あたりの制限時間（秒）
SHOW = 2000       # 表示する文字数の上限


def compile_cpp(src, out):
    r = subprocess.run(["g++", "-O2", "-I", str(contest.ROOT / "ac-library"), str(src), "-o", str(out)],
                       capture_output=True, text=True)
    return None if r.returncode == 0 else f"{src.name} がコンパイルエラーです\n{r.stderr[:SHOW]}"


def execute(cmd, text, limit):
    """(出力, 問題)。問題がなければ None"""
    try:
        r = subprocess.run([str(c) for c in cmd], input=text, capture_output=True, text=True,
                           errors="replace", timeout=limit)
    except subprocess.TimeoutExpired:
        return "", f"時間切れ（{limit:g}秒）"
    if r.returncode < 0:
        return r.stdout, f"実行時エラー（{signal.Signals(-r.returncode).name}）"
    return r.stdout, f"実行時エラー（終了コード {r.returncode}）" if r.returncode else None


def tokens(text):
    """行末の空白と末尾の改行の違いを無視する"""
    return [line.split() for line in text.rstrip().split("\n")]


def show(title, text):
    print(f"--- {title}")
    print(text.rstrip()[:SHOW] + ("\n（長いので省略）" if len(text) > SHOW else ""))


def scaffold(work, gen, naive):
    work.mkdir(exist_ok=True)
    for path, template in ((gen, "stress_gen.cpp"), (naive, "template.cpp")):
        if not path.exists():
            shutil.copyfile(contest.ROOT / "library" / template, path)
            print(f"作成: {path}")


def same(path, template):
    return path.read_bytes() == (contest.ROOT / "library" / template).read_bytes()


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 1
    if not contest.allowed("stress"):
        print("コンテスト中は使いません（config.ini の [during_contest] stress が off）")
        return 1
    target = Path(argv[0]).resolve()
    if target.parent.name.endswith("_stress"):  # gen.cpp や naive.cpp を開いたまま実行したとき
        target = target.parent.parent / (target.parent.name[:-len("_stress")] + ".cpp")
    if not target.is_file():
        print(f"ファイルがありません: {target}", file=sys.stderr)
        return 1
    work = target.parent / f"{target.stem}_stress"
    gen, naive = work / "gen.cpp", work / "naive.cpp"
    if not gen.exists() or not naive.exists():
        scaffold(work, gen, naive)
        print("gen.cpp（入力を作る）と naive.cpp（愚直解）を書いてから、もう一度実行してください")
        return 0
    todo = [p.name for p, t in ((gen, "stress_gen.cpp"), (naive, "template.cpp")) if same(p, t)]
    if todo:
        print(f"{' と '.join(todo)} がひな形のままです。書いてから実行してください")
        return 1

    ini = contest.config()
    count = ini.getint("stress", "count", fallback=1000)
    seconds = ini.getfloat("stress", "seconds", fallback=30)
    limit = ini.getfloat("stress", "time_limit", fallback=2)

    with tempfile.TemporaryDirectory() as tmp:
        exe = {p: Path(tmp) / p.stem for p in (gen, naive)}
        exe[target] = Path(tmp) / "answer"
        with ThreadPoolExecutor() as pool:
            errors = [e for e in pool.map(lambda kv: compile_cpp(*kv), exe.items()) if e]
        if errors:
            print("\n".join(errors))
            return 1

        began = time.monotonic()
        inputs, done = set(), 0
        for seed in range(1, count + 1):
            if time.monotonic() - began > seconds:
                break
            text, bad = execute([exe[gen], seed], "", NAIVE_LIMIT)
            if bad or not text.strip():
                print(f"gen.cpp: {bad or '何も出力していません'}（シード {seed}）")
                return 1
            inputs.add(text)
            expected, bad = execute([exe[naive]], text, NAIVE_LIMIT)
            if bad:
                print(f"naive.cpp: {bad}（シード {seed}）")
                show("入力", text)
                return 1
            actual, bad = execute([exe[target]], text, limit)
            if bad or tokens(actual) != tokens(expected):
                (work / "failed.txt").write_text(text, encoding="utf-8")
                print(f"\033[31m反例が見つかりました（{seed} 回目）{'： ' + bad if bad else ''}\033[0m")
                show("入力", text)
                show("愚直解の出力", expected)
                show(f"{target.name} の出力", actual)
                print(f"入力を保存: {work / 'failed.txt'}")
                return 2
            done = seed
    print(f"\033[32m{done} 回試して、食い違いはありません\033[0m（異なる入力 {len(inputs)} 種類）")
    if len(inputs) < min(done, 20) / 2:
        print("⚠ 同じ入力ばかりです。gen.cpp が rnd() を使っているか見てください")
    print("小さい入力での正しさだけを見ています。最大の入力での実行時間は別に確認してください")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
