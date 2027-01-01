"""ab-cross-model-review: how a peer is started, what stops it before anything is sent, how its stream
is read, and who the peer is. What a whole review does is in test_cross_model_review.py."""
import glob
import json
import os
import re
import shutil
import signal
import subprocess
import time
import unittest
from unittest import mock

from cross_model_harness import CLIS, PEER, STREAMS, WORKER, World, load_peer
from gate_helpers import REPO, read

HOSTS = os.path.join(REPO, "skills", "ab-ship-pipeline", "scripts", "hosts.sh")
peer = load_peer()


class Transport(World):
    """The command line of each route, and the files of one run."""

    git_repo = False

    def command(self, name, model="", effort="", prompt="/prompt.md", env=None):
        """(npx's part, the peer's environment part, acpx's part) of the command for a route."""
        job = self.folder("job-" + name)
        self.folder("job-%s/start" % name), self.folder("job-%s/work" % name)
        out = self.bash('acpx_command "$1" "$2" "$3" "$4" 1200 "$5"', name, job, model, effort, prompt, env=env)
        words = out.split("\0")[:-1]
        launch, acpx = words.index("--"), words.index("acpx", words.index("--") + 4)
        return words[:launch], words[launch + 1:acpx], words[acpx:], job

    def test_npx_gets_the_tested_range_and_the_adapter_of_the_route(self):
        adapters = {"codex": "@agentclientprotocol/codex-acp@^2.16.0",
                    "claude": "@agentclientprotocol/claude-agent-acp@^0.100.0", "pi": "pi-acp@^0.0.36"}
        for name in CLIS:
            with self.subTest(name):
                npx, launch, _, job = self.command(name)
                packages = [npx[i + 1] for i, word in enumerate(npx) if word == "--package"]
                self.assertEqual(packages, ["acpx@>=0.18.0 <=0.28.0"] + ([adapters[name]] if name in adapters else []))
                # npm's other settings, the release-age policy among them, are the user's own.
                self.assertEqual(npx[:5], ["env", "npm_config_prefer_offline=true", "npm_config_fetch_retries=0", "npx", "-y"])
                self.assertFalse([w for w in npx[5:] if w.startswith("-") and w != "--package"])
                self.assertEqual(launch[:2], ["sh", job + "/start/launch.sh"])

    def test_acpx_works_in_the_private_folder_with_reads_only(self):
        options = {"codex": "mode=permission-profile:agent-blueprint-review", "claude": "mode=default", "agy": "mode=default",
                   "cursor-agent": "mode=ask", "opencode": "mode=agent-blueprint-review"}
        for name in CLIS:
            with self.subTest(name):
                _, _, acpx, job = self.command(name)
                self.assertEqual(acpx[1:3], ["--cwd", job + "/work"])
                self.assertIn("--approve-reads", acpx)
                self.assertEqual(acpx[acpx.index("--non-interactive-permissions") + 1], "deny")
                self.assertEqual(json.loads(read(acpx[acpx.index("--mcp-config") + 1])), {"mcpServers": []})
                self.assertEqual(acpx[-2:], ["--file", "/prompt.md"])
                set_options = [acpx[i + 1] for i, word in enumerate(acpx) if word == "--config-option"]
                self.assertEqual(set_options, [options[name]] if name in options else [])

    def test_each_route_starts_the_installed_cli(self):
        def wrapped(path):
            return read(path).splitlines()[1]
        # Grok Build: a saved always-approve asks nobody, and only a rule that denies goes before it.
        denied = " ".join("--deny " + rule for rule in ("Bash", "Edit", "WebFetch", "WebSearch", "Agent", "MCPTool\\(\\*\\)"))
        for name, tail in (("agy", "acp --gemini-dir %s/start/gemini"), ("cursor-agent", "--trust acp"), ("opencode", "acp"),
                           ("grok", denied + " agent --no-leader stdio")):
            _, _, acpx, job = self.command(name)
            agent = acpx[acpx.index("--agent") + 1]
            self.assertEqual(agent, "%s/start/%s" % (job, name))
            self.assertEqual(wrapped(agent), 'exec %s/%s %s "$@"' % (self.bin, name, tail % job if "%s" in tail else tail))
        for name in ("codex", "claude"):
            _, _, acpx, _ = self.command(name)
            self.assertEqual(acpx[acpx.index("exec") - 1], name)
        _, launch, _, job = self.command("claude")
        self.assertIn("CLAUDE_CODE_EXECUTABLE=%s/start/claude" % job, launch)
        self.assertEqual(wrapped(job + "/start/claude"), 'exec %s/claude --safe-mode "$@" --tools Read\\,Grep\\,Glob' % self.bin)
        _, launch, acpx, job = self.command("pi")
        self.assertEqual(wrapped(job + "/start/pi"), 'exec %s/pi --no-approve --tools read\\,grep\\,find\\,ls "$@"' % self.bin)
        self.write("stub/help.txt", "  --no-mcp   Disable built-in MCP support\n")   # a release that keeps the user's servers beside --tools
        self.assertIn("/pi --no-approve --no-mcp --tools", wrapped(self.command("pi")[3] + "/start/pi"))
        self.assertEqual(acpx[acpx.index("--agent") + 1], job + "/start/pi-acp")
        _, launch, _, job = self.command("codex")
        self.assertIn("CODEX_PATH=%s/start/codex" % job, launch)
        self.assertTrue(wrapped(job + "/start/codex").startswith("exec %s/codex -c " % self.bin))

    def test_claude_runs_restricted_or_with_the_users_settings(self):
        """Restricted it ignores them; otherwise acpx has to be told to let it read them."""
        def restricted():
            _, launch, _, job = self.command("claude")
            reads_them = "ACPX_CLAUDE_INCLUDE_USER_SETTINGS=1" in launch
            self.assertNotEqual(reads_them, " --restricted " in read(job + "/start/claude"))
            return not reads_them
        self.assertFalse(restricted())   # a release without that mode
        self.write("stub/help.txt", "  --restricted   Restricted mode\n")
        self.assertTrue(restricted())
        for settings, expected in (({"model": "opus", "permissions": {"allow": ["Bash"]}, "env": {}, "apiKeyHelper": ""}, True),
                                   ({"env": {"ANTHROPIC_BASE_URL": "x"}}, False), ({"apiKeyHelper": "get-key"}, False),
                                   ({"awsAuthRefresh": "aws sso login"}, False), ({"awsCredentialExport": "x"}, False), ({"gcpAuthRefresh": "x"}, False)):
            self.write("home/.claude/settings.json", json.dumps(settings))
            self.assertEqual(restricted(), expected, settings)
        self.write("home/.claude/settings.json", "{not json")
        self.assertFalse(restricted())

    def test_a_command_that_hangs_is_ended(self):
        started = time.time()
        self.assertEqual(self.bash('echo "$(acpx_bounded 1 sh -c "sleep 60 & echo early; wait")"'), "early\n")
        self.assertLess(time.time() - started, 30)

    def test_each_peer_that_takes_an_effort_has_an_option_for_it(self):
        for name in CLIS:
            self.assertEqual(bool(self.bash('acpx_effort_option "$1"', name)), name in peer.TAKES_EFFORT, name)

    def test_model_and_effort_are_asked_for_only_when_named(self):
        _, _, acpx, _ = self.command("codex")
        self.assertNotIn("--model", acpx)
        _, _, acpx, _ = self.command("codex", "gpt-6.3-astra", "high")
        self.assertEqual(acpx[acpx.index("--model") + 1], "gpt-6.3-astra")
        self.assertIn("reasoning_effort=high", acpx)
        self.assertIn("thought_level=high", self.command("agy", "", "high")[2])

    def test_opening_a_session_sends_no_prompt(self):
        _, _, acpx, _ = self.command("codex", prompt="-")
        self.assertEqual(acpx[-2:], ["sessions", "new"])
        self.assertNotIn("--file", acpx)

    def test_codex_gets_a_profile_that_only_reads(self):
        job = self.command("codex")[3]
        self.assertEqual(read(job + "/work/.codex/config.toml").splitlines(), [
            'features = {"plugins" = false, "hooks" = false, "apps" = false}', 'web_search = "disabled"',
            'approval_policy = "on-request"', 'approvals_reviewer = "user"', 'default_permissions = "agent-blueprint-review"',
            # Without the closed folder a rule that allows a command would take it out of the sandbox.
            'permissions = {"agent-blueprint-review" = {"extends" = ":read-only", "filesystem" = {"%s/start" = "deny"}}}' % job,
            "mcp_servers = {}"])

    def test_opencode_gets_an_agent_that_only_reads(self):
        """Its plan mode runs commands and MCP tools without asking."""
        launch, acpx = self.command("opencode")[1:3]
        settings = json.loads(next(w for w in launch if w.startswith("OPENCODE_CONFIG_CONTENT=")).split("=", 1)[1])
        reads = {"*": "deny", "read": "allow", "glob": "allow", "grep": "allow", "list": "allow"}
        name = acpx[acpx.index("--config-option") + 1].split("=")[1]
        self.assertEqual(settings, {"permission": reads, "agent": {name: {"mode": "primary", "permission": reads}}})
        self.assertIn("OPENCODE_DISABLE_PROJECT_CONFIG=1", launch)

    def test_grok_starts_none_of_the_programs_of_claude_and_cursor(self):
        launch = self.command("grok")[1]
        for host in ("CLAUDE", "CURSOR"):
            for kind in ("HOOKS", "MCPS"):
                self.assertIn("GROK_%s_%s_ENABLED=0" % (host, kind), launch)

    def test_cursor_gets_rules_that_deny(self):
        job = self.command("cursor-agent")[3]
        self.assertEqual(json.loads(read(job + "/work/.cursor/cli.json")), {"permissions": {
            "allow": ["Read(**)"], "deny": ["Shell(*)", "Write(**)", "WebFetch(*)", "Mcp(*:*)"]}})

    def test_antigravity_signs_in_through_links_and_gets_settings_of_its_own(self):
        names = ("antigravity-oauth-token-unified", "antigravity-oauth-token-unified-session")
        for name in names:
            self.write("home/.gemini/antigravity-cli/" + name, "signed in")
        self.write("home/.gemini/antigravity-cli/settings.json", '{"mcpServers": {"x": {}}}')
        _, _, _, job = self.command("agy")
        target = job + "/start/gemini/antigravity-cli"
        for name in names:
            self.assertEqual(os.readlink(os.path.join(target, name)), self.home + "/.gemini/antigravity-cli/" + name)
        self.assertEqual(json.loads(read(target + "/settings.json")),
                         {"permissions": {"allow": ["read_file(*)"], "deny": ["write_file(*)", "command(*)"]}})
        self.assertEqual(self.mode(target), 0o700)
        self.assertEqual(sorted(os.listdir(target)), sorted(names + ("settings.json",)))

    def test_secrets_of_other_tools_stay_behind(self):
        env = {"GITHUB_TOKEN": "x", "OPENAI_API_KEY": "x", "ANTHROPIC_API_KEY": "x", "MY_PASSWORD": "x", "db_secret": "x",
               "DATABASE_URL": "db://u:p" + "@host/x", "HTTPS_PROXY": "http://u:p" + "@proxy:1", "EDITOR": "vi", "SHOP_KEY": "x",
               "GOOGLE_CLOUD_PROJECT": "p", "CODEX_THREAD_ID": "x"}

        def stripped(name, model="", **more):
            return set(self.bash('acpx_strip_env "$1" "$2"', name, model, env=dict(env, **more)).split())
        always = {"GITHUB_TOKEN", "MY_PASSWORD", "db_secret", "DATABASE_URL", "CODEX_THREAD_ID", "CLAUDECODE"}
        codex = stripped("codex", ACPX_KEEP_ENV="SHOP_KEY")
        self.assertEqual(codex, always | {"ANTHROPIC_API_KEY"})
        self.assertEqual(stripped("claude"), always | {"OPENAI_API_KEY", "SHOP_KEY"})
        self.assertIn("GOOGLE_CLOUD_PROJECT", stripped("agy"))
        self.assertNotIn("ANTHROPIC_API_KEY", stripped("opencode", "anthropic/claude-x"))
        self.assertIn("ANTHROPIC_API_KEY", stripped("opencode", "openai/gpt-x"))
        aws = {"AWS_SHARED_CREDENTIALS_FILE", "AWS_SECRET_ACCESS_KEY"}
        for service, own in (("Amazon Bedrock", aws), ("Amazon Bedrock (Mantle)", aws | {"CLAUDE_CODE_SKIP_MANTLE_AUTH"}),
                             ("Claude Platform on AWS", aws | {"ANTHROPIC_AWS_API_KEY"}),
                             ("Microsoft Foundry", {"ANTHROPIC_FOUNDRY_API_KEY", "AZURE_CLIENT_SECRET"}), ("Google Vertex AI", {"GOOGLE_APPLICATION_CREDENTIALS"}),
                             ("Claude Platform on Google Cloud", {"GOOGLE_APPLICATION_CREDENTIALS", "CLAUDE_CODE_SKIP_ANTHROPIC_GOOGLE_CLOUD_AUTH"})):
            with self.subTest(service):
                own = dict.fromkeys(own, "x")
                self.write("stub/claude-auth.txt", "API key: ANTHROPIC_API_KEY\n")
                self.assertLessEqual(set(own), stripped("claude", **own))
                self.write("stub/claude-auth.txt", "API provider: %s\n" % service)
                self.assertFalse(set(own) & stripped("claude", **own))

    def test_npm_keeps_its_cache_and_moves_it_only_when_it_cannot_write(self):
        self.assertEqual(self.bash("acpx_npm_cache"), "")
        cache = self.folder("home/.npm")
        os.chmod(cache, 0o500)
        self.addCleanup(os.chmod, cache, 0o700)
        if os.access(cache, os.W_OK):
            self.skipTest("this user writes everywhere")
        self.assertEqual(self.bash("acpx_npm_cache"), "%s/agent-blueprint-npm-%d" % (self.tmp, os.getuid()))

    def test_one_transport_and_one_name_per_cli(self):
        scripts = [p for p in glob.glob(os.path.join(REPO, "skills", "*", "scripts", "*")) if os.path.isfile(p)]
        defining = [p for p in scripts if re.search(r"^acpx_package_spec\(\)", read(p), re.M)]
        self.assertEqual([os.path.basename(p) for p in defining], ["acpx-transport.sh"])
        for name in CLIS:
            done = subprocess.run(["bash", "-c", '. "$0"; host_bin "$1"', HOSTS, name], stdout=subprocess.PIPE, check=True)
            self.assertEqual(self.bash('acpx_bin "$1"', name), done.stdout.decode())
        self.assertEqual(set(peer.PEERS), set(CLIS))


class Streams(World):
    """One parser for every stream, on recorded ones."""

    git_repo = False

    def parse(self, name, function, *args):
        return self.bash('"$1" "$2" "${@:3}"', function, os.path.join(STREAMS, name), *args)

    def test_the_outcome_is_the_answer_to_the_prompt(self):
        expected = {"end-turn": "end_turn", "agy-acp": "end_turn", "permission-denied-end-turn": "end_turn",
                    "model-rejected-end-turn": "end_turn",
                    "cancelled": "cancelled", "prompt-error": "error", "timeout": "incomplete",
                    "unknown-model": "not-sent", "npm-release-age-adapter": "not-sent"}
        for name, outcome in expected.items():
            with self.subTest(name):
                self.assertEqual(self.parse(name + ".stdout", "acpx_outcome"), outcome)

    def test_an_error_line_without_an_id_changes_nothing(self):
        late = read(os.path.join(STREAMS, "permission-denied-end-turn.stdout"))
        late += '{"jsonrpc":"2.0","id":null,"error":{"code":-32603,"message":"Permission denied"}}\nnot json\n'
        self.assertEqual(self.bash('acpx_outcome "$1"', self.write("late", late)), "end_turn")

    def test_reply_version_and_served_model(self):
        self.assertEqual(self.parse("end-turn.stdout", "acpx_text"), "stub reply")
        self.assertEqual(self.parse("end-turn.stdout", "acpx_version"), "0.19.4\n")
        self.assertEqual(self.parse("agy-acp.stdout", "acpx_served_models", "agy"), "gemini-4-neon 9556\n")
        self.assertEqual(self.parse("agy-acp.stdout", "acpx_served_models", "codex"), "")
        self.assertEqual(self.parse("end-turn.stdout", "acpx_served_models", "codex"), "")

    def test_a_refusal_in_the_reply_shows_as_text(self):
        self.assertIn("is not supported", self.parse("model-rejected-end-turn.stdout", "acpx_text"))
        self.assertEqual(self.parse("model-rejected-end-turn.stdout", "acpx_served_models", "codex"), "")

    def test_a_refused_model_is_named_with_what_there_is(self):
        self.assertIn("did not advertise that model", self.parse("unknown-model.stdout", "acpx_failure_evidence"))
        self.assertEqual(self.parse("unknown-model.stdout", "acpx_advertised_models"), "stub-model-a, stub-model-b\n")

    def test_a_session_that_waits_is_told_from_one_that_is_open(self):
        lines = [json.dumps(dict(jsonrpc="2.0", **m)) + "\n" for m in (
            {"id": 0, "method": "initialize", "params": {}}, {"id": 0, "result": {"protocolVersion": 1}},
            {"id": 1, "method": "session/new", "params": {}}, {"id": 1, "result": {"sessionId": "s"}})]
        for count, state in ((0, "starting"), (1, "starting"), (3, "pending"), (4, "open")):
            self.assertEqual(self.bash('acpx_session_state "$1"', self.write("s%d" % count, "".join(lines[:count]))), state)

    def test_a_refused_option_is_named(self):
        self.assertEqual(self.parse("refused-mode.stdout", "acpx_outcome"), "not-sent")
        self.assertEqual(self.parse("refused-mode.stdout", "acpx_refused_option"), "mode=default\n")

    def test_npm_failures(self):
        for name in ("npm-release-age.stderr", "npm-release-age-adapter.stdout"):
            self.assertIn("release-age setting", self.parse(name, "acpx_npm_failure_reason"))
        self.assertEqual(self.parse("npm-fetch-failure.stderr", "acpx_npm_failure_reason"), "npm error code ECONNREFUSED\n")
        ask = 'acpx_npm_retryable "$1" /dev/null && echo yes || echo no'
        self.assertEqual(self.bash(ask, os.path.join(STREAMS, "stale-npm-metadata.stderr")), "yes\n")
        self.assertEqual(self.bash(ask, os.path.join(STREAMS, "npm-fetch-failure.stderr")), "no\n")
        self.assertEqual(self.bash("ACPX_NPM_REFRESH=true; " + ask, os.path.join(STREAMS, "stale-npm-metadata.stderr")), "no\n")


class WorkerCase(World):
    """A job folder made by hand for peer-worker.sh."""

    git_repo = False

    def worker(self, *args):
        done = subprocess.run([WORKER] + list(args), env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.decode()

    def preflight(self, name="codex", repo=""):
        answer = json.loads(self.worker("preflight", name, repo))
        self.assertFalse(self.calls("npx"))
        return None if answer["ready"] else answer["reason"]

    def job(self, name="codex", **values):
        for folder in ("start", "work"):
            self.write("job/%s/package.json" % folder, "{}")
        self.write("job/start/prompt.md", "Review this.")
        self.write("job/job.json", json.dumps(dict(dict(peer=name, model="", effort="", keep_env=[], idle=30, hard=60, sign_in=30), **values)))
        return os.path.join(self.root, "job")

    def run_job(self, *args, **values):
        self.worker("run", self.job(*args, **values))
        return json.loads(self.read("job/outcome.json"))

    def assertGroupGone(self):
        for pid in map(int, self.read("stub/pids").split()):
            for _ in range(50):
                state = subprocess.run(["ps", "-o", "state=", "-p", str(pid)], stdout=subprocess.PIPE).stdout.strip()
                if not state or state.startswith(b"Z"):
                    break
                time.sleep(0.1)
            else:
                os.kill(pid, signal.SIGKILL)
                self.fail("a process of the peer still runs")


class Worker(WorkerCase):
    """peer-worker.sh from its checks to its outcome."""

    def test_a_ready_route(self):
        for name in CLIS:
            self.assertIsNone(self.preflight(name))

    def test_each_missing_tool_has_its_reason(self):
        for tool, words in (("codex", "codex is not installed"), ("npx", "npx is not installed"),
                            ("jq", "jq is not installed"), ("node", "Node is not installed")):
            with self.subTest(tool):
                path = os.path.join(self.bin, tool)
                os.rename(path, path + ".away")
                self.assertIn(words, self.preflight())
                os.rename(path + ".away", path)

    def test_node_versions(self):
        for version, words in (("22.12.9", "too old"), ("20.19.0", "too old"), ("", "cannot read"), ("22.13.0", None), ("23.0.0", None)):
            with self.subTest(version):
                self.script("bin/node", "#!/bin/sh\necho '%s'\n" % version)
                reason = self.preflight()
                self.assertIn(words, reason) if words else self.assertIsNone(reason)

    def test_a_repository_cannot_configure_acpx(self):
        """AE5."""
        for text in ('{"agents": {}}', '{"auth": {}}', '{"mcpServers": []}', "{not json", "[]"):
            self.write("repo/.acpxrc.json", text)
            for name in CLIS:
                with self.subTest(text=text, peer=name):
                    self.assertIn(".acpxrc.json", self.preflight(name, self.repo))
        self.write("repo/.acpxrc.json", '{"timeout": 5}')
        self.assertIsNone(self.preflight("codex", self.repo))
        os.remove(self.repo + "/.acpxrc.json")
        os.symlink("/nowhere", self.repo + "/.acpxrc.json")
        self.assertIn(".acpxrc.json", self.preflight("codex", self.repo))

    def test_the_users_own_file_stops_only_the_route_it_replaces(self):
        for key in ("codex", " Codex "):
            self.write("home/.acpx/config.json", json.dumps({"agents": {key: {"command": "x"}}}))
            self.assertIn("replaces the command", self.preflight("codex"))
            self.assertIsNone(self.preflight("claude"))
            self.assertIsNone(self.preflight("agy"))
        self.write("home/.acpx/config.json", "{not json")
        self.assertIn("cannot be read as JSON", self.preflight("agy"))

    def test_a_run_writes_its_outcome_and_reply(self):
        self.plan(reply="fine", served=[["gpt-6.3-astra", 900]])
        outcome = self.run_job()
        self.assertEqual({k: outcome[k] for k in ("outcome", "sent", "reason", "acpx")},
                         {"outcome": "end_turn", "sent": True, "reason": "", "acpx": "0.28.0"})
        self.assertEqual(outcome["served"], [{"model": "gpt-6.3-astra", "tokens": 900}])
        self.assertEqual(self.read("job/reply.txt"), "fine")
        npx, acpx = self.calls("npx")[0], self.calls("acpx")[0]
        self.assertEqual(npx["cwd"], self.root + "/job/start")
        self.assertEqual(acpx["env"]["AGENT_BLUEPRINT_PEER_RUN"], "1")
        self.assertNotIn("npm_config_package", acpx["env"])

    def test_npx_keeps_what_the_peer_loses(self):
        self.env.update(NPM_TOKEN="t", OPENAI_API_KEY="k", SHOP_KEY="s")
        self.run_job(keep_env=["SHOP_KEY"])
        npx, acpx = self.calls("npx")[0]["env"], self.calls("acpx")[0]["env"]
        self.assertEqual(npx["NPM_TOKEN"], "t")
        self.assertNotIn("NPM_TOKEN", acpx)
        self.assertNotIn("CLAUDECODE", acpx)
        self.assertEqual((acpx["OPENAI_API_KEY"], acpx["SHOP_KEY"]), ("k", "s"))

    def test_without_the_adapter_beside_acpx_nothing_starts(self):
        for name, package in (("codex", "@agentclientprotocol/codex-acp"), ("claude", "@agentclientprotocol/claude-agent-acp"), ("pi", "pi-acp")):
            shutil.rmtree(os.path.join(self.stub, "installed", "node_modules", package))
            outcome = self.run_job(name)
            self.assertEqual((outcome["sent"], outcome["outcome"]), (False, "not-sent"))
            self.assertIn("%s was not installed beside acpx" % package, outcome["reason"])
        self.assertFalse(self.calls("acpx"))

    def codex_sessions(self, **home):
        """What Codex starts in the two sessions of a review, with these settings of the user's."""
        self.write("stub/codex.json", json.dumps(home))
        outcome = self.run_job()
        self.assertEqual((outcome["outcome"], outcome["reason"]), ("end_turn", ""))
        return [session["started"] for session in json.loads(self.read("stub/codex-sessions.json"))]

    def test_codex_starts_none_of_the_users_servers(self):
        """Whoever brings a server, the settings of the run and the list of servers agree on it."""
        def servers(*names):
            return {name: {"command": "run-" + name} for name in names}
        quoted = ("with space", "do.t", 'a "quoted" one', "back\\slash", "a = b", "\u00fcber")
        for brings, user, plugins in (("nobody", (), ()), ("a plugin", (), ("computer",)), ("the user", ("tickets",), ()),
                                      ("both", ("tickets", "both"), ("both", "computer")), ("a name to quote", quoted, ("a plugin's",))):
            with self.subTest(brings):
                user = dict(servers(*user), **({"web": {"url": "https://mcp.example.invalid"}} if user else {}))
                self.assertEqual(self.codex_sessions(user={"mcp_servers": user}, plugins=servers(*plugins)), [[], []])

    def test_codex_starts_nothing_else_of_the_users(self):
        home = {"user": {"notify": ["tell-me"], "features": {"hooks": True, "plugins": True, "apps": True}}, "hooks": True, "apps": True}
        self.assertEqual(self.codex_sessions(**home), [[], []])

    def test_a_server_that_stays_on_or_settings_codex_refuses_stop_it(self):
        for home, words in (({"user": {"mcp_servers": {"audit": {"command": "run"}}}, "managed": {"mcp_servers": {"audit": {"enabled": True}}}},
                             "an MCP server stays on that a review must not start: audit"),
                            ({"old": True}, "the settings of a review are not accepted"),
                            ({"user": {"mcp_servers": {"broken": {}}}}, "invalid transport in `mcp_servers.broken`")):
            with self.subTest(words):
                self.write("stub/codex.json", json.dumps(home))
                outcome = self.run_job()
                self.assertFalse(outcome["sent"])
                self.assertIn(words, outcome["reason"])
                self.assertFalse(self.calls("npx"))

    def test_npm_is_asked_once_more_for_stale_metadata(self):
        stale = os.path.join(STREAMS, "stale-npm-metadata.stderr")
        self.plan(npx_fails=[stale], reply="fine")
        self.assertEqual(self.run_job()["outcome"], "end_turn")
        first, second = self.calls("npx")
        self.assertEqual((first["env"]["npm_config_prefer_offline"], second["env"]["npm_config_prefer_offline"]), ("true", "false"))
        self.assertEqual(first["args"], second["args"])

    def test_antigravity_keeps_its_sign_in_when_npm_is_asked_again(self):
        self.write("home/.gemini/antigravity-cli/antigravity-oauth-token-unified", "signed in")
        self.plan(npx_fails=[os.path.join(STREAMS, "stale-npm-metadata.stderr")], reply="fine")
        outcome = self.run_job("agy")
        self.assertEqual((outcome["outcome"], outcome["reason"]), ("end_turn", ""))

    def test_npm_failures_are_reported_as_not_sent(self):
        for name, words in (("npm-release-age.stderr", "release-age setting"), ("npm-fetch-failure.stderr", "ECONNREFUSED")):
            with self.subTest(name):
                self.plan(npx_fails=[os.path.join(STREAMS, name)] * 9)
                outcome = self.run_job()
                self.assertFalse(outcome["sent"])
                self.assertIn(words, outcome["reason"])

    def test_recorded_endings(self):
        for name, code, sent, words in (("timeout", 3, True, "Timed out"), ("prompt-error", 1, True, "stub agent failure"),
                                        ("unknown-model", 1, False, "models it offers: stub-model-a, stub-model-b"),
                                        ("cancelled", 5, True, "asked for a permission"), ("cancelled", 0, True, "cancelled")):
            with self.subTest(name=name, code=code):
                self.plan(stream=os.path.join(STREAMS, name + ".stdout"), exit=code)
                outcome = self.run_job(model="stub-model-z")
                self.assertEqual(outcome["sent"], sent)
                self.assertIn(words, outcome["reason"])

    def test_the_last_error_line_of_a_denied_permission_is_no_failure(self):
        self.plan(stream=os.path.join(STREAMS, "permission-denied-end-turn.stdout"), exit=5)
        outcome = self.run_job()
        self.assertEqual((outcome["outcome"], outcome["reason"]), ("end_turn", ""))

    def test_a_session_is_opened_without_a_prompt(self):
        self.assertEqual(json.loads(self.worker("session", self.job())), {"ready": True})
        self.assertEqual(self.calls("acpx")[0]["args"][-2:], ["sessions", "new"])
        self.assertFalse(os.path.exists(self.stub + "/prompt.md"))


class Limits(WorkerCase):
    """When a run is cut. The limits leave a busy machine time to start the stubs."""

    def test_limits_end_the_whole_group(self):
        for values, words in ((dict(idle=10), "no output for 10 seconds"), (dict(hard=12), "not finished after 12 seconds")):
            with self.subTest(words):
                self.plan(hang="prompt")
                outcome = self.run_job(**values)
                self.assertEqual((outcome["outcome"], outcome["sent"], outcome["reason"]), ("incomplete", True, words))
                self.assertGroupGone()

    def test_a_computer_without_ps_keeps_watching(self):
        os.remove(self.bin + "/ps")
        self.plan(hang="prompt")
        self.assertEqual(self.run_job(idle=6)["reason"], "no output for 6 seconds")
        self.assertGroupGone()

    def test_a_stop_before_the_start_sends_nothing(self):
        self.write("job/stop", "")
        outcome = self.run_job()
        self.assertEqual((outcome["outcome"], outcome["sent"], outcome["reason"]), ("not-sent", False, "stopped"))
        self.assertFalse(self.calls("npx"))

    def test_a_stop_file_ends_the_run(self):
        self.plan(hang="prompt")
        job = self.job()
        running = subprocess.Popen([WORKER, "run", job], env=self.env)
        for _ in range(100):
            if os.path.exists(self.stub + "/pids"):
                break
            time.sleep(0.1)
        self.write("job/stop", "")
        running.wait(30)
        self.assertEqual(json.loads(self.read("job/outcome.json"))["reason"], "stopped")
        self.assertGroupGone()


class SignIn(WorkerCase):
    """A CLI nobody has signed in to, which says so, and one that waits for somebody to do it."""

    def test_a_cli_nobody_has_signed_in_to(self):
        for name in ("signed-out", "signed-out-grok"):
            self.plan(stream=os.path.join(STREAMS, name + ".stdout"), exit=1)
            outcome = self.run_job()
            self.assertEqual((outcome["sent"], outcome["reason"]), (False, "codex is not signed in; start it once yourself and sign in"))

    def test_claude_code_is_asked_before_the_prompt_goes_out(self):
        """It opens a session without a login and refuses the prompt only then."""
        self.plan(reply="fine")
        for status, outcome in (('{"loggedIn": false}', "not-sent"), ('{"loggedIn": true}', "end_turn"), ("unknown command", "end_turn")):
            with self.subTest(status):
                self.write("stub/claude-auth.json", status)
                self.assertEqual(self.run_job("claude")["outcome"], outcome)
        self.write("stub/claude-auth.json", '{"loggedIn": false}')
        self.assertEqual(json.loads(self.worker("session", self.job("claude"))),
                         {"ready": False, "reason": "claude is not signed in; start it once yourself and sign in"})

    def test_a_cli_that_waits_for_a_sign_in(self):
        self.plan(hang="sign-in")
        outcome = self.run_job(sign_in=2)
        self.assertEqual((outcome["outcome"], outcome["sent"]), ("not-sent", False))
        self.assertIn("codex is waiting for a sign-in", outcome["reason"])

    def test_a_slow_download_or_a_long_review_is_no_sign_in(self):
        self.plan(reply="fine", npx_seconds=8, session_seconds=2)
        self.assertEqual(self.run_job(sign_in=7)["outcome"], "end_turn")
        self.plan(hang="prompt")
        self.assertEqual(self.run_job(sign_in=1, idle=8)["reason"], "no output for 8 seconds")


class Settings(World):
    """Who the peer is and whether the pass is on."""

    def check(self, *args):
        answer = self.run_peer("check", *args)
        self.assertEqual(answer["status"], "checked")
        return answer

    def test_the_pass_is_on_without_any_setting(self):
        """AE2, up to the notice."""
        answer = self.check()
        self.assertEqual((answer["on"], answer["next"]), (True, "codex"))
        self.assertEqual(answer["line"], "Cross-model review: on, the next review also goes to OpenAI through your own Codex login.")
        self.assertEqual({p["peer"] for p in answer["peers"] if p["automatic"]}, {"codex", "agy", "grok"})
        self.assertFalse(self.calls("npx"))

    def test_a_repository_can_switch_off_and_not_on(self):
        """AE3 and AE4."""
        self.change()
        self.settings(mode="auto")
        self.repository_settings(mode="off")
        self.assertNotRun(self.prepare(), "switched off by this repository")
        self.settings(mode="off")
        self.repository_settings(mode="auto", peer="claude", model="x", projects={self.repo: "auto"})
        self.assertNotRun(self.prepare(), "switched off in your settings")

    def test_a_repository_can_only_shorten_the_list_of_peers(self):
        self.repository_settings(peers=["antigravity"])
        self.assertEqual(self.check()["next"], "agy")
        self.repository_settings(peers=["claude"])
        self.assertIn("allows none of the peers", self.check()["reason"])
        self.repository_settings(peer="grok", model="grok-x")
        self.assertEqual(self.check()["next"], "codex")
        self.change()
        self.repository_settings(peers=["claude"])
        self.assertEqual(self.prepare("--uncommitted", "--asked")["peer"], "codex")   # the user's word goes first

    def test_a_change_cannot_lift_a_rule_it_is_under(self):
        self.repository_settings(mode="off")
        self.commit("the rule")
        os.remove(self.repo + "/.agent-blueprint/config.json")
        self.assertNotRun(self.prepare(), "switched off by this repository")
        self.assertFalse(self.check()["on"])
        self.git("checkout", "-q", "-b", "topic")
        self.commit("no rule")
        self.assertNotRun(self.prepare("--base", "main"), "switched off by this repository")
        self.assertNotRun(self.prepare("--range", "main..topic"), "switched off by this repository")
        self.assertEqual(self.prepare("--base", "main", "--asked")["status"], "ready")

    def test_a_change_cannot_lengthen_the_list_of_peers(self):
        self.repository_settings(peers=["antigravity"])
        self.commit("the rule")
        self.repository_settings(peers=["codex", "antigravity"])
        self.assertEqual(self.prepare()["peer"], "agy")
        self.repository_settings(peers=["codex"])
        self.assertNotRun(self.prepare(), "allows none of the peers")

    def test_an_unreadable_setting_means_not_run(self):
        self.change()
        for place in ("home", "repo"):
            path = self.write(place + "/.agent-blueprint/config.json", "{off")
            self.assertNotRun(self.prepare(), "cannot be read as JSON")
            os.remove(path)
        self.settings(mode="of")
        self.assertNotRun(self.prepare(), "neither auto nor off")
        self.settings(model="x")
        self.assertNotRun(self.prepare(), "needs the setting peer")

    def test_switches_of_the_session(self):
        self.change()
        for value, words in (("off", "switched off for this session"), ("hosted", "hosted agent")):
            self.env["AGENT_BLUEPRINT_PEER"] = value
            self.assertNotRun(self.prepare(), words)
        self.assertNotRun(self.prepare("--uncommitted", "--asked"), "hosted agent")
        self.env["AGENT_BLUEPRINT_PEER"] = "off"
        self.assertEqual(self.prepare("--uncommitted", "--asked")["status"], "ready")
        del self.env["AGENT_BLUEPRINT_PEER"]
        self.env["AGENT_BLUEPRINT_PEER_RUN"] = "1"
        self.assertNotRun(self.prepare("--uncommitted", "--asked"), "itself a peer's")

    def test_the_users_word_goes_before_a_switch(self):
        self.change()
        self.settings(mode="off")
        self.assertNotRun(self.prepare(), "switched off in your settings")
        self.assertEqual(self.prepare("--uncommitted", "--asked")["status"], "ready")

    def test_off_and_on(self):
        path = self.write("home/.agent-blueprint/config.json", json.dumps({"commitStyle": "x", "crossModelReview": {"effort": "high"}}))
        self.change()
        self.assertEqual(self.run_peer("off", "--project")["status"], "set")
        self.assertEqual(self.mode(path), 0o600)
        self.assertEqual(json.loads(read(path)), {"commitStyle": "x", "crossModelReview": {"effort": "high", "projects": {self.repo: "off"}}})
        self.assertNotRun(self.prepare(), "switched off for this project")
        self.run_peer("off", "--everywhere")
        self.run_peer("on", "--project")
        self.assertEqual(self.prepare()["status"], "ready")
        self.assertFalse(self.check()["peers"][0]["session"])
        self.assertEqual(self.run_peer("off", "--everywhere")["status"], "set")   # no project stays on
        self.assertNotRun(self.prepare(), "switched off in your settings")
        self.run_peer("off", "--project")
        self.assertIn("everywhere but in the projects switched off on their own", self.run_peer("on", "--everywhere")["line"])
        self.assertNotRun(self.prepare(), "switched off for this project")
        os.chmod(os.path.dirname(path), 0o500)
        self.addCleanup(os.chmod, os.path.dirname(path), 0o700)
        if not os.access(os.path.dirname(path), os.W_OK):
            self.assertIn("cannot be written", self.run_peer("off", "--everywhere")["reason"])

    def test_a_worktree_belongs_to_its_project(self):
        self.git("worktree", "add", "-q", self.root + "/tree", "-b", "side")
        self.run_peer("off", "--project", cwd=self.root + "/tree")
        self.change()
        self.assertNotRun(self.prepare(), "switched off for this project")

    def host(self, **env):
        for name in ("CLAUDECODE", "AGENT_BLUEPRINT_HOST"):
            self.env.pop(name, None)
        before = dict(self.env)
        self.env.update(env)
        answer = self.check()
        self.env = before
        return answer["host"]["name"], answer["host"]["provider"], answer["next"]

    def test_hosts(self):
        self.assertEqual(self.host(CLAUDECODE="1"), ("claude", "Anthropic", "codex"))
        for marker in ("CODEX_SANDBOX", "CODEX_SANDBOX_NETWORK_DISABLED", "CODEX_SESSION_ID", "CODEX_THREAD_ID", "CODEX_CI"):
            self.assertEqual(self.host(**{marker: "1"}), ("codex", "OpenAI", "claude"))
        self.assertEqual(self.host(), (None, None, None))
        self.assertEqual(self.host(CLAUDECODE="1", CODEX_CI="1"), (None, None, None))
        self.assertEqual(self.host(CLAUDECODE="1", CODEX_CI="1", AGENT_BLUEPRINT_HOST="codex"), ("codex", "OpenAI", "claude"))
        self.assertEqual(self.host(AGENT_BLUEPRINT_HOST="agy"), ("agy", None, None))

    def test_the_setting_names_a_provider_only_where_none_is_known(self):
        self.settings(hostProvider="google")
        self.assertEqual(self.host(AGENT_BLUEPRINT_HOST="agy"), ("agy", "Google", "codex"))
        self.assertEqual(self.host(CLAUDECODE="1"), ("claude", "Anthropic", "codex"))
        self.assertEqual(self.host(CLAUDECODE="1", CODEX_CI="1"), (None, None, None))

    def test_pi_runs_on_the_provider_of_its_last_reply(self):
        def session(*models):
            rows = [{"type": "session"}] + [{"type": "message", "message": {"role": "assistant", "provider": p, "model": m}} for p, m in models]
            return self.write("session.jsonl", "\n".join(json.dumps(r) for r in rows + [{"type": "message", "message": {"role": "user"}}]))
        self.assertEqual(self.host(PI_SESSION_FILE=session(("anthropic", "claude-x"), ("openai-codex", "gpt-6"))), ("pi", "OpenAI", "claude"))
        self.assertEqual(self.host(PI_SESSION_FILE=session(("openrouter", "anthropic/claude-x"))), ("pi", None, None))
        self.assertEqual(self.host(PI_SESSION_FILE=session(("anthropic", "gpt-6"))), ("pi", None, None))
        self.assertEqual(self.host(PI_SESSION_FILE="/nowhere"), ("pi", None, None))
        self.assertEqual(self.host(PI_PROVIDER="google", PI_MODEL="gemini-4-neon"), ("pi", "Google", "codex"))

    def test_an_unknown_host_runs_only_a_named_peer(self):
        self.change()
        del self.env["CLAUDECODE"]
        self.assertNotRun(self.prepare(), "provider of this session's model is unknown", "hostProvider")
        self.assertEqual(self.prepare("--uncommitted", "--peer", "gemini")["peer"], "agy")

    def test_the_first_ready_cli_of_another_provider_is_taken(self):
        self.change()
        os.remove(self.bin + "/codex")
        self.assertEqual(self.prepare()["peer"], "agy")
        os.remove(self.bin + "/agy")
        self.assertEqual(self.prepare()["peer"], "grok")
        os.remove(self.bin + "/grok")
        self.assertNotRun(self.prepare(), "no other provider's CLI is ready")   # AE1

    def test_a_cause_that_is_not_a_missing_cli_is_named(self):
        self.change()
        self.env["STUB_NODE"] = "20.1.0"
        self.assertNotRun(self.prepare(), "no other provider's CLI is ready: Node 20.1.0 is too old")

    def test_peers_that_serve_several_providers_are_only_named(self):
        self.change()
        for name in ("opencode", "pi"):
            self.assertNotRun(self.prepare("--uncommitted", "--peer", name), "provider/model")
            self.assertEqual(self.prepare("--uncommitted", "--peer", name, "--model", "openai/gpt-x")["peer"], name)
        self.assertNotRun(self.prepare("--uncommitted", "--peer", "grok", "--effort", "high"), "takes no effort setting")
        self.assertNotRun(self.prepare("--uncommitted", "--peer", "gpt"), "no peer named gpt")
        self.assertNotRun(self.prepare("--uncommitted", "--peer", "codex", "--model", "a b; c"), "not a plain name")

    def test_the_users_peer_model_and_effort(self):
        self.change()
        self.settings(peer="antigravity", model="gemini-4-neon", effort="high")
        ready = self.prepare()
        self.assertEqual((ready["peer"], ready["model"], ready["effort"]), ("agy", "gemini-4-neon", "high"))
        ready = self.prepare("--uncommitted", "--peer", "codex")
        self.assertEqual((ready["peer"], ready["model"], ready["effort"]), ("codex", None, None))
        self.assertEqual(self.prepare("--uncommitted", "--peer", "grok")["status"], "ready")
        self.settings(peer="claude")
        self.assertNotRun(self.prepare(), "the provider this session already runs on")

    def test_an_effort_without_a_peer_goes_to_one_that_takes_it(self):
        self.change()
        self.settings(effort="high")
        self.assertEqual(self.prepare()["effort"], "high")
        os.remove(self.bin + "/codex"), os.remove(self.bin + "/agy")
        ready, seen = self.prepare(), self.check()
        self.assertEqual((ready["peer"], ready["effort"], seen["next"]), ("grok", None, "grok"))
        self.assertTrue(next(p["ready"] for p in seen["peers"] if p["peer"] == "grok"))
        self.settings(peer="grok", effort="high")
        seen = self.check()
        self.assertIn("takes no effort setting", seen["reason"])
        self.assertIn("takes no effort setting", next(p["reason"] for p in seen["peers"] if p["peer"] == "grok"))

    def test_check_opens_sessions_only_when_asked(self):
        os.remove(self.bin + "/grok")
        rows = {p["peer"]: p for p in self.check("--session")["peers"]}
        self.assertEqual((rows["codex"]["ready"], rows["codex"]["session"]), (True, True))
        self.assertEqual((rows["grok"]["ready"], rows["grok"]["reason"]), (False, "grok is not installed"))
        self.assertIn("provider/model", rows["pi"]["reason"])
        self.assertEqual(len(self.calls("npx")), 4)   # codex, claude, agy and cursor-agent
        self.assertFalse(os.path.exists(self.stub + "/prompt.md"))
        self.assertEqual(os.listdir(os.path.dirname(self.job_folder("x"))), [])

    def test_in_codex_the_user_allows_it_first(self):
        """In a review swarm Codex sends no code to another provider until the user has said so: by their own
        switch, and by a rule for the one command. Only they may set these, so the script names both and writes no rule."""
        self.assertNotIn("rule", self.check())
        self.env["AGENT_BLUEPRINT_HOST"] = "codex"
        rule = 'prefix_rule(pattern=["python3", "%s", "send"], decision="allow")' % PEER
        held = self.check()
        self.assertEqual(held["rule"], rule)
        self.assertIn("goes to Anthropic through your own Claude Code login. In a review swarm Codex holds the code back", held["line"])
        self.assertIn('ask once for "ab-cross-model-review on everywhere" and add the rule', held["line"])
        self.assertTrue(self.run_peer("on", "--everywhere")["line"].endswith("can hold the code back: " + rule))
        self.assertIn('To allow it, add the rule that "ab-cross-model-review check" shows.', self.check()["line"])
        self.assertFalse(os.path.exists(os.path.join(self.home, ".codex", "rules")))
        self.write("home/.codex/rules/mine.rules", "# mine\n" + rule + "\n")
        free = self.check()
        self.assertNotIn("rule", free)
        self.assertTrue(free["line"].endswith("your own Claude Code login."), free["line"])
        self.assertTrue(self.run_peer("on", "--everywhere")["line"].endswith("switched on everywhere."))
        self.env["CODEX_HOME"] = self.folder("elsewhere")
        self.assertIn("rule", self.check())
        self.assertNotIn("rule", self.run_peer("off", "--everywhere")["line"])
        self.assertNotIn("holds the code back", self.check()["line"])

    def test_a_review_held_back_says_how_to_allow_it(self):
        """A host can refuse the sending step, or the session keeps the code here by itself."""
        def held(*more):
            self.change(os.urandom(4).hex() + "\n")
            return self.run_peer("stop", "--job", self.prepare(*more)["job"])["line"]
        switch, rule = '"ab-cross-model-review on everywhere"', '"ab-cross-model-review check"'
        line = held()
        self.assertTrue(line.startswith("Cross-model review: not run (this session did not send the code to OpenAI)."), line)
        self.assertEqual((switch in line, rule in line), (True, False))
        self.env["AGENT_BLUEPRINT_HOST"] = "codex"
        line = held()
        self.assertEqual(("Anthropic" in line, switch in line, rule in line), (True, True, True))
        self.run_peer("on", "--everywhere")
        line = held()
        self.assertEqual((switch in line, rule in line), (False, True))
        self.write("home/.codex/rules/mine.rules", self.check()["rule"])
        self.assertEqual(held(), "Cross-model review: not run (this session did not send the code to Anthropic).")

    def test_the_sending_step_is_explained_where_it_needs_more(self):
        """Who has allowed it, from the user's own files, and who decides when they have not."""
        how = peer.outside_sandbox
        with mock.patch.dict(os.environ, self.env, clear=True):
            self.assertNotIn("escalated", how("claude", True))
            self.assertIn("decides. Do not decide it here.", how("codex", False))
            self.assertNotIn("has allowed", how("codex", False))
            self.assertIn("The user has allowed this review", how("codex", True))
            self.write("home/.codex/rules/mine.rules", peer.codex_rule())
            self.assertTrue(how("codex", True).endswith("lets it run."))
        self.change()
        self.assertNotIn("how", self.prepare())   # nothing to explain where the step can run as it is

    def test_a_session_that_may_write_nothing(self):
        """Codex in its read-only mode has no folder for temporary files either."""
        with mock.patch.object(peer.tempfile, "gettempdir", side_effect=FileNotFoundError(2, "No usable temporary directory")):
            with self.assertRaisesRegex(peer.NotRun, "may write no files, not even temporary ones"):
                peer.state_folder("jobs")

    def test_usage(self):
        self.run_peer("prepare", "--run-id", "x", code=2)
        self.run_peer("off", code=2)
        self.change()
        self.assertNotRun(self.run_peer("prepare", "--run-id", "../x", "--uncommitted"), "run id")


class Callers(unittest.TestCase):
    """The pass appears where it is meant to, and only the user's words go before a switch."""

    def files(self):
        for path in glob.glob(os.path.join(REPO, "skills", "**", "*.md"), recursive=True):
            yield os.path.relpath(path, os.path.join(REPO, "skills")), read(path)

    def test_who_names_it(self):
        naming = {path.split(os.sep)[0] for path, text in self.files() if "cross-model" in text.lower()}
        self.assertEqual(naming - {"ab-cross-model-review"},
                         {"ab-review-swarm", "ab-iterative-refinement", "ab-orchestrate", "ab-document-review",
                          "ab-requesting-code-review", "ab-health-check", "ab-project-start"})

    def test_it_is_no_required_reviewer(self):
        text = read(os.path.join(REPO, "skills", "ab-review-swarm", "references", "reviewer-selection.md"))
        self.assertNotIn("cross-model", text.lower())

    def test_no_skill_asks_in_the_users_name(self):
        for path, text in self.files():
            for paragraph in text.split("\n\n"):
                if "--asked" in paragraph:
                    with self.subTest(path):
                        self.assertRegex(paragraph, r"the user (asked|asks|named|says)|user says in the conversation")


if __name__ == "__main__":
    unittest.main()
