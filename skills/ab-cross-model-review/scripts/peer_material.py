"""peer_material.py: what may leave the machine for a cross-model review. peer.py imports it.

It reads the change, looks for secrets, applies the rules that close files to agents and copies the
project for the peer. Nothing here sends anything. Standard library only.
"""
import bisect
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SCANNER = os.path.join(HERE, "scan-secrets.sh")

MAX_DIFF_BYTES = 64 * 1024 * 1024
MAX_FILE_BYTES = 5 * 1024 * 1024
MAX_COPY_FILES = 100000
MAX_COPY_BYTES = 2 * 1024 ** 3
MAX_EXCLUDED_BYTES = 100 * 1024

# Files that tell an agent what to do, or set one up: the peer works by its brief alone.
INSTRUCTION_FILES = {"agents.md", "agents.override.md", "claude.md", "claude.local.md", "gemini.md", "grok.md",
                     "hermes.md", "copilot-instructions.md", "opencode.json", "opencode.jsonc", "mcp.json"}
ENV_FILE = re.compile(r"\.env(?:\.(?!(?:example|sample|template|dist)$).*)?$", re.I)
KEY_FILE = re.compile(r".*\.(?:pem|key|p12|pfx|jks|keystore|kdbx|tfstate|tfvars)|id_(?:rsa|dsa|ecdsa|ed25519)"
                      r"|credentials\.json|service[-_]account.*\.json", re.I)
ASSIGNMENT = "secret assignment"   # the scanner's name for its generic rule, NAME=value
# A value that only names where a secret comes from: an environment reference, or a call.
ENV_REFERENCE = re.compile(r"(?:process\.env|import\.meta\.env|os\.environ|env)\.[A-Za-z_]\w*")
IDENTIFIER = re.compile(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*")
VALUE = "[A-Za-z0-9_/+.=-]{20,}"   # how that rule ends: what it takes for a value, after the name and the sign
# A quote that opens a text, or a sign that gives a name a value. An apostrophe in a word opens nothing.
TOKEN = re.compile(r"""(?<!\w)[bfruBFRU]{0,2}["'`]|["`]|(?<![=!<>:])(?::(?!:)|=(?!=))""")
UP_TO = {quote: re.compile(r"(?:\\[\s\S]|[^%s\\])*(?=%s)" % (quote, quote)) for quote in "\"'`"}   # the quote that closes it
# What stands before a token when a new name begins, when a call gets its first argument and when a
# list is read at a place. A space alone begins a name only in front of name=value, since the sign in
# `name: type = value` gives the first name its value. A name that says which part of the value follows,
# and a type, begin nothing. An operator written as a word calls nothing.
NEW_NAME = re.compile(r"""(?:^[+ -]?\s*|[,{(;]\s*|\s(?=\S+$))["'`:]?[\w.$-]+["'`]?\??\s*$""")
PART = re.compile(r"""(?:default|fallback|value)\w*["'`]?\??\s*$|:\s*[\w.$]+$""", re.I)
NEW_TEXT = re.compile(r"(?:^[+ -]?|[,{(;])\s*$")
CALL = re.compile(r"(?<![\w$])(?!(?:and|await|elif|else|if|in|is|not|or|return|yield)\s*\()[\w$]+\s*\(\s*$|[)\]]\s*\(\s*$")
INDEX = re.compile(r"[\w$)\]]\[\s*$")
ENTRY = re.compile(r"""(?:["'`]|(?<![\w:]):\w+)\s*$""")   # before => it is the key of an entry, and no parameter
NEAR = 120   # as much of a line as is read before a token
CONTROL = re.compile("\x1b\\[[0-?]*[ -/]*[@-~]|[\x00-\x08\x0b-\x1f\x7f-\x9f\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff]")


class NotRun(Exception):
    """Ends the call; the text is the reason the user reads."""


# ── reading ──────────────────────────────────────────────────

def clean(text, limit):
    """text without terminal codes and invisible characters, cut to limit."""
    text = CONTROL.sub("", text.replace("\r\n", "\n"))
    return text if len(text) <= limit else text[:limit - 3] + "..."


def one_line(path):
    return json.dumps(path, ensure_ascii=False)[1:-1]


def load_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except (FileNotFoundError, NotADirectoryError):
        return {}
    except (OSError, ValueError):
        raise NotRun("%s cannot be read" % path)
    return json_object(text, path)


def json_object(text, path):
    try:
        data = json.loads(text)
    except ValueError:
        raise NotRun("%s cannot be read as JSON" % path)
    if not isinstance(data, dict):
        raise NotRun("%s does not hold a JSON object" % path)
    return data


def read_text(path, limit, what):
    try:
        with open(path, "rb") as fh:
            data = fh.read(limit + 1)
    except OSError as error:
        raise NotRun("%s cannot be read (%s)" % (what, error.strerror))
    if len(data) > limit:
        raise NotRun("%s is larger than %d KB" % (what, limit >> 10))
    return data.replace(b"\0", b"").decode("utf-8", "replace")


# ── git ──────────────────────────────────────────────────────

def git(repo, *args, env=None, data=None, check=True):
    environment = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0",
                       GIT_LITERAL_PATHSPECS="1", LC_ALL="C")
    environment.update(env or {})
    try:
        done = subprocess.run(["git", "-c", "core.quotePath=false", "-c", "core.fsmonitor=false"] + list(args),
                              cwd=repo, env=environment, input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              stdin=None if data is not None else subprocess.DEVNULL)
    except OSError:
        raise NotRun("git is not installed")
    if check and done.returncode:
        raise NotRun("git %s failed: %s" % (args[0], clean(done.stderr.decode("utf-8", "replace"), 200).strip()))
    return done


def git_path(repo, *args, check=True):
    """The one path `git rev-parse` prints, or "" when it fails and check is off."""
    return os.fsdecode(git(repo, "rev-parse", *args, check=check).stdout).rstrip("\n")


def repository():
    top = git_path(os.getcwd(), "--show-toplevel", check=False)
    return os.path.realpath(top) if top else None


def project_path(repo):
    """The repository's main folder, the same for each of its worktrees."""
    if not repo:
        return None
    common = os.path.realpath(os.path.join(repo, git_path(repo, "--git-common-dir")))
    return os.path.dirname(common) if os.path.basename(common) == ".git" else repo


def names(output):
    return [os.fsdecode(n) for n in output.split(b"\0") if n]


def changed(repo, *scope, env=None):
    return names(git(repo, "diff", "--name-only", "--no-renames", "-z", *scope, env=env).stdout)


def commit(repo, ref):
    done = git(repo, "rev-parse", "--verify", "--quiet", "--end-of-options", ref + "^{commit}", check=False)
    if done.returncode:
        raise NotRun("%s names no commit here" % clean(ref, 80))
    return done.stdout.decode().strip()


def receiver(repo, args):
    """The commit a change is made against, or None where there is no commit."""
    ref = args.base or (args.range or "").split("..")[0]
    if ref:
        return commit(repo, ref)
    return git(repo, "rev-parse", "--verify", "--quiet", "HEAD^{commit}", check=False).stdout.decode().strip() or None


def committed(repo, ref, path):
    """The text of a file as it is in a commit, or None when it is not there."""
    row = git(repo, "ls-tree", ref, "--", path).stdout.decode("utf-8", "replace")
    if not row:
        return None
    if not row.startswith("100"):
        raise NotRun("%s is no regular file in commit %s" % (path, ref[:12]))
    return git(repo, "cat-file", "blob", "%s:%s" % (ref, path)).stdout.decode("utf-8", "replace")


# ── files closed to agents ───────────────────────────────────

IGNORE_FILES = (".cursorignore", ".geminiignore", ".aiexclude", ".aiignore")   # each in .gitignore's own form
CLAUDE_SETTINGS = (".claude/settings.json", ".claude/settings.local.json")
OPENCODE_SETTINGS = ("opencode.json", "opencode.jsonc", ".opencode/opencode.json", ".opencode/opencode.jsonc")
COMMENT = re.compile(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/|,(?=\s*[}\]])', re.S)   # and a comma before the end


def matched(patterns, paths, scratch):
    """Those of paths that lines in .gitignore's form match, as git reads them. The paths need not exist."""
    folder = os.path.join(scratch, "rules")
    env = {"GIT_DIR": os.path.join(folder, ".git"), "GIT_WORK_TREE": folder, "GIT_LITERAL_PATHSPECS": "0"}
    try:
        os.mkdir(folder)
        git(folder, "init", "-q", "--template=", env=env)
        os.makedirs(os.path.join(folder, ".git", "info"), exist_ok=True)
        with open(os.path.join(folder, ".git", "info", "exclude"), "w", encoding="utf-8", errors="surrogateescape") as fh:
            fh.write(patterns)
        done = git(folder, "-c", "core.excludesFile=", "check-ignore", "--no-index", "--stdin", "-z", env=env,
                   data=b"\0".join(b"./" + os.fsencode(p) for p in paths), check=False)   # ./ so that no name reads as magic
        if done.returncode not in (0, 1):
            raise NotRun("the rules that close files to agents could not be applied")
        return {name[2:] for name in names(done.stdout)}
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def claude_patterns(settings, repo, name):
    """Claude Code's Read rules that deny or ask, as absolute lines in .gitignore's form. name is the file they are in."""
    def plain(path):
        return re.sub(r"([\\*?\[\] !#])", r"\\\1", path)

    def outside(start, rule):
        """A rule from a folder down, and the same with the links on its way resolved, as they are in repo."""
        fixed = re.match(r"(?:/[^/*?\[\]\\]+)*(?=/|$)", rule).group(0)
        return {plain(start) + rule, plain(os.path.realpath(start + fixed + "/")).rstrip("/") + rule[len(fixed):]}
    permissions = settings.get("permissions") or {}
    kinds = [permissions.get(kind) or [] for kind in ("deny", "ask")] if isinstance(permissions, dict) else [None]
    if not all(isinstance(rules, list) for rules in kinds):
        raise NotRun("the permissions in %s are not in a form that can be read, and they may close files to agents" % name)
    lines = []
    for rule in kinds[0] + kinds[1]:
        rule = re.fullmatch(r"Read(?:\((.*)\))?", str(rule))
        if not rule:
            continue
        path = rule.group(1) or "**"
        if path.startswith("//"):
            lines.extend(outside("", path[1:]))
        elif path.startswith("~/"):
            lines.extend(outside(os.path.expanduser("~"), path[1:]))
        elif path.startswith("/"):
            lines.append(plain(repo) + path)
        else:
            path = path[2:] if path.startswith("./") else path
            lines.append("%s/%s" % (plain(repo), path))
            if "/" not in path.rstrip("/") or re.fullmatch(r"[^/]+/\*\*", path):   # these two match at any depth
                lines.append("%s/**/%s" % (plain(repo), path))
    return lines


def opencode_closed(settings, paths):
    """Those of paths OpenCode's read rules deny or ask about; the last rule that matches decides."""
    rules = settings.get("permissions") if isinstance(settings.get("permissions"), list) else []
    rules = [(r.get("resource"), r.get("effect")) for r in rules if isinstance(r, dict) and r.get("action") in ("read", "*")]
    older = settings.get("permission") or {}
    for tool, effect in older.items() if isinstance(older, dict) else [("*", older)]:
        if tool in ("read", "*"):
            rules += list(effect.items()) if isinstance(effect, dict) else [("*", effect)]
    # ./ in front of a rule that closes something is read as the project's folder; one that opens is left as it is.
    rules = [(re.sub(r"^(?:\./)+", "", str(p)) if effect != "allow" else p, effect) for p, effect in rules]
    rules = [(re.compile(re.escape(str(p)).replace(r"\*", ".*").replace(r"\?", "."), re.S), effect) for p, effect in rules]
    if all(effect == "allow" for _, effect in rules):
        return set()
    last = {p: next((effect for rule, effect in reversed(rules) if rule.fullmatch(p)), "allow") for p in paths}
    return {p for p, effect in last.items() if effect != "allow"}


def closed_to_agents(repo, against, paths, scratch):
    """Those of paths a rule keeps coding agents from reading: the project's, as checked out and as the
    commit a change is made against has them, and the user's own for Claude Code."""
    def here(name):
        path = os.path.join(repo, name)
        try:
            if stat.S_ISCHR(os.stat(path).st_mode):   # a host's sandbox holds the place of a file that is not there
                return None
            with open(path, encoding="utf-8", errors="replace") as fh:
                return fh.read()
        except (FileNotFoundError, NotADirectoryError):
            return None
        except OSError:
            raise NotRun("%s cannot be read, and it may close files to agents" % name)
    closed, lines = set(), []
    for read in [here] + ([lambda name: committed(repo, against, name)] if against else []):
        for name in IGNORE_FILES:
            text = read(name)
            if text and paths:
                closed |= matched(text, paths, scratch)
        for name in CLAUDE_SETTINGS:
            text = read(name)
            if text:
                lines += claude_patterns(json_object(text, name), repo, name)
        for name in OPENCODE_SETTINGS:
            text = read(name)
            if text:
                closed |= opencode_closed(json_object(COMMENT.sub(lambda m: m.group(1) or "", text), name), paths)
    mine = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude"), "settings.json")
    lines += claude_patterns(load_json(mine), repo, mine)
    if lines and paths:
        full = {os.path.join(repo, p)[1:]: p for p in paths}
        closed |= {full[p] for p in matched("\n".join(lines) + "\n", list(full), scratch)}
    return closed


# ── the change ───────────────────────────────────────────────

class Change:
    """What is reviewed: the changed files, the diff as bytes, the untracked files it covers, and the
    changed files that are closed to agents, which are in neither."""

    def __init__(self, repo, args, against, scratch):
        self.repo, self.against, self.scratch = repo, against, scratch
        self.untracked = []
        if args.range:
            self.from_range(args.range)
            return
        if args.base:
            base = git(repo, "merge-base", commit(repo, args.base), "HEAD", check=False)
            if base.returncode:
                raise NotRun("%s and the checked-out commit share no history" % clean(args.base, 80))
            base = base.stdout.decode().strip()
        elif args.uncommitted and git(repo, "rev-parse", "--verify", "--quiet", "HEAD", check=False).returncode == 0:
            base = "HEAD"
        else:   # named paths, or a repository without a commit: everything counts as new
            base = git(repo, "hash-object", "-t", "tree", "--stdin", data=b"").stdout.decode().strip()
        paths = self.inside(args.paths) if args.paths else []
        others = names(git(repo, "ls-files", "--others", "--exclude-standard", "-z", "--", *paths).stdout)
        self.untracked = [p for p in others if p.split("/")[0] != ".agent-blueprint" and self.is_file(p)]
        self.from_tree(base, paths, scratch)

    def is_file(self, path):
        """Whether git can add it: no repository inside this one, no pipe and no device."""
        try:
            mode = os.lstat(os.path.join(self.repo, path)).st_mode
        except OSError:
            return False
        return stat.S_ISREG(mode) or stat.S_ISLNK(mode)

    def inside(self, paths):
        out = []
        for path in paths:
            full = os.path.realpath(os.path.join(os.getcwd(), path))
            relative = os.path.relpath(full, self.repo)
            if relative.startswith("..") or not os.path.lexists(full):
                raise NotRun("%s is not a path in this repository" % clean(path, 80))
            out.append(relative)
        return out

    def from_range(self, text):
        first, dots, last = text.partition("...") if "..." in text else text.partition("..")
        if not dots or not first:
            raise NotRun("the range is not written as A..B")
        head, start = commit(self.repo, last or "HEAD"), commit(self.repo, first)
        if dots == "...":
            start = git(self.repo, "merge-base", start, head).stdout.decode().strip()
        if head != commit(self.repo, "HEAD"):
            raise NotRun("the end of the range is not the checked-out commit")
        self.open_files(changed(self.repo, start, head, "--"))
        dirty = {p for p in changed(self.repo, "HEAD", "--") if not p.startswith("docs/plans/")}
        touched = sorted(dirty & set(self.files))
        if touched:
            raise NotRun("%s has uncommitted edits, so the files do not show the range" % clean(touched[0], 80))
        self.diff = self.render({}, start, head, "--")

    def from_tree(self, base, paths, scratch):
        """Diff the working tree through an index and an object folder of its own, so that nothing
        under .git is written and a read-only .git is enough."""
        index, objects = os.path.join(scratch, "index"), os.path.join(scratch, "objects")
        os.mkdir(objects)
        real = os.path.join(self.repo, git_path(self.repo, "--git-path", "index"))
        if os.path.exists(real):
            shutil.copy2(real, index)   # with its time, by which git knows what to read again
        store = os.path.join(self.repo, git_path(self.repo, "--git-path", "objects"))
        alternates = [store] + [p for p in os.environ.get("GIT_ALTERNATE_OBJECT_DIRECTORIES", "").split(":") if p]
        env = {"GIT_INDEX_FILE": index, "GIT_OBJECT_DIRECTORY": objects,
               "GIT_ALTERNATE_OBJECT_DIRECTORIES": ":".join(alternates)}
        if self.untracked:
            git(self.repo, "add", "--intent-to-add", "--pathspec-from-file=-", "--pathspec-file-nul", env=env,
                data=b"\0".join(os.fsencode(p) for p in self.untracked))
        scope = [base, "--"] + paths
        self.open_files(changed(self.repo, *scope, env=env))
        self.diff = self.render(env, *scope)
        shutil.rmtree(objects, ignore_errors=True)
        if os.path.exists(index):
            os.unlink(index)

    def open_files(self, files):
        self.closed = closed_to_agents(self.repo, self.against, files, self.scratch)
        self.files = [p for p in files if p not in self.closed]

    def render(self, env, *scope):
        if self.closed:
            at = scope.index("--") + 1
            out = [":(top,exclude,literal)" + p for p in sorted(self.closed)]
            if sum(map(len, out)) > MAX_EXCLUDED_BYTES:
                raise NotRun("%d changed files are closed to agents, too many to leave out" % len(out))
            scope = scope[:at] + tuple(":(top,literal)" + ("" if p == "." else p) for p in scope[at:] or (".",)) + tuple(out)
            env = dict(env, GIT_LITERAL_PATHSPECS="0")
        # --text: an attribute in the change, or one NUL byte, would otherwise hide a file's lines.
        done = git(self.repo, "diff", "--text", "--no-ext-diff", "--no-textconv", "--no-color", "--find-renames",
                   "--src-prefix=a/", "--dst-prefix=b/", "--submodule=short", *scope, env=env)
        if len(done.stdout) > MAX_DIFF_BYTES:
            raise NotRun("the change is larger than %d MB" % (MAX_DIFF_BYTES >> 20))
        return done.stdout

    def readable(self):
        """(the diff as text, the files whose content is binary and therefore not shown)."""
        text, hidden = [], []
        for part in re.split(rb"^(?=diff --git )", self.diff, flags=re.M):
            header, hunk, body = part.partition(b"\n@@")
            plain = body.replace(b"\0", b"")
            strange = len(re.findall(rb"[\x01-\x08\x0e-\x1f\x7f]", plain)) + plain.decode("utf-8", "replace").count("\ufffd")
            if plain and strange > len(plain) / 10:
                label = header.split(b"\n")[0][len(b"diff --git "):].decode("utf-8", "replace")
                hidden.append(label)
                text.append(header.decode("utf-8", "replace") + "\n(binary content, not shown)\n")
            else:
                text.append((header + hunk + plain).decode("utf-8", "replace"))
        return "".join(text), hidden


# ── secrets ──────────────────────────────────────────────────

def secret_file(path):
    name = os.path.basename(path)
    return bool(ENV_FILE.fullmatch(name) or KEY_FILE.fullmatch(name))


def key_shapes():
    """(pattern over bytes for every key shape, pattern for a generic assignment) from the scanner's own table."""
    done = subprocess.run(["bash", SCANNER, "--patterns"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL)
    rows = [line.split("\t") for line in done.stdout.decode().splitlines()]
    if done.returncode or len(rows) < 2 or any(len(r) != 2 for r in rows) or not rows[-1][0].endswith(VALUE):
        raise NotRun("the secret scanner did not answer")
    rows = [(pattern.replace("[[:space:]]", r"\s"), label) for pattern, label in rows]
    strict = [p for p, label in rows if label != ASSIGNMENT]
    generic = [p for p, label in rows if label == ASSIGNMENT]
    return re.compile("|".join("(?:%s)" % p for p in strict).encode()), re.compile(generic[0], re.I)


def signs(text, generic):
    """Where a sign gives the name of a secret a value, whatever follows it."""
    for hit in re.finditer(generic.pattern[:-len(VALUE)], text, re.I):
        yield hit.start() + re.search("[=:]", hit.group(0)).start()


def names_a_secret(text, generic):
    """Whether signs finds any, in a fraction of its time. The three letters are the ones only it folds."""
    return bool(re.search("[\u0130\u0131\u017f]", text) or re.search(generic.pattern[:-len(VALUE)], text.lower()))


def named_lines(text, generic):
    """(number, line) of each line that gives the name of a secret something."""
    number, at = 1, 0
    for sign in signs(text, generic):
        if sign >= at:
            start = text.rfind("\n", 0, sign) + 1
            number, at = number + text.count("\n", at, start), start
            end = text.find("\n", sign)
            yield number, text[start:] if end < 0 else text[start:end]
            number, at = (number, len(text)) if end < 0 else (number + 1, end + 1)


def tokens(line):
    """(start, end, text) of each text in quotes on a line, and of each sign, with None for its text."""
    at, unclosed = 0, set()
    while True:
        token = TOKEN.search(line, at)
        if not token:
            return
        kind, at, text = token.group()[-1], token.end(), None
        if kind in UP_TO:
            closed = None if kind in unclosed else UP_TO[kind].match(line, at)
            if closed:
                text, at = closed.group(), closed.end() + 1
            else:   # then no later quote of its kind is closed either
                unclosed.add(kind)
                found = re.compile(VALUE).match(line, at)
                text = found.group() if found else ""
                at += len(text)
        yield token.start(), at, text


def written_value(line, generic):
    """Whether a text in quotes that would be a value right behind the name of a secret stands anywhere in
    what the line gives that name: a fallback beside a reference, say. The name or path a call gets first
    and the key of an entry are none, unless what a call gets is one long run of characters. Code in quotes,
    as in a template, is read as a line of its own."""
    given = list(signs(line, generic))
    secret = False
    for start, end, text in tokens(line) if given else ():
        before = line[max(0, start - NEAR):start]
        first = bisect.bisect_left(given, start)
        named = first < len(given) and given[first] < end
        if text is None:
            if line.startswith("=>", start) and not ENTRY.search(before):
                continue
            if named:
                secret = True
            elif NEW_NAME.search(before) and not PART.search(before):
                secret = False
            continue
        if named and written_value(text, generic):
            return True
        if not secret or not re.match(VALUE, text) or INDEX.search(before):
            continue
        if CALL.search(before) and not re.search(r"[A-Za-z0-9+=]{20,}", text):
            continue
        if NEW_TEXT.search(before) and re.match(r"\s*:", line[end:end + NEAR]):
            continue
        return True
    return False


def only_references(line, generic):
    """Whether every generic hit on a line assigns a call or an environment reference, not a value."""
    if written_value(line, generic):
        return False
    found = False
    for hit in generic.finditer(line):
        found = True
        value = re.search(r"[=:]\s*([\"']?)([A-Za-z0-9_/+.=-]+)$", hit.group(0))
        if not value or value.group(1):
            return False
        text = value.group(2)
        called = line[hit.end():hit.end() + 1] == "(" and IDENTIFIER.fullmatch(text)
        if not called and not ENV_REFERENCE.fullmatch(text):
            return False
    return found


def secret_lines(data, scratch, generic):
    """[(line number, kind)] of the lines the product's scanner reports."""
    path = os.path.join(scratch, "scan")
    with open(path, "wb") as fh:
        fh.write(data)
    done = subprocess.run(["bash", SCANNER, "--file", path], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL)
    os.unlink(path)
    hits = [(int(n), kind) for n, kind in
            re.findall(r"^%s:(\d+): (.*)$" % re.escape(path), done.stdout.decode("utf-8", "replace"), re.M)]
    if done.returncode not in (0, 1) or bool(hits) != bool(done.returncode):
        raise NotRun("the secret scan did not finish")
    data = data.replace(b"\0", b"")
    lines = data.split(b"\n") if hits else []
    hits = [(n, kind) for n, kind in hits
            if kind != ASSIGNMENT or not only_references(lines[n - 1].decode("utf-8", "replace"), generic)]
    # The scanner reads what stands right behind a name; the rest of its line is read here.
    beside = [n for n, line in named_lines(data.decode("utf-8", "replace"), generic) if written_value(line, generic)]
    return sorted(set(hits) | {(n, ASSIGNMENT) for n in beside})


def holds_secret(data, shapes, generic):
    """Whether a file's content has a key's shape in it or gives a secret a value."""
    data = data.replace(b"\0", b"")   # as the scanner does; text in UTF-16 is full of them
    if shapes.search(data):
        return True
    text, end = data.decode("utf-8", "replace"), -1
    if not names_a_secret(text, generic):
        return False
    for hit in generic.finditer(text):
        if hit.start() < end:   # a line already looked at
            continue
        start, end = text.rfind("\n", 0, hit.start()) + 1, text.find("\n", hit.end())
        end = len(text) if end < 0 else end
        if not only_references(text[start:end], generic):
            return True
    return any(written_value(line, generic) for _, line in named_lines(text, generic))


def diff_place(lines):
    """FILE:LINE after the change for the last of a diff's lines, or None outside a file's lines."""
    hunk = next((n for n in range(len(lines) - 1, -1, -1) if re.match(rb"@@ -[\d,]+ \+\d+", lines[n])), None)
    header = next((l for l in reversed(lines) if l.startswith(b"diff --git ")), None)
    if hunk is None or header is None:
        return None
    number = int(re.match(rb"@@ -[\d,]+ \+(\d+)", lines[hunk]).group(1))
    number += sum(1 for l in lines[hunk + 1:-1] if l[:1] in (b" ", b"+"))
    return "%s:%d" % (header.decode("utf-8", "replace").rpartition(" b/")[2], number)


def refuse_secrets(what, data, scratch, generic):
    for number, kind in secret_lines(data, scratch, generic)[:1]:
        place = "line %d of %s" % (number, what)
        if what == "the diff":
            place = diff_place(data.split(b"\n")[:number]) or place
        raise NotRun("%s looks like it holds a secret (%s); nothing was sent" % (clean(place, 120), kind))


# ── the copy the peer reads ──────────────────────────────────

def left_out(path):
    """Whether a file stays out of the copy by its name."""
    parts = path.split("/")
    hidden = [p for p in parts if p.startswith(".")]
    if hidden:
        plain = parts[0] == ".github" and len(hidden) == 1 and (len(parts) == 2 or parts[1] in ("workflows", "actions"))
        if not plain:
            return True
    return "node_modules" in parts or parts[-1].lower() in INSTRUCTION_FILES or secret_file(path)


def copy_project(repo, paths, closed, target, shapes, generic):
    """Copy the regular files among paths that are open to agents; returns how many were left out for their
    size and for a secret in them, and a fingerprint of the copy."""
    os.mkdir(target)
    seen = hashlib.sha256()
    straight, files, size, big, keys = {}, 0, 0, 0, 0
    for path in paths:
        if path in closed or left_out(path):
            continue
        folder = os.path.dirname(path)
        if folder not in straight:   # a folder on the way may be a link to somewhere else
            real = os.path.join(repo, folder) if folder else repo
            straight[folder] = os.path.realpath(real) == real
        if not straight[folder]:
            continue
        try:
            fd = os.open(os.path.join(repo, path), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        except OSError:
            continue   # a link, a submodule, a deleted file
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_FILE_BYTES:
            os.close(fd)   # a folder or a pipe in its place, or a large file
            big += stat.S_ISREG(info.st_mode)
            continue
        with os.fdopen(fd, "rb") as source:
            data = source.read(MAX_FILE_BYTES + 1)
        if holds_secret(data, shapes, generic):
            keys += 1
            continue
        files += 1
        size += len(data)
        if files > MAX_COPY_FILES or size > MAX_COPY_BYTES:
            raise NotRun("the project is larger than %d files or %d GB" % (MAX_COPY_FILES, MAX_COPY_BYTES >> 30))
        os.makedirs(os.path.join(target, folder), exist_ok=True)
        with open(os.path.join(target, path), "wb") as out:
            out.write(data)
        seen.update(b"%s\0%d\0" % (os.fsencode(path), len(data)) + data)
    return big, keys, seen.hexdigest()
