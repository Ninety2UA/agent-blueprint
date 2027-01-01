"""peer-worker.sh with the real acpx and its real adapters, at one release of acpx.

It fetches packages from npm, so it runs only when asked:
  ACPX_CONTRACT=1 python3 -m unittest tests/peer/test_contract.py
ACPX_VERSION names the release (default: the newest in the range of acpx-transport.sh). The coding
CLIs are stubs. A shim named npx, first on PATH, narrows the range to that release, so the scripts
need no switch for tests. python3 tests/peer/test_contract.py --range runs every published release
of the range, several at once.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SCRIPTS = os.path.join(REPO, "skills", "ab-cross-model-review", "scripts")
WORKER = os.path.join(SCRIPTS, "peer-worker.sh")
with open(os.path.join(SCRIPTS, "acpx-transport.sh"), encoding="utf-8") as _fh:
    _transport = _fh.read()
LOWEST, HIGHEST = (re.search(r'^ACPX_%s_VERSION="(.+)"$' % end, _transport, re.M).group(1) for end in ("MIN", "MAX"))
VERSION = os.environ.get("ACPX_VERSION") or HIGHEST
STARTED = {"codex": 'trust_level="trusted"}} app-server', "claude": "--safe-mode", "pi": "--no-approve --tools read,grep,find,ls"}
ADAPTERS = {"codex": "@agentclientprotocol/codex-acp", "claude": "@agentclientprotocol/claude-agent-acp", "pi": "pi-acp"}


@unittest.skipUnless(os.environ.get("ACPX_CONTRACT") == "1", "set ACPX_CONTRACT=1 to run the real acpx")
class Route(unittest.TestCase):
    """A private home with stub CLIs, and peer-worker.sh in it."""

    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp(prefix="acpx-contract-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.job = os.path.join(self.root, "job")
        self.write("home/.keep", "")
        self.write("tmp/.keep", "")
        self.write("bin/npx", '#!/usr/bin/env bash\nargs=()\nfor a in "$@"; do case "$a" in "acpx@"*) a="acpx@%s" ;; esac; args+=("$a"); done\n'
                              'exec %s "${args[@]}"\n' % (VERSION, shutil.which("npx")), 0o755)
        self.env = dict(os.environ, PATH=self.root + "/bin" + os.pathsep + os.environ["PATH"], HOME=self.root + "/home",
                        TMPDIR=self.root + "/tmp",
                        npm_config_cache=os.environ.get("npm_config_cache") or os.path.join(os.path.expanduser("~"), ".npm"))
        for name in ("AGENT_BLUEPRINT_PEER", "AGENT_BLUEPRINT_PEER_RUN", "CODEX_SANDBOX_NETWORK_DISABLED"):
            self.env.pop(name, None)

    def write(self, name, text, mode=0o644):
        path = os.path.join(self.root, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.chmod(path, mode)
        return path

    def read(self, name):
        with open(os.path.join(self.root, name), encoding="utf-8") as fh:
            return fh.read()

    def agent(self, name, mode):
        """Install a CLI that speaks ACP itself."""
        self.write("bin/" + name, '#!/bin/sh\necho "$@" > "%s/%s.args"\nexec node "%s/acp-stub-agent.mjs" %s\n' % (self.root, name, HERE, mode), 0o755)

    def cli(self, name, help_text=""):
        """Install a CLI that only an adapter talks to: it notes how it was started and ends."""
        self.write("bin/" + name, '#!/bin/sh\ncase "$*" in *"mcp list --json") echo "[]"; exit 0 ;; esac\n[ "$1" = --help ] && { echo "%s"; exit 0; }\n'
                                  'case "$*" in *"auth status"*) exit 1 ;; esac\n'
                                  'echo "$@" >> "%s/%s.args"\nexit 1\n' % (help_text, self.root, name), 0o755)

    def worker(self, command, peer, **values):
        shutil.rmtree(self.job, ignore_errors=True)
        for folder in ("start", "work"):
            self.write("job/%s/package.json" % folder, '{"private": true}\n')
        self.write("job/start/prompt.md", "Review the change.\n")
        self.write("job/job.json", json.dumps(dict(dict(peer=peer, model="", effort="", keep_env=[], idle=60, hard=90, sign_in=60), **values)))
        return self.run_worker(command)

    def run_worker(self, command):
        done = subprocess.run(["bash", WORKER, command, self.job], env=self.env, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=150)
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout) if command == "session" else json.loads(self.read("job/outcome.json"))

    def requests(self, method):
        return [m["params"] for m in map(json.loads, filter(None, self.read("job/stream.jsonl").splitlines())) if m.get("method") == method]


class Contract(Route):
    def test_a_turn_that_ends(self):
        self.agent("grok", "end_turn")
        outcome = self.worker("run", "grok")
        self.assertEqual({k: outcome[k] for k in ("outcome", "sent", "reason", "acpx")},
                         {"outcome": "end_turn", "sent": True, "reason": "", "acpx": VERSION})
        self.assertEqual(self.read("job/reply.txt"), "stub reply")
        self.assertEqual(self.requests("session/new")[0]["cwd"], self.job + "/work")
        self.assertEqual(self.requests("session/new")[0]["mcpServers"], [])

    def test_a_refused_permission_does_not_end_the_review(self):
        self.agent("grok", "permission")
        outcome = self.worker("run", "grok")
        self.assertEqual((outcome["outcome"], outcome["reason"]), ("end_turn", ""))
        self.assertIn('"optionId":"reject"', self.read("job/stream.jsonl").replace(" ", ""))
        self.assertNotIn('"optionId":"allow"}}', self.read("job/stream.jsonl").replace(" ", ""))

    def test_a_refused_read_only_mode_ends_the_run_before_the_prompt(self):
        for name, mode in (("agy", "default"), ("cursor-agent", "ask")):
            with self.subTest(name):
                self.agent(name, "refuse")
                outcome = self.worker("run", name)
                self.assertEqual((outcome["outcome"], outcome["sent"]), ("not-sent", False))
                self.assertIn("the adapter refused mode=%s" % mode, outcome["reason"])
                self.assertEqual(self.requests("session/prompt"), [])

    def test_an_error_and_a_hang(self):
        self.agent("grok", "error")
        outcome = self.worker("run", "grok")
        self.assertEqual((outcome["outcome"], outcome["sent"]), ("error", True))
        self.assertIn("stub agent failure", outcome["reason"])
        self.agent("grok", "hang")
        outcome = self.worker("run", "grok", hard=8)
        self.assertEqual((outcome["outcome"], outcome["sent"]), ("incomplete", True))
        self.assertRegex(outcome["reason"], "not finished after 8 seconds|Timed out")

    def test_a_model_the_agent_offers_and_one_it_does_not(self):
        self.agent("grok", "models")
        self.assertEqual(self.worker("run", "grok", model="stub-model-b")["outcome"], "end_turn")
        self.assertIn("stub-model-b", json.dumps(self.requests("session/set_model") + self.requests("session/set_config_option")))
        outcome = self.worker("run", "grok", model="stub-model-z")
        self.assertFalse(outcome["sent"])
        self.assertIn("models it offers: stub-model-a, stub-model-b", outcome["reason"])

    def test_a_cli_started_through_its_wrapper_with_its_options(self):
        self.agent("agy", "end_turn")
        self.assertEqual(self.worker("run", "agy", effort="high")["outcome"], "end_turn")
        self.assertEqual(self.read("agy.args"), "acp --gemini-dir %s/start/gemini\n" % self.job)
        options = {p["configId"]: p["value"] for p in self.requests("session/set_config_option")}
        self.assertEqual(options, {"mode": "default", "thought_level": "high"})

    def test_a_session_without_a_prompt(self):
        self.agent("grok", "end_turn")
        self.assertEqual(self.worker("session", "grok"), {"ready": True})
        self.assertNotIn("session/prompt", self.read("job/stream.jsonl"))

    def test_an_adapter_starts_the_installed_cli(self):
        for peer, words in STARTED.items():
            with self.subTest(peer):
                self.cli(peer)
                outcome = self.worker("run", peer, model="openai/stub" if peer == "pi" else "")
                self.assertTrue(os.path.exists(os.path.join(self.root, peer + ".args")), "the installed CLI was not started: %s" % outcome)
                self.assertIn(words, self.read(peer + ".args"))

    def test_what_is_left_to_claude(self):
        """The adapter names tools too, and the last --tools on the line counts. acpx leaves the user's
        settings out, which the restricted mode does not read anyway and a sign-in written there needs."""
        for settings, mode, sources in (({}, "--safe-mode --restricted ", "project,local"), ({"apiKeyHelper": "x"}, "--safe-mode --", "user,project,local")):
            self.cli("claude", "--restricted")
            self.write("home/.claude/settings.json", json.dumps(settings))
            self.worker("run", "claude")
            started = self.read("claude.args").splitlines()[-1]
            self.assertTrue(started.startswith(mode), started)
            self.assertTrue(started.endswith(" --tools Read,Grep,Glob"), started)
            self.assertIn("--setting-sources=%s " % sources, started)
            self.assertNotIn("dangerously", started)   # the restricted mode does not start with it

    def test_the_users_release_age_policy_holds(self):
        """Every npm knows before=. The npm that comes with Node 22 does not know min-release-age and goes on without it."""
        self.agent("grok", "end_turn")
        known = subprocess.run(["npm", "config", "get", "min-release-age"], env=self.env, cwd=self.root, stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, universal_newlines=True, check=True, timeout=60).stdout.strip() != "undefined"
        for setting in ["before=2000-01-01"] + ["min-release-age=36500"] * known:
            with self.subTest(setting):
                self.write("home/.npmrc", setting + "\n")
                outcome = self.worker("run", "grok")
                self.assertFalse(outcome["sent"])
                self.assertIn("npm's release-age setting", outcome["reason"])


def run_range():
    """Every published release of the range, four at a time; prints one line each."""
    out = subprocess.run(["npm", "view", "acpx", "versions", "--json"], stdout=subprocess.PIPE, check=True).stdout
    key = lambda v: tuple(int(n) for n in v.split("."))
    versions = [v for v in json.loads(out) if re.fullmatch(r"\d+\.\d+\.\d+", v) and key(LOWEST) <= key(v) <= key(HIGHEST)]

    def one(version):
        with tempfile.TemporaryDirectory(prefix="acpx-cache-") as cache:   # npm locks one cache against parallel installs
            env = dict(os.environ, ACPX_CONTRACT="1", ACPX_VERSION=version, npm_config_cache=cache)
            return version, subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", HERE], cwd=HERE, env=env,
                                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    failed = 0
    with ThreadPoolExecutor(int(os.environ.get("ACPX_CONTRACT_JOBS", "4"))) as pool:
        for version, done in pool.map(one, versions):
            print("%s  %s" % ("ok  " if done.returncode == 0 else "FAIL", version), flush=True)
            if done.returncode:
                failed += 1
                print(done.stdout.decode("utf-8", "replace")[-4000:], flush=True)
    print("%d of %d releases pass" % (len(versions) - failed, len(versions)))
    return 1 if failed or not versions else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--range"]:
        sys.exit(run_range())
    unittest.main()
