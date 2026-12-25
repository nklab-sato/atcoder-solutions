"""python3 -m unittest discover tests  （ネットワークは使わない）"""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import check  # noqa: E402
import contest  # noqa: E402
import precheck  # noqa: E402


def jst(text):
    return datetime.strptime(text, "%Y-%m-%d %H:%M").replace(tzinfo=contest.JST)


SAT = "2026-12-26"  # 土曜


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.clock = jst("2026-12-23 12:00")
        for p in (mock.patch.object(contest, "ROOT", self.root),
                  mock.patch.object(contest, "STATE_DIR", self.root / ".contest"),
                  mock.patch.object(contest, "now", lambda: self.clock)):
            p.start()
            self.addCleanup(p.stop)
        self.out = io.StringIO()

    def quiet(self, f, *args):
        with contextlib.redirect_stdout(self.out), contextlib.redirect_stderr(self.out):
            return f(*args)

    def set_time(self, cid="abc490", start=f"{SAT} 21:00", end=f"{SAT} 22:40"):
        self.assertEqual(self.quiet(contest.cmd_set, cid, start, end), 0)

    def judge(self, text):
        name, block, warn, _ = contest.judge(contest.load_state(), jst(text))
        return name, block, warn


class ContestMode(Base):
    def test_four_states(self):
        self.assertEqual(self.judge("2026-12-23 12:00"), (contest.UNKNOWN, False, True))
        self.set_time()
        self.assertEqual(self.judge("2026-12-23 12:00"), (contest.BEFORE, False, False))
        self.assertEqual(self.judge(f"{SAT} 20:59"), (contest.BEFORE, False, False))
        self.assertEqual(self.judge(f"{SAT} 21:00"), (contest.RUNNING, True, False))
        self.assertEqual(self.judge(f"{SAT} 22:39"), (contest.RUNNING, True, False))
        self.assertEqual(self.judge(f"{SAT} 22:40"), (contest.AFTER, False, True))   # ARC/AGC の警告
        self.assertEqual(self.judge("2026-12-28 12:00"), (contest.AFTER, False, False))

    def test_weekend_window_without_time(self):
        for text, block in ((f"{SAT} 20:49", False), (f"{SAT} 20:50", True), ("2026-12-27 00:29", True),
                            ("2026-12-27 00:30", False), ("2026-12-27 20:50", True), ("2026-12-28 00:29", True),
                            ("2026-12-28 00:30", False), ("2026-12-25 21:30", False), (f"{SAT} 00:10", False)):
            self.assertEqual(self.judge(text), (contest.UNKNOWN, block, True), text)

    def test_other_day_does_not_vouch_for_today(self):
        self.set_time("abc489", "2026-12-20 21:00", "2026-12-20 22:40")
        self.assertEqual(self.judge(f"{SAT} 21:30"), (contest.UNKNOWN, True, True))
        self.set_time("abc490", "2026-12-27 21:00", "2026-12-27 22:40")
        self.assertEqual(self.judge(f"{SAT} 21:30"), (contest.UNKNOWN, True, True))

    def test_after_midnight_belongs_to_previous_day(self):
        self.set_time()
        self.assertEqual(self.judge("2026-12-27 00:20"), (contest.AFTER, False, True))

    def test_overlapping_contests(self):
        self.set_time()
        self.set_time("arc235", f"{SAT} 22:00", f"{SAT} 23:59")
        self.assertEqual(self.judge(f"{SAT} 23:00")[:2], (contest.RUNNING, True))

    def test_manual_off_cannot_release_running(self):
        self.set_time()
        self.clock = jst(f"{SAT} 21:30")
        self.quiet(contest.cmd_manual, True)
        self.quiet(contest.cmd_manual, False)
        self.assertEqual(self.judge(f"{SAT} 21:30"), (contest.RUNNING, True, False))
        self.assertEqual(self.quiet(contest.cmd_set, "abc490", f"{SAT} 21:00", f"{SAT} 21:20"), 1)
        self.assertEqual(self.quiet(contest.cmd_set, "abc490", f"{SAT} 22:00", f"{SAT} 23:00"), 1)
        self.assertEqual(self.quiet(contest.cmd_set, "abc490", f"{SAT} 21:00", f"{SAT} 23:00"), 0)

    def test_manual_on(self):
        self.quiet(contest.cmd_manual, True)
        self.assertEqual(self.judge("2026-12-23 12:00"), (contest.RUNNING, True, False))
        self.quiet(contest.cmd_manual, False)
        self.assertEqual(self.judge("2026-12-23 12:00")[0], contest.UNKNOWN)

    def test_register(self):
        times = (jst(f"{SAT} 21:00"), jst(f"{SAT} 22:40"))
        with mock.patch.object(contest, "fetch_times", side_effect=OSError("x")):
            self.assertEqual(self.quiet(contest.cmd_register, "abc490"), 1)
        self.assertEqual(self.judge(f"{SAT} 12:00"), (contest.UNKNOWN, False, True))
        with mock.patch.object(contest, "fetch_times", return_value=times) as fetch:
            self.assertEqual(self.quiet(contest.cmd_register, "abc490"), 0)
            self.assertEqual(self.quiet(contest.cmd_register, "abc490"), 0)
            self.assertEqual(fetch.call_count, 1)  # 保存済みならアクセスしない
        self.assertEqual(self.judge(f"{SAT} 21:30")[0], contest.RUNNING)

    def test_parse(self):
        page = ('var startTime = moment("2026-12-20T21:00:00+09:00");\n'
                'var endTime = moment("2026-12-20T22:40:00+09:00");')
        self.assertEqual(contest.parse_times(page), (jst("2026-12-20 21:00"), jst("2026-12-20 22:40")))
        for bad in ("", page.replace("+09:00", ""), page.replace("22:40", "20:00")):
            with self.assertRaises(ValueError):
                contest.parse_times(bad)

    def test_broken_state_is_unknown(self):
        (self.root / ".contest").mkdir()
        for text in ("{", "[]", '{"contests": {"abc490": {"start": "2026-12-26T21:00:00"}}}'):
            (self.root / ".contest/state.json").write_text(text)
            self.assertEqual(self.judge("2026-12-23 12:00"), (contest.UNKNOWN, False, True))
            self.assertEqual(self.judge(f"{SAT} 21:30"), (contest.UNKNOWN, True, True))


class Hook(Base):
    def hook(self, text, event="UserPromptSubmit", raw=None):
        self.clock = jst(text)
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(sys, "stdin", io.StringIO(raw or json.dumps({"hook_event_name": event}))), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            return contest.cmd_hook(False), out.getvalue(), err.getvalue()

    def test_stop_and_resume(self):
        rc, out, _ = self.hook("2026-12-23 12:00")
        self.assertEqual(rc, 0)
        self.assertIn("不明", json.loads(out)["systemMessage"])
        self.set_time()
        self.assertEqual(self.hook(f"{SAT} 20:59"), (0, "", ""))
        for event in contest.HOOK_EVENTS:
            rc, _, err = self.hook(f"{SAT} 21:00", event)
            self.assertEqual(rc, 2)
            self.assertIn("コンテストモード", err)
        self.assertEqual(self.hook("2026-12-28 12:00"), (0, "", ""))

    def test_failure_blocks(self):
        self.assertEqual(self.hook("2026-12-23 12:00", raw="{broken")[0], 2)

    def test_user_hook_install_keeps_other_settings(self):
        home = self.root / "home"
        (home / ".claude").mkdir(parents=True)
        path = home / ".claude/settings.json"
        before = {"model": "x", "hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "a"}]}]}}
        path.write_text(json.dumps(before))
        with mock.patch.dict(os.environ, {"HOME": str(home)}):
            self.quiet(contest.cmd_user_hook, True)
            self.quiet(contest.cmd_user_hook, True)
            data = json.loads(path.read_text())
            self.assertEqual(len(data["hooks"]["PreToolUse"]), 2)
            self.assertEqual(check.hook_problems(path), [])
            self.quiet(contest.cmd_user_hook, False)
        self.assertEqual(json.loads(path.read_text()), before)


class PreSubmit(Base):
    GOOD = "// 参照URL: https://example.com/a/b\n#define debug(x) cerr << (x)\nint main() { return 0; }\n"

    def setUp(self):
        super().setUp()
        (self.root / "config.ini").write_text("[reference]\nurl = https://example.com/a/b\n")
        self.file = self.root / "ABC/490/A.cpp"
        self.file.parent.mkdir(parents=True)
        self.set_time()
        self.clock = jst(f"{SAT} 21:10")

    def tested(self, code=GOOD, rc=0):
        self.file.write_text(code)
        precheck.cmd_begin(self.file, "abc490_a")
        precheck.cmd_end("abc490_a", rc)

    def problems(self, task="abc490_a"):
        return precheck.find_problems(self.file, task, self.clock)[1]

    def test_ok(self):
        self.tested()
        self.assertEqual(self.problems(), [])
        self.file.write_text(self.GOOD.replace("\n", "\r\n"))  # 改行コードの違いは無視
        self.assertEqual(self.problems(), [])

    def test_url(self):
        for code in (self.GOOD.replace("https", "xx"), self.GOOD.replace("a/b", "a/bc")):
            self.tested(code)
            self.assertEqual(self.problems(), ["参照URLがない"])
        self.clock = jst("2026-12-28 12:00")  # 終了後の練習では確認しない
        self.assertEqual(self.problems(), [])

    def test_past_abc_without_time(self):
        over = lambda cid, now: precheck.is_over(cid, contest.load_state()["contests"], jst(now))
        before, during = f"{SAT} 20:50", f"{SAT} 21:10"     # 保存してあるのは abc490 だけ
        self.assertTrue(over("abc488", before))
        for cid in ("abc490", "abc491", "arc100", "agc001"):
            self.assertFalse(over(cid, during), cid)
        with mock.patch.object(precheck, "LAST_KNOWN_ABC", 400):
            self.assertFalse(over("abc489", before))        # 次の回が始まるまでは、終わったと決めない
            self.assertTrue(over("abc489", during))

    def test_sample(self):
        self.file.write_text(self.GOOD)
        self.assertEqual(self.problems(), ["サンプル未実行"])
        precheck.cmd_begin(self.file, "abc490_a")
        self.assertEqual(self.problems(), ["サンプル失敗"])  # 途中で終わった
        precheck.cmd_end("abc490_a", 0)
        self.file.write_text(self.GOOD + "// x")
        self.assertEqual(self.problems(), ["変更後にサンプル未実行"])

    def test_wrong_task(self):
        self.tested()
        (self.file.parent / "B.cpp").write_text(self.GOOD)
        self.assertEqual(self.problems(), ["B.cpp と同じ内容"])
        self.assertTrue(any("提出先が abc489" in p for p in self.problems("abc489_a")))

    def test_debug(self):
        for line, hit in (("debug(x);", True), ("  cerr << 1;", True), ("// debug(x);", False),
                          ("/* cerr\n */", False), ('cout << "cerr debug(";', False),
                          ("#define D(x) \\\n  cerr << x", False), ("int debugger = 1;", False)):
            self.assertEqual(bool(precheck.debug_lines(line)), hit, line)

    def test_second_press(self):
        def press(sec):
            self.clock = base + timedelta(seconds=sec)
            return self.quiet(precheck.cmd_check, self.file, "abc490_a")
        base = self.clock
        self.tested(rc=1)
        self.assertEqual([press(0), press(0.5), press(5)], [3, 3, 0])
        self.assertEqual(press(10), 3)                  # 提出した後は、また確認する
        self.tested(self.GOOD + "int y;", rc=1)
        self.assertEqual([press(15), press(20)], [3, 0])  # 内容が変わったら、もう一度止める
        self.assertEqual([press(30), press(700)], [3, 3])  # 時間が経ったら無効

    def test_auto(self):
        auto = lambda: self.quiet(precheck.cmd_auto, self.file, "abc490_a")
        self.tested()
        self.assertEqual(auto(), 3)                     # 設定がなければ提出しない
        with open(self.root / "config.ini", "a") as f:
            f.write("[submit]\nafter_test = on\n")
        self.assertEqual([auto(), auto()], [0, 3])      # 同じ内容は1回だけ
        self.tested(self.GOOD + "int y;")
        self.assertEqual(auto(), 0)
        self.tested()
        self.assertEqual(auto(), 3)                     # 前に出した内容に戻しても提出しない
        self.tested(self.GOOD + "int z;")
        self.assertEqual(self.quiet(precheck.cmd_check, self.file, "abc490_a"), 0)
        self.assertEqual(auto(), 3)                     # F8 で出した内容も同じ
        for code, rc in ((self.GOOD + "int w;", 1), (self.GOOD + "debug(1);", 0)):
            self.tested(code, rc)
            for sec in (0, 5):                          # 押し直しても通さない
                self.clock += timedelta(seconds=sec)
                self.assertEqual(auto(), 3)

    def test_auto_waits_from_c(self):
        with open(self.root / "config.ini", "a") as f:
            f.write("[submit]\nafter_test = on\n")
        self.file = self.file.with_name("C.cpp")
        self.file.write_text(self.GOOD)
        precheck.cmd_begin(self.file, "abc490_c")
        precheck.cmd_end("abc490_c", 0)
        def auto(reply):
            with mock.patch("builtins.input", side_effect=reply):
                return self.quiet(precheck.cmd_auto, self.file, "abc490_c")
        def f8(_):
            precheck.mark_sent("abc490_c", precheck.normalize(self.file))
            return ""
        def edit(_):
            self.file.write_text(self.GOOD + "// x")
            return ""
        for reply in ([KeyboardInterrupt], [EOFError], ["./test_runner.sh C.cpp"], edit):
            self.assertEqual(auto(reply), 3)
        self.file.write_text(self.GOOD)
        self.assertEqual([auto([""]), auto([""])], [0, 3])  # やめた後でも提出でき、二重には出さない
        (self.root / ".contest/sent/abc490_c.json").unlink()
        self.assertEqual(auto(f8), 3)                       # 待つ間に F8 で提出した

    def test_checklist_only_before_enter(self):
        def shown():
            out = io.StringIO()
            with contextlib.redirect_stdout(out), mock.patch("builtins.input", return_value=""):
                self.assertTrue(precheck.wait_enter())
            return out.getvalue()
        self.assertEqual(shown(), "")                       # off ならコンテスト中は表示しない
        with open(self.root / "config.ini", "a") as f:
            f.write("[during_contest]\nchecklist = on\n[submit]\nafter_test = on\n")
        self.assertIn("計算量", shown())
        self.tested()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(precheck.cmd_auto(self.file, "abc490_a"), 0)
        self.assertEqual(out.getvalue(), "")                # A と B はすぐ提出する

    def test_auto_skips_committed(self):
        def git(*a):
            subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@example.com",
                            "-c", "commit.gpgsign=false", *a], check=True, capture_output=True)
        self.tested()
        git("init", "-q")
        self.assertFalse(precheck.committed(self.file))
        git("add", "ABC")
        git("commit", "-qm", "x")
        self.assertTrue(precheck.committed(self.file))
        self.file.write_text(self.GOOD + "// x")
        self.assertFalse(precheck.committed(self.file))


class PreContest(Base):
    def test_jsonc(self):
        path = self.root / "s.json"
        path.write_text('{\n // a\n "u": "http://x,}", /* b */ "v": [1,],\n}')
        self.assertEqual(check.read_jsonc(path), {"u": "http://x,}", "v": [1]})

    def test_repo_settings(self):
        root = Path(__file__).resolve().parent.parent
        self.assertEqual(check.hook_problems(root / ".claude/settings.json"), [])
        self.assertTrue(check.read_jsonc(root / ".vscode/settings.json")["chat.disableAIFeatures"])

    def test_extension_names(self):
        for name in ("Codeium.codeium", "openai.chatgpt", "Google.geminicodeassist", "saoudrizwan.claude-dev",
                     "Continue.continue", "VisualStudioExptTeam.vscodeintellicode", "sourcegraph.cody-ai"):
            self.assertTrue(check.AI_EXT.search(name), name)
        for name in ("ms-vscode.cpptools", "ms-python.python", "ms-ceintl.vscode-language-pack-ja",
                     "eamodio.gitlens", "ms-vscode-remote.remote-wsl", "esbenp.prettier-vscode"):
            self.assertFalse(check.AI_EXT.search(name), name)


if __name__ == "__main__":
    unittest.main()
