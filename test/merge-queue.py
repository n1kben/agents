#!/usr/bin/env python3
"""Runs bin/merge-queue and its hook in throwaway repositories."""
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
GITS = [folder for folder in ("/usr/bin", "/opt/homebrew/bin") if os.path.exists(f"{folder}/git")]

CHECK = """#!/bin/sh
# Slow enough for others to join the line. Fails on a file called bad, or on half and other together.
echo "start $(ls | tr '\\n' ' ')" >> $EVENTS
echo $$ > $EVENTS.pid
sleep ${CHECK_TIME:-0.3}
while [ -e $EVENTS.hold ]; do sleep 0.05; done
echo end >> $EVENTS
if [ -e bad ]; then echo "bad is here"; exit 1; fi
if [ -e half ] && [ -e other ]; then echo "half and other don't go together"; exit 1; fi
"""

# Stands in for Simlock: counts leases, and fails the ones listed in SIMLOCK_FAILS the way Simlock does.
SIMLOCK = """#!/bin/sh
count=$(( $(cat $EVENTS.leases 2>/dev/null || echo 0) + 1 ))
echo $count > $EVENTS.leases
case " $SIMLOCK_FAILS " in *" $count "*)
    echo "{\\"error\\":{\\"code\\":\\"${SIMLOCK_ERROR:-PROVISION_FAILED}\\",\\"message\\":\\"no simulator\\"}}" >&2
    exit ${SIMLOCK_EXIT:-1};;
esac
echo '{"device":{"address":"SIM"}}'
"""

# Leases like a real check does, then runs the usual one.
SIMCHECK = """#!/bin/sh
simlock lease --platform ios 2>$EVENTS.err || { echo "Simlock didn't lease a simulator:"; cat $EVENTS.err; exit 1; }
exec ./check.sh
"""


class Case(unittest.TestCase):
    git_folder = GITS[0]

    def setUp(self):
        self.home = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.home, ignore_errors=True)
        os.makedirs(f"{self.home}/.githooks")
        self.file(f"{self.home}/.gitconfig", "[user]\nname = t\nemail = t@example.com\n[core]\nhooksPath = ~/.githooks\n")
        os.symlink(f"{ROOT}/hooks/reference-transaction", f"{self.home}/.githooks/reference-transaction")
        self.env = {"HOME": self.home, "PATH": f"{self.git_folder}:/usr/bin:/bin", "EVENTS": f"{self.home}/events",
                    "MERGE_QUEUE_STATE_DIR": f"{self.home}/state"}
        self.main = f"{self.home}/repo"
        self.git("init", "-q", "-b", "main", self.main, cwd=self.home)
        self.file(f"{self.main}/check.sh", CHECK)
        self.file(f"{self.main}/shared", "0\n")
        self.git("add", ".")
        self.git("commit", "-qm", "base")

    def file(self, path, text):
        with open(path, "w") as file:
            file.write(text)
        os.chmod(path, 0o755)

    def shell(self, *args, cwd=None, **env):
        return subprocess.run(args, cwd=cwd or self.main, env={**self.env, **env}, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, universal_newlines=True)

    def git(self, *args, cwd=None):
        done = self.shell("git", *args, cwd=cwd)
        self.assertEqual(done.returncode, 0, done.stdout)
        return done.stdout.strip()

    def configure(self, text="check = ./check.sh"):
        self.file(f"{self.main}/.merge-queue", f"[merge-queue]\n{text}\n")
        self.git("add", ".")
        self.assertEqual(self.shell("git", "commit", "-qm", "queue", MERGE_QUEUE="1").returncode, 0)

    def branch(self, name, file=None, text="x\n"):
        folder = f"{self.home}/{name}"
        self.git("worktree", "add", "-q", "-b", name, folder, "main")
        self.commit(folder, file or name, text)
        return folder

    def commit(self, folder, file, text="x\n"):
        self.file(f"{folder}/{file}", text)
        self.git("add", ".", cwd=folder)
        self.git("commit", "-qm", f"add {file}", cwd=folder)

    def on_main(self, file, text="x\n"):
        self.file(f"{self.main}/{file}", text)
        self.git("add", ".")
        self.assertEqual(self.shell("git", "commit", "-qm", f"add {file}", MERGE_QUEUE="1").returncode, 0)

    def queue(self, name, *options, **env):
        return self.shell(f"{ROOT}/bin/merge-queue", *options, f"{name} works", cwd=f"{self.home}/{name}", **env)

    def start(self, name, **env):
        process = subprocess.Popen([f"{ROOT}/bin/merge-queue", f"{name} works"], cwd=f"{self.home}/{name}", env={**self.env, **env},
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
        self.addCleanup(lambda: (process.poll() is None and process.kill(), process.wait(), process.stdout.close()))
        return process

    def until(self, condition):
        for _ in range(1200):  # A minute: the machine may be busy.
            if condition():
                return
            time.sleep(0.05)
        self.fail("waited too long")

    def events(self):
        try:
            with open(f"{self.home}/events") as file:
                return file.read()
        except FileNotFoundError:
            return ""

    def in_line(self, count):
        """Waits until that many are in line."""
        line = f"{self.main}/.git/merge-queue/line"
        self.until(lambda: len([name for name in os.listdir(line) if re.fullmatch(r"\d+-\d+", name)]) == count)

    def hold(self):
        """Checks don't finish until this is called back, however slow the machine is."""
        hold = f"{self.home}/events.hold"
        open(hold, "w").close()
        return lambda: os.remove(hold)

    def together(self, *names):
        """The first is being checked when the rest join, one after the other, so they form one group."""
        self.branch("first")
        release = self.hold()
        first = self.start("first")
        self.until(lambda: "start" in self.events())
        rest = []
        for name in names:
            rest.append(self.start(name))
            self.in_line(len(rest) + 1)
        release()
        return [(process.communicate()[0], process.returncode) for process in [first, *rest]]

    def merged(self):
        return re.findall(r"Merge branch '(\w+)'", self.git("log", "--first-parent", "--reverse", "--format=%s", "main"))


class Queue(Case):
    def test_merges_and_moves_the_branch(self):
        self.configure()
        folder = self.branch("one")
        self.configure("check = ./check.sh\n# main moves on")
        done = self.queue("one")
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertEqual(self.git("log", "-1", "--format=%s"), "Merge branch 'one': one works")
        self.assertEqual(self.git("rev-parse", "main^2"), self.git("rev-parse", "HEAD", cwd=folder))
        self.assertTrue(os.path.exists(f"{self.main}/one"))
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(self.queue("one").returncode, 1)

    def test_everyone_waiting_is_checked_once(self):
        self.configure()
        for name in "abcd":
            self.branch(name)
        results = self.together(*"abcd")
        self.assertEqual([code for _, code in results], [0] * 5, results)
        self.assertEqual(self.events().count("start"), 2)
        self.assertEqual(self.merged(), ["first", *"abcd"])
        self.assertIn("together with a, c, d", results[2][0])

    def test_only_the_broken_one_leaves(self):
        self.configure()
        for name in "abcd":
            self.branch(name, file="bad" if name == "c" else None)
        results = self.together(*"abcd")
        self.assertEqual([code for _, code in results], [0, 0, 0, 1, 0], results)
        self.assertIn("bad is here", results[3][0])
        self.assertEqual(self.merged(), ["first", *"abd"])

    def test_two_that_only_break_together(self):
        self.configure()
        self.branch("half")
        self.branch("other")
        results = self.together("half", "other")
        self.assertEqual([code for _, code in results], [0, 0, 1], results)

    def test_conflicts(self):
        self.configure()
        self.branch("a", file="shared", text="a\n")
        self.branch("b", file="shared", text="b\n")
        self.branch("c")
        results = self.together(*"abc")
        self.assertEqual([code for _, code in results], [0, 0, 1, 0], results)
        self.assertIn("it conflicts with main: shared", results[2][0])
        self.assertEqual(self.merged(), ["first", "a", "c"])
        self.assertEqual(self.git("status", "--porcelain", cwd=f"{self.home}/b"), "")

    def test_a_conflict_with_main_is_caught_before_joining(self):
        self.configure()
        self.branch("a", file="shared", text="a\n")
        self.on_main("shared", "main\n")
        done = self.queue("a")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("NOT queued, it conflicts with main: shared", done.stdout)
        self.assertNotIn("start", self.events())

    def test_the_precheck_runs_on_main_before_joining(self):
        self.configure("check = ./check.sh\nprecheck = test ! -e broken")
        folder = self.branch("a")
        self.on_main("broken")  # main changed in a way that breaks the branch
        done = self.queue("a")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("rebased on main", done.stdout)
        self.assertIn("NOT queued, the precheck failed", done.stdout)
        self.assertNotIn("start", self.events())
        self.git("rm", "-q", "broken", cwd=folder)
        self.git("commit", "-qm", "fix", cwd=folder)
        done = self.queue("a")
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertEqual(self.merged(), ["a"])

    def test_someone_who_is_stopped_loses_their_place(self):
        self.configure()
        for name in "abc":
            self.branch(name)
        for how in (signal.SIGTERM, signal.SIGKILL):
            with self.subTest(how=how):
                os.path.exists(f"{self.home}/events") and os.remove(f"{self.home}/events")
                name = "a" if how == signal.SIGTERM else "b"
                leader = self.start(name, CHECK_TIME="30")
                self.until(lambda: "start" in self.events())
                with open(f"{self.home}/events.pid") as file:
                    check = int(file.read())
                leader.send_signal(how)
                leader.wait()
                if how == signal.SIGKILL:
                    done = self.queue("c")
                    self.assertEqual(done.returncode, 0, done.stdout)
                self.until(lambda: subprocess.run(["ps", "-p", str(check)], stdout=subprocess.PIPE).returncode)
        self.assertEqual(self.merged(), ["c"])

    def test_a_group_starts_over_when_someone_leaves(self):
        self.configure()
        self.branch("a")
        self.branch("b")
        self.branch("first")
        release = self.hold()
        first = self.start("first")
        self.until(lambda: "start" in self.events())
        a = self.start("a", CHECK_TIME="5")
        self.in_line(2)
        b = self.start("b")
        self.in_line(3)
        b.send_signal(signal.SIGSTOP)  # Keeps its place, but leaves leading the group to a.
        release()
        self.until(lambda: self.events().count("start") == 2)
        b.kill()
        self.assertEqual(first.wait(), 0)
        output = a.communicate()[0]
        self.assertEqual(a.returncode, 0, output)
        self.assertIn("b left the queue", output)
        self.assertEqual(self.merged(), ["first", "a"])

    def test_edits_in_mains_folder(self):
        self.configure()
        self.branch("a", file="shared", text="a\n")
        self.branch("b")
        self.file(f"{self.main}/shared", "mine\n")
        done = self.queue("a")
        self.assertEqual(done.returncode, 1)
        self.assertIn("uncommitted changes to the same files: shared", done.stdout)
        self.assertEqual(self.queue("b").returncode, 0)
        with open(f"{self.main}/shared") as file:
            self.assertEqual(file.read(), "mine\n")

    def test_work_done_while_waiting_is_kept(self):
        self.configure()
        folder = self.branch("a")
        process = self.start("a", CHECK_TIME="1")
        self.until(lambda: "start" in self.events())
        self.commit(folder, "later")
        output = process.communicate()[0]
        self.assertIn("moved on", output)
        self.assertTrue(os.path.exists(f"{folder}/later"))
        self.assertFalse(os.path.exists(f"{self.main}/later"))

    def test_without_a_check(self):
        self.branch("a")
        before = self.git("rev-parse", "main")
        done = self.queue("a")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("NOT merged, this repository doesn't say what to check", done.stdout)
        self.assertEqual(self.git("rev-parse", "main"), before)
        done = self.queue("a", "--unchecked")
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertIn("nothing was checked", done.stdout)
        self.assertEqual(self.merged(), ["a"])

    def test_unchecked_still_runs_the_check_there_is(self):
        self.configure()
        self.branch("a", file="bad")
        done = self.queue("a", "--unchecked")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("bad is here", done.stdout)

    def flaky(self, rerun):
        """A check with a test that fails wherever there's a file called flaky. Git config takes ; as a comment."""
        self.configure(f"check = ./check.sh && ! cat flaky 2>/dev/null\nrerun = {rerun}")

    def test_a_flaky_test_doesnt_keep_a_group_out(self):
        self.flaky("grep FAILED $MERGE_QUEUE_LOG && echo wobbly passed this time")
        for name in "ab":
            self.branch(name, file="flaky" if name == "b" else None, text="FAILED: wobbly\n")
        results = self.together(*"ab")
        self.assertEqual([code for _, code in results], [0, 0, 0], results)
        self.assertEqual(self.merged(), ["first", *"ab"])
        for output, _ in results[1:]:
            self.assertNotIn("splitting", output)
            self.assertIn("some tests are flaky", output)
            self.assertIn("FAILED: wobbly\nwobbly passed this time", output)
        self.assertNotIn("flaky", results[0][0])

    def test_a_test_that_fails_again_still_fails(self):
        self.flaky("echo still FAILED: wobbly && false")
        self.branch("a", file="flaky", text="FAILED: wobbly\n")
        done = self.queue("a")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("running what failed again", done.stdout)
        self.assertIn("NOT merged, the checks failed", done.stdout)
        self.assertEqual(self.merged(), [])

    def test_says_why_each_test_failed(self):
        self.configure("check = ./tests.sh")
        self.branch("a", file="tests.sh", text="""#!/bin/sh
echo '✘ Test "Sums" recorded an issue at Sum.swift:4:9: Expectation failed: (1 + 1 → 2) == 3'
echo '↳ 1 + 1 → 2'
echo 'Sum.swift:9: error: -[SumTests testSum] : XCTAssertEqual failed: ("2") is not equal to ("3")'
for i in $(seq 50); do echo "2027-01-01 16:33:13.181 xcodebuild[10461:40667] [MT] IDELaunchParametersSnapshot: $i"; done
mkdir -p build/Test.xcresult
echo 'Failing tests:'
exit 1
""")
        # A stand-in for Xcode's, with the bundle the check made.
        self.file(f"{self.home}/xcrun", """#!/bin/sh
echo '{"testFailures": [{"testIdentifierString": "ScrollTests/slides()", "failureText": "Expectation failed: jumps.isEmpty\\\\njumps → [1]"}]}'
""")
        done = self.queue("a", PATH=f"{self.home}:{self.env['PATH']}")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertNotIn("IDELaunchParametersSnapshot", done.stdout)
        self.assertIn("Failing tests:\n\n== merge-queue: why it failed\n"
                      '✘ Test "Sums" recorded an issue at Sum.swift:4:9: Expectation failed: (1 + 1 → 2) == 3\n'
                      "  ↳ 1 + 1 → 2\n"
                      'Sum.swift:9: error: -[SumTests testSum] : XCTAssertEqual failed: ("2") is not equal to ("3")\n'
                      "✘ ScrollTests/slides()\n"
                      "  Expectation failed: jumps.isEmpty\n"
                      "  jumps → [1]\n"
                      "full result: ", done.stdout)
        self.assertRegex(done.stdout, r"full result: /.+/build/Test\.xcresult\n")

    def test_a_command_git_would_cut_short_isnt_queued(self):
        self.configure()
        folder = self.branch("a", file="bad")
        self.commit(folder, ".merge-queue", "[merge-queue]\ncheck = true; ./check.sh  # check.sh never runs\n")
        done = self.queue("a")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("NOT queued, .merge-queue has a ; or # that git takes as the start of a comment", done.stdout)
        self.assertIn("check = true; ./check.sh", done.stdout)
        self.commit(folder, ".merge-queue", '[merge-queue]\ncheck = "true; ./check.sh"  # a comment # to both\n')
        done = self.queue("a")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("bad is here", done.stdout)

    def test_a_branch_can_add_the_check(self):
        folder = self.branch("a")
        self.commit(folder, ".merge-queue", "[merge-queue]\ncheck = ./check.sh\n")
        self.assertEqual(self.queue("a").returncode, 0)
        self.assertIn("start", self.events())

    def test_refuses(self):
        folder = self.branch("a")
        self.file(f"{folder}/loose", "x")
        self.assertIn("commit your changes", self.queue("a").stdout)
        self.assertEqual(self.shell(f"{ROOT}/bin/merge-queue", "x").returncode, 2)
        self.assertEqual(self.shell(f"{ROOT}/bin/merge-queue").returncode, 2)

    def test_origin(self):
        origin, clone = f"{self.home}/origin", f"{self.home}/clone"
        self.configure("check = ./check.sh\npush = true")
        self.git("clone", "-q", "--bare", self.main, origin)
        self.git("remote", "add", "origin", origin)
        self.git("clone", "-q", origin, clone)
        push = lambda name: (self.commit(clone, name), self.git("push", "-q", cwd=clone))
        self.git("-C", clone, "config", "core.hooksPath", "/dev/null")
        push("theirs")
        self.branch("a")
        process = self.start("a", CHECK_TIME="1")
        self.until(lambda: "start" in self.events())
        push("during")
        output = process.communicate()[0]
        self.assertEqual(process.returncode, 0, output)
        self.assertIn("origin's main moved", output)
        self.assertIn("pushed", output)
        self.assertEqual(self.git("rev-parse", "main"), self.git("rev-parse", "main", cwd=origin))
        for name in ("a", "theirs", "during"):
            self.assertTrue(os.path.exists(f"{self.main}/{name}"), name)
        # Pulling is allowed with the hook on, and so is going nowhere.
        self.git("pull", "-q", cwd=clone)
        push("more")
        self.git("fetch", "-q", "origin")
        self.git("merge", "-q", "--ff-only", "origin/main")


    def simlock(self, fails, **env):
        """A check that leases from a stub Simlock, which fails the leases numbered in fails."""
        os.makedirs(f"{self.home}/bin")
        self.file(f"{self.home}/bin/simlock", SIMLOCK)
        self.file(f"{self.main}/simcheck.sh", SIMCHECK)
        self.configure("check = ./simcheck.sh")
        return {"PATH": f"{self.home}/bin:{self.env['PATH']}", "SIMLOCK_FAILS": fails, **env}

    def leases(self):
        with open(f"{self.home}/events.leases") as file:
            return int(file.read())

    def test_checks_again_when_simlock_cant_set_up_a_simulator(self):
        env = self.simlock("1")
        self.branch("one")
        done = self.queue("one", **env)
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertIn("Simlock couldn't set up a simulator (PROVISION_FAILED): checking once more", done.stdout)
        self.assertEqual(self.leases(), 2)
        self.assertEqual(self.merged(), ["one"])

    def test_a_group_keeps_together_when_simlock_cant_set_up_a_simulator(self):
        env = self.simlock("2")  # 1 is first's, alone. 2 is the group's.
        self.branch("a")
        self.branch("b")
        self.branch("first")
        release = self.hold()
        first = self.start("first", **env)
        self.until(lambda: "start" in self.events())
        rest = []
        for name in "ab":
            rest.append(self.start(name, **env))
            self.in_line(len(rest) + 1)
        release()
        results = [(process.communicate()[0], process.returncode) for process in [first, *rest]]
        self.assertEqual([code for _, code in results], [0, 0, 0], results)
        self.assertEqual(self.leases(), 3)
        self.assertNotIn("splitting", "".join(output for output, _ in results))
        self.assertEqual(self.merged(), ["first", "a", "b"])

    def test_gives_up_when_simlock_cant_set_up_a_simulator_twice(self):
        env = self.simlock("1 2")
        self.branch("one")
        done = self.queue("one", **env)
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("NOT merged, Simlock couldn't set up a simulator twice (PROVISION_FAILED)", done.stdout)
        self.assertEqual(self.leases(), 2)
        self.assertEqual(self.merged(), [])

    def test_a_flaky_test_is_run_again_after_simlock_is_tried_again(self):
        env = self.simlock("1")
        self.configure("check = ./simcheck.sh && ! cat flaky 2>/dev/null\n"
                       "rerun = grep FAILED $MERGE_QUEUE_LOG && echo wobbly passed this time")
        self.branch("one", file="flaky", text="FAILED: wobbly\n")
        done = self.queue("one", **env)
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertIn("checking once more", done.stdout)
        self.assertIn("FAILED: wobbly\nwobbly passed this time", done.stdout)
        self.assertEqual(self.leases(), 2)
        self.assertEqual(self.merged(), ["one"])

    def test_other_simlock_failures_fail_the_check(self):
        env = self.simlock("1", SIMLOCK_ERROR="NO_CAPACITY", SIMLOCK_EXIT="11")
        self.branch("one")
        done = self.queue("one", **env)
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("NOT merged, the checks failed", done.stdout)
        self.assertIn('"code":"NO_CAPACITY"', done.stdout)
        self.assertNotIn("once more", done.stdout)
        self.assertEqual(self.leases(), 1)
        self.assertEqual(self.merged(), [])


class Hook(Case):
    def blocked(self, *args):
        before = self.git("rev-parse", "main")
        done = self.shell("git", *args)
        self.assertEqual(self.git("rev-parse", "main"), before, args)
        self.assertIn("merge-queue", done.stdout, args)

    def test_blocks_main_and_nothing_else(self):
        self.configure()
        folder = self.branch("a")
        self.blocked("merge", "--no-ff", "a", "-m", "x")
        self.git("merge", "--abort")
        self.blocked("commit", "--allow-empty", "-m", "x")
        self.blocked("merge", "--ff-only", "a")
        self.blocked("update-ref", "refs/heads/main", "main~1")
        self.blocked("reset", "--hard", "main~1")
        self.git("reset", "-q", "--hard", "main")
        self.git("commit", "--allow-empty", "-m", "x", cwd=folder)
        for command in ("branch -f x main", "pack-refs --all", "gc -q", "switch -q -c y", "switch -q main", "branch -D y"):
            self.git(*command.split())
        self.assertEqual(self.shell("git", "commit", "--allow-empty", "-m", "x", MERGE_QUEUE="1").returncode, 0)

    def test_leaves_other_repositories_alone(self):
        self.git("commit", "--allow-empty", "-m", "x")
        self.git("reset", "-q", "--hard", "main~1")


if __name__ == "__main__":
    # Each test in a process of its own, all at once, and the hook's with every git on this machine.
    if len(sys.argv) > 1:
        Case.git_folder = os.environ["TEST_GIT"]
        unittest.main()
    names = [f"{case.__name__}.{name}" for case in (Queue, Hook) for name in unittest.TestLoader().getTestCaseNames(case)]
    jobs = [(name, folder) for name in names for folder in GITS]

    def one(job):
        return job, subprocess.run([sys.executable, __file__, job[0]], env={**os.environ, "TEST_GIT": job[1]},
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)

    failed = 0
    with ThreadPoolExecutor(5) as pool:
        for (name, folder), done in pool.map(one, jobs):
            print("ok  " if done.returncode == 0 else "FAIL", name, folder)
            if done.returncode:
                failed += 1
                print(done.stdout)
    sys.exit(bool(failed))
