"""自己支援（愚直比較・確認項目・復習）のテスト。ネットワークは使わない"""
import contextlib
import io
import json
import shutil
import sys
import threading
import unittest
import urllib.error
import urllib.request
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_guard import SAT, Base, contest, jst  # noqa: E402
import review  # noqa: E402
import stress  # noqa: E402
import submitter  # noqa: E402
import track  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
HEAD = "#include <bits/stdc++.h>\nusing namespace std;\n"


class Stress(Base):
    """N 個の整数の最大値を求める問題。間違いは、初期値が 0（全部負だと誤る）"""
    GEN = HEAD + ("int main(int c, char** v) { mt19937 r(atoi(v[1])); int n = r() % 4 + 1; cout << n << '\\n';"
                  "while (n--) cout << int(r() % 7) - 3 << ' '; }")
    NAIVE = HEAD + "int main() { int n; cin >> n; vector<int> a(n); for (int& x : a) cin >> x; sort(a.begin(), a.end()); cout << a[n-1] << endl; }"
    FAST = HEAD + "int main() { int n; cin >> n; int m = %s, x; while (n--) { cin >> x; m = max(m, x); } cout << m; }"

    def setUp(self):
        super().setUp()
        shutil.copytree(REPO / "library", self.root / "library")
        self.ini("off")
        self.file = self.root / "ABC/490/C.cpp"
        self.file.parent.mkdir(parents=True)
        self.work = self.file.parent / "C_stress"

    def ini(self, value):
        (self.root / "config.ini").write_text(
            f"[during_contest]\nstress = {value}\n[stress]\ncount = 60\nseconds = 20\ntime_limit = 1\n")

    def go(self, answer=None, gen=GEN):
        if answer:
            self.work.mkdir(exist_ok=True)
            self.file.write_text(answer)
            (self.work / "gen.cpp").write_text(gen)
            (self.work / "naive.cpp").write_text(self.NAIVE)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = stress.main([str(self.file)])
        return rc, out.getvalue()

    def test_scaffold_then_refuse_untouched(self):
        self.file.write_text(self.FAST % "-9")
        self.assertEqual(self.go()[0], 0)
        self.assertTrue((self.work / "gen.cpp").exists() and (self.work / "naive.cpp").exists())
        rc, out = self.go()
        self.assertEqual(rc, 1)
        self.assertIn("ひな形のまま", out)

    def test_finds_counterexample(self):
        rc, out = self.go(self.FAST % "0")
        self.assertEqual(rc, 2)
        self.assertIn("反例が見つかりました", out)
        n, *a = map(int, (self.work / "failed.txt").read_text().split())
        self.assertEqual(n, len(a))
        self.assertLess(max(a), 0)  # 本当に反例になっている

    def test_correct_and_bad_generator(self):
        self.assertEqual(self.go(self.FAST % "-1000000000")[0], 0)
        rc, out = self.go(self.FAST % "-9", HEAD + "int main() { cout << \"1\\n-1\\n\"; }")
        self.assertIn("同じ入力ばかり", out)
        self.assertIn("コンパイルエラー", self.go("int main() {")[1])

    def test_tle_and_crash(self):
        self.assertIn("時間切れ", self.go(HEAD + "int main() { for (volatile int i = 0;;) i = 1; }")[1])
        self.assertIn("SIGABRT", self.go(HEAD + "int main() { abort(); }")[1])

    def test_off_during_contest(self):
        self.set_time()
        self.clock = jst(f"{SAT} 21:30")
        self.assertIn("コンテスト中は使いません", self.go(self.FAST % "0")[1])
        self.ini("on")
        self.assertEqual(self.go(self.FAST % "0")[0], 2)


class Track(Base):
    def setUp(self):
        super().setUp()
        self.set_time()

    def log(self, text, event, task):
        self.clock = jst(text)
        track.cmd_log(event, f"abc490_{task}")

    def test_time_per_problem(self):
        for t, e, p in (("20:50", "open", "a"), ("21:05", "submit", "a"), ("21:06", "open", "c"),
                        ("21:36", "test", "c"), ("21:40", "open", "b"), ("21:50", "test", "c")):
            self.log(f"{SAT} {t}", e, p)
        total = track.spent(track.read_log("abc490"), jst(f"{SAT} 23:30"), track.contest_span("abc490"))
        self.assertEqual({k[-1]: v.total_seconds() / 60 for k, v in total.items()}, {"a": 6, "c": 84, "b": 10})

    def test_checklist(self):
        def shown(task):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                track.cmd_after_test(f"abc490_{task}", 0)
            return out.getvalue()
        self.clock = jst(f"{SAT} 21:40")
        self.assertEqual(shown("c"), "")  # off ならコンテスト中は表示しない
        (self.root / "config.ini").write_text("[during_contest]\nchecklist = on\n")
        self.assertIn("計算量", shown("c"))
        for task in "ab":
            self.assertNotIn("計算量", shown(task))
            self.assertIn("オーバーフロー", shown(task))


class Verdict(unittest.TestCase):
    """ジャッジの結果を待つ側。偽のタブから結果を送る"""

    def setUp(self):
        self.reports = []
        self.server = submitter.open_verdict_server("k1", self.reports)
        self.addCleanup(self.server.server_close)

    def send(self, header="1", **report):
        req = urllib.request.Request(f"http://127.0.0.1:{self.server.server_address[1]}/verdict",
                                     json.dumps(report).encode(), {"X-F8-Submit": header})
        try:
            return urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=5).status
        except urllib.error.HTTPError as e:
            return e.code

    def wait(self, send, sec=5):
        out, codes = io.StringIO(), []
        tab = threading.Thread(target=lambda: codes.extend(send()))
        tab.start()
        with contextlib.redirect_stdout(out), mock.patch.object(submitter.sys, "stdin", None):
            submitter.wait_verdict(self.server, self.reports, "abc490_c", sec)
        tab.join()
        return codes, out.getvalue()

    def test_result(self):
        codes, out = self.wait(lambda: [
            self.send(key="old", verdict="WA", final=True),               # 前の提出を見ているタブ
            self.send(key="k1", verdict="AC", final=True, header="x"),    # 他のWebサイトなど
            self.send(key="k1", verdict="3/25", final=False),
            self.send(key="k1", verdict="AC", detail="12 ms", final=True)])
        self.assertEqual(codes, [410, 403, 200, 200])
        self.assertIn("C 問題: \033[32mAC\033[0m  12 ms", out)
        self.assertNotIn("WA", out)

    def test_rejected_and_silent(self):
        self.assertIn("受け付けられなかった", self.wait(lambda: [self.send(key="k1", verdict="", final=True)])[1])
        self.assertIn("確認できませんでした", self.wait(lambda: [], sec=0.1)[1])


class Review(Base):
    def setUp(self):
        super().setUp()
        shutil.copytree(REPO / "library", self.root / "library")
        (self.root / "config.ini").write_text("[review]\nuser = x\nrecent = 10\n")
        self.set_time()
        self.clock = jst("2026-12-27 10:00")
        self.path = self.root / "records/abc490.md"

    def subs(self):
        s = jst(f"{SAT} 21:00").timestamp()
        rows = (("a", 3, "AC"), ("b", 10, "WA"), ("b", 12, "CE"), ("b", 14, "WA"), ("b", 20, "AC"), ("b", 25, "WA"),
                ("c", 60, "TLE"), ("c", 130, "AC"), ("d", 90, "WA"))
        return [{"task": f"abc490_{t}", "at": s + m * 60, "result": r} for t, m, r in rows]

    def update(self, subs):
        with mock.patch.object(review, "fetch_submissions", return_value=subs):
            return self.quiet(review.main, ["490"])

    def test_record_keeps_handwriting(self):
        self.assertEqual(self.update(None), 0)  # 正誤を取れなかったとき
        self.assertEqual(review.parse(self.path.read_text())["problems"]["B"]["結果"], "")
        text = self.path.read_text().replace("## D\n- 結果:", "## D\n- 結果: 未挑戦")
        text = text.replace("- 原因:", "- 原因: 計算量", 1)
        self.path.write_text(text)
        self.update(self.subs())
        p = review.parse(self.path.read_text())["problems"]
        self.assertEqual([p[k]["結果"] for k in "ABCD"], ["解けた", "解けた", "終了後に解けた", "未挑戦"])
        self.assertEqual([p[k]["誤答"] for k in "ABCD"], ["0", "2", "1", "1"])
        self.assertEqual(p["B"]["時間"], "（開始から20分で正解）")
        self.assertEqual(p["A"]["原因"], "計算量")
        before = self.path.read_text()
        self.update(self.subs())
        self.assertEqual(self.path.read_text(), before)

    def test_pending_judge_stays_blank(self):
        self.assertEqual(review.verdict([{"at": 1, "result": "WJ"}], jst(SAT + " 21:00"), jst(SAT + " 22:00"), True)[0], None)

    def test_waits_for_missing_submissions(self):
        track.log_path("abc490").parent.mkdir(parents=True)
        track.log_path("abc490").write_text("".join(json.dumps(
            {"at": jst(f"{SAT} {t}").isoformat(), "event": "submit", "task": "abc490_c", "rc": 0}) + "\n"
            for t in ("22:00", "22:10")))
        self.update([])
        self.assertEqual({p["結果"] for p in review.parse(self.path.read_text())["problems"].values()}, {""})
        self.update(self.subs()[:7])  # C は2回のうち1回だけ反映
        p = review.parse(self.path.read_text())["problems"]
        self.assertEqual((p["A"]["結果"], p["C"]["結果"]), ("解けた", ""))
        self.update(self.subs())
        self.assertEqual(review.parse(self.path.read_text())["problems"]["C"]["結果"], "終了後に解けた")

    def test_not_during_contest(self):
        self.clock = jst(f"{SAT} 21:30")
        self.assertEqual(self.update(self.subs()), 1)
        self.assertFalse(self.path.exists())

    def test_redo_schedule(self):
        base = date(2026, 12, 26)
        d = lambda n: base + timedelta(days=n)  # noqa: E731
        self.assertEqual([review.next_due(base, x) for x in ([], [d(1)], [d(1), d(7)], [d(1), d(7), d(30)])],
                         [d(1), d(7), d(30), None])
        self.assertEqual(review.next_due(base, [d(10)]), d(16))  # 遅れた分だけ後ろへ
        self.update(self.subs())
        (self.path.parent / "old.md").write_text("# 以前の表\n")  # 対象外のファイル
        due = lambda: [(i[0], i[2]) for i in review.redo_list(review.load_records())]  # noqa: E731
        self.assertEqual(due(), [(d(1), "C"), (d(1), "D")])
        self.assertNotIn("old.md", self.out.getvalue())
        self.quiet(review.main, ["done", "abc490", "c"])
        self.quiet(review.main, ["done", "490", "C"])  # 同じ日は1回だけ
        self.assertEqual(due(), [(d(1), "D"), (d(7), "C")])
        self.assertEqual(review.parse(self.path.read_text())["problems"]["D"]["解き直し"], "")

    def test_cautions(self):
        causes = {"488": ("計算量", "境界・添字"), "489": ("計算量、読み違い", "計算量"), "490": ("初期化", "読み違い")}
        for i, (n, (a, b)) in enumerate(causes.items()):
            text = f"# abc{n} (2026-12-{10 + i * 7})\n"
            for name, c in (("A", a), ("B", b)):
                text = review.fill(text, name, {"結果": "解けた", "原因": c, "手がかり": f"h{n}{name}"})
            self.path.parent.mkdir(exist_ok=True)
            (self.path.parent / f"abc{n}.md").write_text(text)
        top = review.cautions(review.load_records(), 10)
        self.assertEqual([(c, len(w)) for c, w, _ in top], [("計算量", 3), ("読み違い", 2), ("初期化", 1)])
        self.assertEqual(top[0][2], "h489A")
        self.assertEqual(len(review.cautions(review.load_records(), 1)), 2)

    def test_broken_record_is_not_overwritten(self):
        self.path.parent.mkdir()
        self.path.write_text("自由なメモ\n")
        self.assertEqual(self.update(self.subs()), 1)
        self.assertEqual(self.path.read_text(), "自由なメモ\n")
