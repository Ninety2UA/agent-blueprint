"""A private world for the cross-model review tests: its own HOME, TMPDIR, PATH and repository.

The stub npx records its arguments and environment, then runs what comes after "--" the way npx
does: with a folder of installed packages whose acpx is first on PATH. The stub acpx records the
same and plays a scripted or recorded stream. Nothing here reaches the network.
"""
import importlib.util
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

from gate_helpers import FIXTURES, REPO

SKILL = os.path.join(REPO, "skills", "ab-cross-model-review")
SCRIPTS = os.path.join(SKILL, "scripts")
PEER = os.path.join(SCRIPTS, "peer.py")
WORKER = os.path.join(SCRIPTS, "peer-worker.sh")
TRANSPORT = os.path.join(SCRIPTS, "acpx-transport.sh")
STREAMS = os.path.join(FIXTURES, "acpx-streams")
CLIS = ("codex", "claude", "agy", "grok", "cursor-agent", "opencode", "pi")
TOOLS = ("sh bash env cat cut date dirname basename chmod cp git grep head id jq ln ls mkdir mktemp mv ps rm sed "
         "awk sleep sort tail touch tr uname uniq wc").split()
# Written so that no literal in this file looks like a key.
KEY = "AK" + "IA" + "ABCDEFGHIJKLMNOP"
FINDING = {"title": "Total ignores the discount", "severity": "P2", "file": "src/app.py", "line": 2,
           "why_it_matters": "The customer pays the full price.", "tier": "gated_auto",
           "suggested_fix": "Subtract the discount.", "confidence": 75,
           "evidence": ["src/app.py:2 -- return price"], "pre_existing": False, "requires_verification": True}

NPX = '''#!%(python)s
import json, os, sys, time
stub = os.environ["STUB"]
def record(name):
    n = len([f for f in os.listdir(stub) if f.startswith(name + "-")])
    with open(os.path.join(stub, "%%s-%%d.json" %% (name, n)), "w") as fh:
        json.dump({"args": sys.argv[1:], "env": dict(os.environ), "cwd": os.getcwd()}, fh)
    return n
n = record("npx")
with open(os.path.join(stub, "plan.json")) as fh:
    plan = json.load(fh)
time.sleep(plan.get("npx_seconds", 0))
fails = plan.get("npx_fails", [])
if n < len(fails):
    with open(fails[n]) as fh:
        sys.stderr.write(fh.read())
    sys.exit(1)
modules = os.path.join(stub, "installed", "node_modules")
os.environ["PATH"] = os.path.join(modules, ".bin") + os.pathsep + os.environ["PATH"]
os.environ["npm_config_package"] = "acpx"
rest = sys.argv[sys.argv.index("--") + 1:]
os.execvp(rest[0], rest)
'''

# Codex as far as its settings go (measured on 0.180.0): which MCP servers it lists, and what it starts in
# a session. Settings come from the user's file, a file in the working folder when that is trusted, -c
# options, and the request that opens a session, which replaces an option of the same name. A server a
# plugin brings is not in them. An entry without a command or address makes Codex refuse them all.
CODEX = r"""#!%(python)s
import json, os, re, sys
def toml(text):
    # "key = value" lines, each value on its line: the same as JSON but for the = and the bare keys
    line = re.sub(r'("(?:[^"\\]|\\.)*")|([\w-]+)(?= *=)|=', lambda m: m[1] or (m[2] and json.dumps(m[2])) or ":", text)
    return json.loads("{%%s}" %% ",".join(line.split("\n")))
def merge(under, over):
    both = dict(under)
    for key, mine in over.items():
        both[key] = merge(both[key], mine) if isinstance(mine, dict) and isinstance(both.get(key), dict) else mine
    return both
args, options = sys.argv[1:], {}
while args[:1] == ["-c"]:
    options, args = merge(options, toml(args[1])), args[2:]
if args[:1] not in (["mcp"], ["app-server"]):
    sys.exit(0)
try:
    with open(os.path.join(os.environ["STUB"], "codex.json")) as fh:
        home = json.load(fh)
except FileNotFoundError:
    home = {}
if home.get("old"):
    sys.exit("Error: unknown setting")
user, plugins = home.get("user", {}), home.get("plugins", {})
if args[:1] == ["app-server"]:
    options.update(json.load(sys.stdin))
trusted = merge(user, options).get("projects", {}).get(os.getcwd(), {}).get("trust_level") == "trusted"
if trusted and os.path.exists(".codex/config.toml"):
    with open(".codex/config.toml") as fh:
        user = merge(user, {k: v for k, v in toml(fh.read().strip()).items() if k != "notify"})
now = merge(merge(user, options), home.get("managed", {}))
servers, features = now.get("mcp_servers", {}), now.get("features", {})
for name, server in servers.items():
    if not (server.get("command") or server.get("url")):
        sys.exit("Error: failed to load configuration\n\nCaused by:\n    invalid transport\n    in `mcp_servers.%%s`\n" %% name)
if features.get("plugins", True):
    servers = dict(plugins, **servers)
if args[0] == "mcp":
    print(json.dumps([{"name": n, "enabled": s.get("enabled", True)} for n, s in servers.items()]))
    sys.exit(0)
started = [n for n, s in servers.items() if s.get("enabled", True)]
started += [what for what in ("hooks", "apps") if home.get(what) and features.get(what, True)]
started += ["notify"] if now.get("notify") else []
print(json.dumps({"started": started, "settings": now}))
"""

ACPX = '''#!%(python)s
import json, os, subprocess, sys, time
stub = os.environ["STUB"]
with open(os.path.join(stub, "acpx.json"), "w") as fh:
    json.dump({"args": sys.argv[1:], "env": dict(os.environ), "cwd": os.getcwd()}, fh)
with open(os.path.join(stub, "plan.json")) as fh:
    plan = json.load(fh)
def say(**message):
    print(json.dumps(dict(jsonrpc="2.0", **message)), flush=True)
if plan.get("stream"):
    with open(plan["stream"]) as fh:
        sys.stdout.write(fh.read())
    sys.exit(plan.get("exit", 0))
say(id=0, method="initialize", params={"protocolVersion": 1, "clientInfo": {"name": "acpx", "version": "0.28.0"}})
say(id=0, result={"protocolVersion": 1})
say(id=1, method="session/new", params={"cwd": os.getcwd()})
if "CODEX_PATH" in os.environ:
    # As codex-acp does: one session for the review and one for its title, each with settings of its own.
    def codex(settings):
        cwd = sys.argv[sys.argv.index("--cwd") + 1]
        run = subprocess.run([os.environ["CODEX_PATH"], "app-server"], input=json.dumps(settings).encode(), cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if run.returncode:
            say(id=1, error={"code": -32603, "message": "Internal error", "data": {"details": run.stderr.decode().strip()}})
            sys.exit(1)
        return json.loads(run.stdout.decode())
    mine = json.loads(os.environ.get("CODEX_CONFIG", "{}"))
    review = codex(mine)
    off = {name: {"enabled": False} for name in review["settings"].get("mcp_servers", {})}
    title = codex(dict(mine, features={"hooks": False}, mcp_servers=off))
    with open(os.path.join(stub, "codex-sessions.json"), "w") as fh:
        json.dump([review, title], fh)
if plan.get("hang") == "sign-in":
    time.sleep(600)
time.sleep(plan.get("session_seconds", 0))
say(id=1, result={"sessionId": "s"})
if sys.argv[-2:] == ["sessions", "new"]:
    print(json.dumps({"action": "session_ensured"}))
    sys.exit(0)
with open(sys.argv[-1]) as fh:
    prompt = fh.read()
with open(os.path.join(stub, "prompt.md"), "w") as fh:
    fh.write(prompt)
say(id=2, method="session/prompt", params={"prompt": [{"type": "text", "text": prompt}]})
if plan.get("hang"):
    child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)"])
    with open(os.path.join(stub, "pids"), "w") as fh:
        fh.write("%%d %%d" %% (os.getpid(), child.pid))
    time.sleep(600)
reply = plan.get("reply", "")
for start in range(0, len(reply), 4000):
    say(method="session/update", params={"update": {"sessionUpdate": "agent_message_chunk", "content": {"type": "text", "text": reply[start:start + 4000]}}})
usage = [{"model": m, "token_count": {"totalTokens": t}} for m, t in plan.get("served", [])]
say(id=2, result={"stopReason": plan.get("stop", "end_turn"), "_meta": {"quota": {"model_usage": usage}}})
sys.exit(plan.get("exit", 0))
'''


def load_peer():
    """peer.py as a module, for its parts."""
    spec = importlib.util.spec_from_file_location("blueprint_peer", PEER)
    module = importlib.util.module_from_spec(spec)
    before, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = before
    return module


class World(unittest.TestCase):
    """One test's private folders. self.env is the whole environment its commands see."""

    clis = CLIS
    git_repo = True

    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp(prefix="cross-model-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.home, self.tmp, self.bin, self.stub, self.repo = (
            self.folder(n) for n in ("home", "tmp", "bin", "stub", "repo"))
        for tool in TOOLS:
            found = shutil.which(tool)
            if found:
                os.symlink(found, os.path.join(self.bin, tool))
        self.script("bin/node", '#!/bin/sh\necho "${STUB_NODE:-24.1.0}"\n')
        self.script("bin/npx", NPX % {"python": sys.executable})
        self.script("stub/installed/node_modules/.bin/acpx", ACPX % {"python": sys.executable})
        for package in ("@agentclientprotocol/codex-acp", "@agentclientprotocol/claude-agent-acp", "pi-acp"):
            self.write("stub/installed/node_modules/%s/package.json" % package, "{}")
        for cli in self.clis:
            self.install(cli)
        self.env = {"PATH": self.bin, "HOME": self.home, "TMPDIR": self.tmp, "STUB": self.stub, "LANG": "C.UTF-8",
                    "CLAUDECODE": "1"}
        self.plan(reply=json.dumps({"reviewed": True, "files_read": 1, "findings": [FINDING],
                                    "residual_risks": [], "testing_gaps": []}),
                  served=[["gpt-6.3-astra", 900]])
        if self.git_repo:
            self.git("init", "-q", "-b", "main")
            self.write("repo/src/app.py", "def total(price, discount):\n    return price - discount\n")
            self.write("repo/README.md", "# Shop\n")
            self.commit("first")

    # files
    def folder(self, name):
        path = os.path.join(self.root, name)
        os.makedirs(path, exist_ok=True)
        return path

    def write(self, name, text):
        path = os.path.join(self.root, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(text if isinstance(text, bytes) else text.encode())
        return path

    def script(self, name, text):
        os.chmod(self.write(name, text), 0o755)

    def read(self, name):
        with open(os.path.join(self.root, name), encoding="utf-8") as fh:
            return fh.read()

    def install(self, cli):
        if cli == "codex":
            return self.script("bin/codex", CODEX % {"python": sys.executable})
        # Claude Code's status follows a project's settings too, unless it is told to leave them out.
        self.script("bin/" + cli, '#!/bin/sh\ncase "$*" in\n'
                                  '"--safe-mode --setting-sources user auth status --json") cat "$STUB/claude-auth.json" 2>/dev/null ;;\n'
                                  '"--safe-mode --setting-sources user auth status --text") cat "$STUB/claude-auth.txt" 2>/dev/null ;;\n'
                                  '*"auth status"*) echo "API provider: the one a project names" ;;\n'
                                  '--help) cat "$STUB/help.txt" 2>/dev/null ;;\nesac\n')

    def settings(self, **mine):
        self.write("home/.agent-blueprint/config.json", json.dumps({"crossModelReview": mine}))

    def repository_settings(self, **theirs):
        self.write("repo/.agent-blueprint/config.json", json.dumps({"crossModelReview": theirs}))

    def plan(self, **plan):
        self.write("stub/plan.json", json.dumps(plan))

    # git
    def git(self, *args):
        done = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
                               "-c", "core.hooksPath=/dev/null"] + list(args),
                              cwd=self.repo, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True,
                              env=dict(os.environ, HOME=self.home, GIT_CONFIG_NOSYSTEM="1"))
        return done.stdout.decode().strip()

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)
        return self.git("rev-parse", "HEAD")

    def change(self, text="def total(price, discount):\n    return price\n"):
        self.write("repo/src/app.py", text)

    # commands
    def run_peer(self, *args, cwd=None, code=0):
        done = subprocess.run([sys.executable, PEER] + list(args), cwd=cwd or self.repo, env=self.env,
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
        out, err = done.stdout.decode(), done.stderr.decode()
        self.assertEqual(done.returncode, code, out + err)
        if code:
            return err
        self.assertEqual(out.count("\n"), 1, out + err)
        return json.loads(out)

    def prepare(self, *args, **options):
        return self.run_peer("prepare", "--run-id", "review-1", *(args or ("--uncommitted",)), **options)

    def finish(self, job):
        """send, wait and collect a prepared job."""
        sent = self.run_peer("send", "--job", job)
        if sent["status"] != "running":
            return sent
        for _ in range(4):
            if self.run_peer("wait", "--job", job)["status"] != "running":
                break
        return self.run_peer("collect", "--job", job)

    def review(self, *args):
        ready = self.prepare(*args)
        self.assertEqual(ready["status"], "ready", ready)
        return self.finish(ready["job"])

    def job_folder(self, job):
        return os.path.join(self.tmp, "agent-blueprint-peer-%d" % os.getuid(), "jobs", job)

    def assertNotRun(self, answer, *words):
        self.assertEqual(answer["status"], "not-run", answer)
        for word in words:
            self.assertIn(word, answer["reason"])
        self.assertEqual(answer["line"], "Cross-model review: not run (%s)." % answer["reason"])
        self.assertFalse(self.calls("npx"), "npx was started")

    def calls(self, name):
        names = sorted(f for f in os.listdir(self.stub) if f.startswith(name + "-") or f == name + ".json")
        return [json.loads(self.read("stub/" + n)) for n in names]

    def bash(self, text, *args, env=None):
        """Output of a Bash snippet with the transport sourced."""
        done = subprocess.run([os.path.join(self.bin, "bash"), "-c", '. "$0"; ' + text, TRANSPORT] + list(args),
                              env=dict(self.env, **(env or {})), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(done.stderr, b"")
        return done.stdout.decode()

    def mode(self, path):
        return stat.S_IMODE(os.lstat(path).st_mode)
