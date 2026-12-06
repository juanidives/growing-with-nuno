"""PreToolUse hook for Bash and PowerShell.

Enforces the branch and pull request flow of decision 0004 in both repositories, keeps .env unread, protects the
guard, the settings and .git/, and fails closed. It reads every git and gh call option by option (git accepts any
unique prefix of a long option, and short options with the value attached, so both are checked). git and gh must be
the first word of a command, written as plain words, and run only inside the project.
The git-side hooks in .git/hooks (git_side_guard.py) are the second line.
Every change here needs Juani's OK and a case in test_git_guard.py.
"""
import fnmatch
import glob
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def project_root():
    """The installed copy (outside the project) reads the project path that install_guards.py wrote next to it."""
    marker = os.path.join(HERE, "project_root.txt")
    if os.path.exists(marker):
        with open(marker, encoding="utf-8") as f:
            return f.read().strip()
    return os.path.dirname(os.path.dirname(HERE))


ROOT = project_root()
CONTENT = os.path.join(ROOT, "content")
MAX_COMMITS = 20
MAX_HOURS = 48
MAX_SECONDS = 60
MAX_SEGMENTS = 40
REPOS = {"juanidives/growing-with-nuno", "juanidives/growing-with-nuno-content"}
STARTED = time.time()
SENTINEL = "\x00"

GIT_SUBCOMMANDS = {
    "status", "log", "diff", "show", "add", "commit", "push", "fetch", "pull", "switch", "checkout", "cherry-pick",
    "merge-tree", "merge-base", "branch", "rev-parse", "rev-list", "ls-files", "ls-tree", "check-ignore", "remote",
    "stash", "restore", "mv", "rm", "tag", "config", "grep", "blame", "shortlog", "describe", "reflog", "cat-file",
    "help", "version", "init", "cherry", "name-rev", "for-each-ref", "show-ref", "symbolic-ref",
    "count-objects", "var", "diff-tree", "diff-index", "notes", "fsck", "ls-remote", "whatchanged", "range-diff",
}
GIT_DENIED_SUBCOMMANDS = {
    "rebase": "rebase", "filter-branch": "rewriting history", "filter-repo": "rewriting history",
    "update-ref": "moving or deleting a ref directly", "clean": "git clean (it deletes ignored folders such as content/)",
    "worktree": "git worktree (a second checkout outside the guard)", "merge": "merging (Juani merges pull requests)",
    "am": "applying mailboxes", "apply": "applying patches outside git add", "gc": "garbage collection",
    "replace": "replacing objects", "submodule": "submodules", "archive": "archives",
    "revert": "reverting commits (edit the files instead, or ask Juani)", "reset": "git reset (use git restore --staged)",
    "clone": "git clone (not part of the flow; it can run programs)",
}
GIT_GLOBAL_OK = {"--no-pager", "-P", "--no-optional-locks", "--version", "--help"}
GIT_WRITES = {"commit", "push", "cherry-pick", "pull", "stash", "restore", "mv", "rm"}
GH_ALLOWED = {"pr", "issue", "repo", "api", "auth", "search", "status", "browse", "help", "version", "label"}
START_OK = {"main", "origin/main", "HEAD"}
READ_ONLY = {
    "ls", "cat", "head", "tail", "wc", "grep", "egrep", "fgrep", "which", "where", "where.exe", "type", "echo", "file",
    "stat", "diff", "cmp", "sha256sum", "md5sum", "pwd", "cd", "test", "[", "[[", "true", "false", "basename", "dirname",
    "get-content", "gc", "get-childitem", "gci", "dir", "select-string", "sls", "test-path", "get-item", "findstr",
    "write-output", "write-host", "get-command", "measure-object", "select-object",
}
WRAPPER = re.compile(
    r"((?<![\w.-])(\S*/)?(bash|sh|zsh|dash|pwsh|powershell|cmd)(\.exe)?\s[^;&|\n]*(-c\b|-s\b|/c\b|-Command\b|<<)"
    r"|(^|[;&|(]\s*)(eval|source|iex|Invoke-Expression|Start-Process|saps|Invoke-Item|\.)\s"
    r"|\bxargs\b[^;&|\n]*\b(git|gh)\b"
    r"|(?<!&)&\s*[($'\"])", re.I | re.M)
ENV_FILE = re.compile(r"(?<![\w-])\.env(?!\w)(?!\.example\b)")
MESSAGE_ARGS = re.compile(r"""(\s(?:-m|--message|-t|--title|-b|--body|--description|--label))(=|\s+)('[^']*'|"(?:\\.|[^"\\])*")""")
HEREDOC_MESSAGE = re.compile(r'"\$\(cat <<HEREDOC[^\n]*\n?\s*\)"')
INLINE_CODE = re.compile(r"(subprocess|os\.system|popen|child_process|execSync|spawn|Start-Process|system\s*\("
                         r"|import_module|__import__|importlib|getattr)", re.I)
INLINE_RUN = re.compile(r"\b(py|python3?|node|perl|ruby|pwsh|powershell)(\.exe)?\b[^\n;&|]*(\s-c\b|\s-e\b|\s-\s|\s-$|<<|\s-Command\b)",
                        re.I | re.M)
GIT_STRING = re.compile(r"""['"](git|gh)(\.exe)?['"]""")
EXPANSION = re.compile(r"\$[A-Za-z_{(]")
MAIN_REF = re.compile(r"^(\+?)(\S*:)?(refs/)?(heads/)?main$")
SAFE_REDIRECT = re.compile(r"\d?>&\d|&>\s*/dev/null|\d?>>?\s*(/dev/null|\$null|nul)\b", re.I)
PROTECTED = re.compile(r"(?<![\w-])\.git(?![\w-])|scripts/hooks|\.claude/settings|\.gitconfig|git/config\b|\.guards\b", re.I)
PROTECTED_DIRS = ("scripts/hooks", ".claude", ".git")
WRITE_WORDS = re.compile(r">|\btee\b|Out-File|Set-Content|Add-Content|Copy-Item|Move-Item|Remove-Item|New-Item|Rename-Item",
                         re.I)
ODD = re.compile(r"(?<![\w.\-/\\])(git|gh)(?![\w.\-/\\])", re.I)
CD = re.compile(r"(?:^|[;&|(\n]\s*)(?:cd|pushd|chdir|Push-Location|Set-Location|sl)\s+(?:(?:-[PLe]|--|-(?:Literal)?Path)\s+)*(\S+)",
                re.I)


def strip_heredocs(command):
    """Drop heredoc bodies but keep the rest of the line that opens them."""
    return re.sub(r"<<-?\s*['\"]?(\w+)['\"]?([^\n]*)\n.*?\n[ \t]*\1[ \t]*(?=\n|$|\))", r"<<HEREDOC\2",
                  command, flags=re.S)


def blank_messages(command):
    """Hide plain commit messages and PR titles and bodies. A value with $ or a backtick stays visible, except the
    commit form "$(cat <<'EOF' ... EOF)"."""
    def repl(m):
        value = m.group(3)
        if value.startswith("'") or not re.search(r"[$`]", value) or HEREDOC_MESSAGE.fullmatch(value):
            return m.group(1) + " MSG"
        return m.group(0)
    return MESSAGE_ARGS.sub(repl, command)


def normalize(command, slash):
    command = blank_messages(strip_heredocs(command))
    command = re.sub(r"\\(?=\S)", "/" if slash else "", command)
    command = command.replace('"', "").replace("'", "").replace("`", "")
    return re.sub(r"\$\{[^}:]*:-([^}]*)\}", r"\1", command)


def shape(command):
    """The command with every quoted string replaced by one marker: shows how the shell splits it."""
    text = blank_messages(strip_heredocs(command))
    text = re.sub(r"'[^']*'|\"(?:\\.|[^\"\\])*\"", SENTINEL, text)
    return re.sub(r"\\(?=\S)", "/", text)


def deny(reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": f"Blocked by the guard (decision 0004): {reason}.",
    }}))
    sys.exit(0)


def allow():
    print(json.dumps({"continue": True}))
    sys.exit(0)


def git(repo, *args):
    if time.time() - STARTED > MAX_SECONDS:
        deny("the check took too long; split the command")
    try:
        out = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, timeout=3)
        return out.stdout.strip() if out.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def has_pull_request(repo, branch):
    try:
        out = subprocess.run(["gh", "pr", "list", "--head", branch, "--state", "open", "--json", "number"],
                             cwd=repo, capture_output=True, text=True, timeout=8)
        return out.returncode == 0 and out.stdout.strip() not in ("", "[]")
    except (OSError, subprocess.SubprocessError):
        return False


def to_path(path, base):
    path = path.replace("\\", "/")
    drive = re.match(r"^/([A-Za-z])(/|$)", path)
    if drive:
        path = f"{drive.group(1)}:/{path[3:]}"
    path = os.path.expanduser(path)
    return os.path.normcase(os.path.abspath(os.path.join(base, path)))


def inside(path):
    root = os.path.normcase(ROOT)
    return path == root or path.startswith(root + os.sep)


def in_protected_dir(path):
    rel = os.path.relpath(path, os.path.normcase(ROOT)).replace("\\", "/") if inside(path) else ""
    return any(rel == d or rel.startswith(d + "/") or f"/{d}" in "/" + rel for d in PROTECTED_DIRS) or \
        os.path.basename(path) == ".git" or ".guards" in path.replace("\\", "/").split("/")


def scratch_ok(path):
    """Message and body files come only from the session scratchpad, never from the project."""
    if re.match(r"^[A-Za-z]:[^/]", path) and "tempclaude" in path.lower() and ".." not in path:
        return True  # the same path with its backslashes dropped; the slash variant gets the full check
    path = path.replace("\\", "/")
    if ".." in path.split("/") or not re.match(r"^([A-Za-z]:/|/)", path) or "/temp/claude/" not in path.lower():
        return False
    return not inside(to_path(path, ROOT))


def is_prefix(option, names, minimum=3):
    """True if --option is a prefix (git abbreviation) of a forbidden long option, or the option itself."""
    name = option.split("=", 1)[0]
    if not name.startswith("--"):
        return False
    name = name[2:]
    return any(len(name) >= min(minimum, len(n)) and n.startswith(name) for n in names) or name in names


def short_flags(token):
    return set(token[1:]) if re.fullmatch(r"-[A-Za-z]+", token) else set()


def short_values(args, takes):
    """Values of short options that take one, in every spelling: -F x, -Fx, -qFx, -F=x."""
    out = []
    for k, a in enumerate(args):
        if not a.startswith("-") or a.startswith("--") or len(a) < 2:
            continue
        for j, ch in enumerate(a[1:], 1):
            if ch in takes:
                value = a[j + 1:]
                if not value and k + 1 < len(args):
                    value = args[k + 1]
                out.append((ch, value.lstrip("=")))
                break
    return out


def long_values(args, names):
    out = []
    for k, a in enumerate(args):
        for n in names:
            if a == n and k + 1 < len(args):
                out.append(args[k + 1])
            elif a.startswith(n + "="):
                out.append(a.split("=", 1)[1])
    return out


def is_git(token):
    return re.fullmatch(r"(.*[/\\])?git(\.exe)?", token, re.I) is not None


def is_gh(token):
    return re.fullmatch(r"(.*[/\\])?gh(\.exe)?", token, re.I) is not None


def branch_exists(name, repos):
    if not re.fullmatch(r"[\w./-]+", name) or name.startswith("-"):
        return False
    return any(git(r, "rev-parse", "--verify", "--quiet", f"refs/heads/{name}")
               or git(r, "rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{name}") for r in repos)


def touches_guard(rev):
    names = git(ROOT, "diff-tree", "--no-commit-id", "--name-only", "-r", rev)
    return any(n.startswith(("scripts/hooks/", ".claude/")) for n in names.splitlines())


def check_git(tokens, repos, cwd):
    """Check one git call. Returns True when it writes."""
    i = 0
    while i < len(tokens) and tokens[i].startswith("-"):
        t = tokens[i]
        if t == "-C" and i + 1 < len(tokens):
            target = tokens[i + 1]
            if re.search(r"[$*?\[(]", target):
                deny("git -C with a path the guard cannot resolve")
            path = to_path(target, cwd)
            if not inside(path):
                deny("git outside this project")
            repos.add(path)
            i += 2
            continue
        if t not in GIT_GLOBAL_OK:
            deny(f"git global option {t} (config, aliases or another repository path)")
        i += 1
    if i >= len(tokens):
        return False
    sub, args = tokens[i], tokens[i + 1:]
    if sub in GIT_DENIED_SUBCOMMANDS:
        deny(GIT_DENIED_SUBCOMMANDS[sub])
    if sub not in GIT_SUBCOMMANDS:
        deny(f"unknown git subcommand '{sub}' (aliases are not allowed)")

    longs = [a for a in args if a.startswith("--")]
    shorts = set().union(*[short_flags(a) for a in args if not a.startswith("--")] or [set()])
    positional = [a for a in args if not a.startswith("-")]
    candidates = repos | {ROOT, CONTENT}

    if any(is_prefix(a, ["output", "upload-pack", "receive-pack", "exec", "no-verify", "git-dir", "work-tree",
                         "no-index", "contents", "pathspec-from-file"], 2) for a in longs):
        deny(f"git {sub} with an option that reads or writes files outside git, runs programs or skips the hooks")
    if "<" in args or any(a.startswith("<") and not a.startswith("<<") for a in args):
        deny("git reading its input from a file; pass the arguments directly")

    if sub == "push":
        if any(is_prefix(a, ["force", "force-with-lease", "force-if-includes", "mirror", "all", "tags", "delete",
                             "prune", "repo"], 2) for a in longs) or shorts & {"f", "d"}:
            deny("force, mirror, bulk or deleting push")
        if any(a.startswith("+") or a.startswith(":") for a in positional):
            deny("force or deleting refspec")
        if any(MAIN_REF.match(a) for a in positional):
            deny("push to main")
        if positional and positional[0] != "origin":
            deny("push to a remote other than origin")
    elif sub == "commit":
        if any(is_prefix(a, ["amend", "all", "no-verify", "include", "only"], 2) for a in longs) or shorts & {"a", "n", "i", "o"}:
            deny("commit --amend, -a, -n or a commit of paths not staged with git add")
        files = [v for c, v in short_values(args, "FtmcC") if c in "Ft"] + long_values(args, ("--file", "--template"))
        files += [a.split("=", 1)[1] for a in longs if "=" in a and is_prefix(a, ["file", "template"], 3)]
        if any(v != "-" and not scratch_ok(v) for v in files):
            deny("commit message files come only from the scratchpad")
        rest, skip = [], False
        for a in args:
            if skip:
                skip = False
                continue
            if a in ("-m", "-F", "-C", "-c", "--author", "--date", "--file", "--message", "-t", "--template",
                     "--cleanup", "--trailer", "--fixup", "--squash") or (re.fullmatch(r"-[A-Za-z]+", a) and a[-1] in "FtmcC"):
                skip = True
                continue
            if a.startswith(("-", "<")) or a in ("MSG", "HEREDOC"):
                continue
            rest.append(a)
        if rest:
            deny("commit with paths; run git add alone, then commit")
    elif sub == "branch":
        if any(is_prefix(a, ["delete", "force", "copy"], 3) for a in longs) or shorts & {"d", "D", "f", "M", "C", "c"}:
            deny("deleting, copying or moving a branch by force")
        if (any(is_prefix(a, ["move"], 3) for a in longs) or "m" in shorts) and "main" in positional:
            deny("renaming main")
        if len(positional) > 1 and not (any(is_prefix(a, ["move", "set-upstream-to"], 3) for a in longs) or "m" in shorts):
            if positional[1] not in START_OK:
                deny("a new branch starts only from main or origin/main")
    elif sub in ("checkout", "switch"):
        if any(is_prefix(a, ["force", "force-create", "discard-changes", "orphan", "detach", "patch"], 3) for a in longs) \
                or shorts & {"B", "C", "f", "p"} or (sub == "switch" and "d" in shorts):
            deny("switching by force, detached or to an orphan branch")
        if "--" in args or "-" in args:
            deny("checkout of files or of the previous branch; use the Edit tool or name the branch")
        takes = "cC" if sub == "switch" else "bB"
        names = [v for c, v in short_values(args, takes)] + long_values(args, ("--create",))
        names += [a.split("=", 1)[1] for a in longs if "=" in a and is_prefix(a, ["create"], 3)]
        if any(c in "CB" for c, v in short_values(args, takes)):
            deny("switching or resetting a branch by force")
        if names:
            starts = [p for p in positional if p not in names]
            if any(p not in START_OK for p in starts):
                deny("a new branch starts only from main or origin/main")
        elif positional and not branch_exists(positional[0], candidates):
            deny(f"{sub} only to main or an existing branch (not a commit, tag or path)")
    elif sub == "restore":
        if not ("--staged" in args or "S" in shorts or any(re.fullmatch(r"-[A-Za-z]*S[A-Za-z]*", a) for a in args)) \
                or "--worktree" in args or "W" in shorts or short_values(args, "sW") \
                or any(is_prefix(a, ["source", "worktree"], 2) for a in longs):
            deny("git restore only unstages (--staged); edit files with the Edit tool")
    elif sub == "cherry-pick":
        if any(".." in p for p in positional):
            deny("cherry-pick of a range")
        if len(positional) > 10:
            deny("cherry-pick of more than 10 commits at once")
        if any(touches_guard(p) for p in positional):
            deny("cherry-pick of a commit that changes the guard or the settings")
    elif sub == "tag":
        if any(is_prefix(a, ["delete", "force"], 3) for a in longs) or shorts & {"d", "f"}:
            deny("deleting or moving a tag")
        if positional or shorts & {"a", "s", "m", "F", "u"}:
            return True
    elif sub == "remote":
        if positional and positional[0] not in ("show", "get-url"):
            deny("adding or changing a remote")
    elif sub == "config":
        reads = {"--get", "--get-all", "--get-regexp", "--list", "-l", "--show-origin", "--show-scope", "--name-only"}
        if not (set(args) & reads or (positional and positional[0] in ("get", "list"))):
            deny("changing git config (it can run commands or redirect pushes)")
        if any(is_prefix(a, ["file", "blob"], 3) for a in longs) or short_values(args, "f"):
            deny("git config on a file outside this repository")
    elif sub == "diff":
        for p in positional:
            if re.match(r"^([/~]|\.\.|[A-Za-z]:)", p) or ".." in p.replace("\\", "/").split("/") or re.search(r"[*?\[]", p):
                deny("git diff with a path outside the repository or a wildcard (it reads files outside git)")
    elif sub == "grep":
        if short_values(args, "f") or any(is_prefix(a, ["file"], 3) for a in longs):
            deny("git grep with patterns from a file")
    elif sub == "add":
        if any(is_prefix(a, ["force"], 3) for a in longs) or "f" in shorts:
            deny("adding an ignored file by force")
    elif sub == "reflog":
        if positional and positional[0] in ("expire", "delete"):
            deny("deleting reflog entries")
    elif sub == "stash":
        if positional and positional[0] in ("drop", "clear"):
            deny("dropping stashed work")
        if positional and positional[0] in ("list", "show"):
            return False
    elif sub == "notes":
        if not positional or positional[0] not in ("show", "list"):
            deny("writing git notes")
    elif sub in ("fetch", "pull", "ls-remote"):
        if sub == "ls-remote" and "u" in shorts:
            deny("ls-remote -u (runs a program)")
        if positional and positional[0] != "origin":
            deny(f"git {sub} from a remote other than origin")
        for a in positional[1:]:
            source = a.lstrip("+").split(":", 1)[0]
            if re.search(r"(^|/)pull/|refs/pull", a) or re.fullmatch(r"[0-9a-fA-F]{7,64}", source):
                deny(f"git {sub} of a pull request ref or a commit id (code from outside the flow)")
            if ":" in a and a != "main:main":
                deny(f"git {sub} into a local ref (only 'origin main:main')")
    return sub in GIT_WRITES


def gh_repo_names(tokens, sub):
    names = []
    for k, a in enumerate(tokens):
        if a in ("-R", "--repo") and k + 1 < len(tokens):
            names.append(tokens[k + 1])
        elif a.startswith("--repo="):
            names.append(a.split("=", 1)[1])
        url = re.search(r"github\.com[/:]([\w.-]+/[\w.-]+)", a)
        if url:
            names.append(url.group(1))
        elif sub == "repo" and re.fullmatch(r"[\w.-]+/[\w.-]+", a):
            names.append(a)
    out = []
    for name in names:
        name = re.sub(r"^(https?://)?(github\.com[/:])?", "", name)
        out.append("/".join(name.split("/")[:2]).removesuffix(".git").lower())
    return out


def check_gh(tokens):
    if not tokens:
        return
    sub = tokens[0]
    rest = tokens[1:]
    if sub.startswith("-"):
        if sub not in ("--version", "--help") or rest:
            deny(f"gh options before the command ({sub}); write gh <command> <action> first")
        return
    if sub not in GH_ALLOWED:
        deny(f"gh {sub} (only pr, issue, repo view and edit, api reads, auth status, search and labels)")
    if sub != "api" and rest and rest[0].startswith("-"):
        deny("gh options before the action; write gh <command> <action> first")
    if any(re.fullmatch(r"-[^-].+", a) for a in rest):
        deny("gh short options with the value attached or combined (write -R value, -F value)")
    action = rest[0] if rest else ""
    if any(name not in REPOS for name in gh_repo_names(rest, sub)):
        deny("gh on a repository outside this project")
    if sub in ("pr", "issue"):
        for value in long_values(rest, ("-F", "--body-file")):
            if not scratch_ok(value):
                deny("pull request and issue body files come only from the scratchpad")
    if sub == "pr" and action in ("merge", "close", "ready", "lock", "checkout"):
        deny("merging, closing or checking out a pull request (Juani decides; outside code never runs here)")
    if sub == "pr" and action == "review" and any(a.startswith("--approve") or a == "-a" for a in rest):
        deny("approving a pull request (Juani decides)")
    if sub == "issue" and action in ("delete", "transfer", "lock"):
        deny("deleting or moving an issue")
    if sub == "repo" and action not in ("view", "list", "edit"):
        deny("gh repo other than view, list and edit (no create, delete, rename, fork, sync)")
    if sub == "repo" and action == "edit" and any(
            re.match(r"--(visibility|accept-visibility-change|default-branch|template|enable-|allow-|delete)", a) for a in rest):
        deny("changing repository visibility or settings that protect main")
    if sub == "auth" and (action != "status" or any(a in ("--show-token", "-t") for a in rest)):
        deny("showing or changing the GitHub token")
    if sub == "label" and action in ("delete", "clone"):
        deny("deleting or copying labels")
    if sub == "api":
        for k, a in enumerate(rest):
            method = None
            if a in ("-X", "--method") and k + 1 < len(rest):
                method = rest[k + 1]
            elif a.startswith("--method="):
                method = a.split("=", 1)[1]
            if method is not None and method.upper() != "GET":
                deny("write call to the GitHub API (gh api is read-only)")
            if a in ("-f", "-F") or re.match(r"--(field|raw-field|input)", a) or a.lower() == "graphql" \
                    or re.search(r"method-override", a, re.I):
                deny("write call to the GitHub API (gh api is read-only)")


def segments(command):
    for part in re.split(r"&&|\|\||[;|&\n()]|(?<!\$)\{|\}", command):
        tokens = part.split()
        while tokens and re.fullmatch(r"\w+=\S*", tokens[0]):
            tokens = tokens[1:]
        if tokens:
            yield tokens


def is_test_script(tokens):
    if not re.fullmatch(r"(.*/)?(py|python3?)(\.exe)?", tokens[0], re.I):
        return False
    args = tokens[1:]
    if args[:1] == ["-3"]:
        args = args[1:]
    return len(args) == 1 and re.fullmatch(r"(\./)?scripts/hooks/test_\w+\.py", args[0]) is not None


def protected_ok(command):
    """Commands that touch the guard, the settings or .git/ may only read them, or run the guard tests."""
    if WRITE_WORDS.search(command):
        return False
    for tokens in segments(command):
        word = tokens[0].lower()
        if word in READ_ONLY or is_git(word) or is_test_script(tokens):
            continue
        return False
    return True


def glob_hits(text, base):
    """Names that wildcard tokens could match: real files, and the secrets file even when it does not exist."""
    hits = []
    for token in text.split():
        token = token.strip(";&|()<>")
        if not re.search(r"[*?\[]", token) or token in ("[", "[["):
            continue
        name = os.path.basename(token.replace("\\", "/"))
        if any(fnmatch.fnmatch(n, name) for n in (".env", ".env.local", ".env.production", ".gitconfig", "settings.json",
                                                  "settings.local.json", "config", "git_guard.py")):
            hits.append(token)
        try:
            hits += [p for p in glob.glob(to_path(token, base)) if ENV_FILE.search(p.replace("\\", "/"))
                     or PROTECTED.search(p.replace("\\", "/"))]
        except (OSError, ValueError, re.error):
            continue
    return hits


def check(payload):
    tool_input = payload.get("tool_input") or {}
    raw = tool_input.get("command")
    if not isinstance(raw, str):
        deny("no command to check")
    cwd = payload.get("cwd") or ROOT
    start = to_path(cwd, ROOT)
    variants = [normalize(raw, slash=False), normalize(raw, slash=True)]
    if any(ENV_FILE.search(v) for v in variants):
        deny("the command mentions a .env file; agents never read or move it")
    if re.search(r"(^|[;|]|(?<!&)&)\s*&\s*[($'\"]|(^|[;|\n])\s*&\s*[($'\"]", strip_heredocs(raw)):
        deny("a call operator (&) on a built or quoted command; call the program by name")
    if "`" in re.sub(r"'[^']*'", "", strip_heredocs(raw)):
        deny("backticks (command substitution or PowerShell escapes); write the command plainly")
    if WRAPPER.search(blank_messages(strip_heredocs(raw))):
        deny("a shell wrapper or call operator (bash -c, a shell heredoc, eval, source, Start-Process, xargs git, &)")
    if INLINE_CODE.search(raw) and INLINE_RUN.search(raw):
        deny("inline code that starts other programs; write a script file and run it")
    clean = [SAFE_REDIRECT.sub(" ", v) for v in variants]
    shaped = SAFE_REDIRECT.sub(" ", shape(raw))
    for tokens in segments(shaped):
        if re.search(r"[$`{}*?\[" + SENTINEL + "]", tokens[0]) and tokens[0] not in ("[", "[["):
            deny("a command name built from quotes, variables or wildcards; write it plainly")
    if glob_hits(clean[1], start):
        deny("a wildcard that could match the secrets file, the guard, the settings or .git/; write the name")
    here, dirs = start, []
    for m in CD.finditer(clean[1]):
        target = m.group(1)
        here = to_path(os.path.expanduser("~") if target in ("~", "-") else target, here)
        dirs.append(here)
    touches = any(PROTECTED.search(v) for v in clean) or any(in_protected_dir(d) for d in dirs)
    if touches and not protected_ok(shaped):
        deny("the command touches the guard, the settings or .git/ and is not a plain read "
             "(use the Edit tool; guard changes need Juani's OK)")
    mentions = any(re.search(r"(\b|[/\\])(git|gh)(\.exe)?\b", v, re.I) for v in variants + [raw])
    if not mentions:
        allow()
    if INLINE_CODE.search(raw) and GIT_STRING.search(raw):
        deny("inline code that runs git or gh; run git directly")
    if any(re.search(r"\b(GIT|GH)_[A-Z_]+=|(^|[;&|]\s*)env\s", v) for v in variants):
        deny("git or gh environment variables or env prefixes")
    if any(EXPANSION.search(v) for v in clean):
        deny("shell variables or expansions in a command that runs git or gh")
    if re.search(r"(^|\s)<(?!<)", shaped):
        deny("input redirection (<) in a command that runs git or gh")
    first = CD.match(clean[1].lstrip())
    if not inside(start) and not (first and dirs and inside(dirs[0])):
        deny("git or gh outside this project; start the command with cd into the project")
    if any(not inside(d) for d in dirs):
        deny("git or gh outside this project")
    repos = {d for d in dirs}
    if inside(start):
        repos.add(start)

    writes = False
    on_main_ok = False
    count = 0
    for v in clean:
        for tokens in segments(v):
            count += 1
            if count > MAX_SEGMENTS * 2:
                deny("too many commands in one call; split it")
            word = tokens[0]
            if not (is_git(word) or is_gh(word)):
                if ODD.search(word):
                    deny("git or gh written in an unusual form")
                if word.lower() not in READ_ONLY and any(is_git(t) or is_gh(t) or ODD.search(t) for t in tokens[1:]):
                    deny("git or gh after another command or keyword (time, timeout, if, do, find -exec, cmd); "
                         "run it as the first word")
                continue
            rest = tokens[1:]
            if is_git(word):
                if check_git(rest, repos, cwd):
                    writes = True
                    if rest[:1] == ["pull"] and "--ff-only" in rest:
                        on_main_ok = True
            else:
                check_gh(rest)
    if not writes:
        allow()

    if re.search(r"\b(checkout|switch)\b[^;&|\n]*\smain\b[^\n]*(commit|push|cherry-pick|pull)", variants[0]):
        deny("switching to main and writing in the same command; switch branches in its own call")
    if re.search(r"\b(cd|pushd|Push-Location|Set-Location|sl)\s+\S*content\b", variants[1], re.I):
        repos.add(os.path.normcase(CONTENT))
    known = {os.path.normcase(ROOT), os.path.normcase(CONTENT)}
    for repo in repos:
        if not git(repo, "rev-parse", "--git-dir"):
            if repo in known:
                deny(f"could not read the state of {os.path.basename(repo)}; try again")
            continue
        branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD")
        if branch in ("main", "HEAD", ""):
            if on_main_ok and re.fullmatch(r"\s*(cd\s+\S+\s*&&\s*)?git\s+pull\s+--ff-only\s*", variants[0]):
                continue
            deny(f"writing while on '{branch or 'unknown'}' in {os.path.basename(repo)}; create a branch first "
                 "(on main only 'git pull --ff-only' is allowed)")
        if re.search(r"\bcommit\b", variants[0]):
            problem = staged_secrets(repo)
            if problem:
                deny(problem)
            base = "origin/main" if git(repo, "rev-parse", "--verify", "origin/main") else "main"
            count = int(git(repo, "rev-list", "--count", f"{base}..HEAD") or 0)
            first_commit = git(repo, "log", "--reverse", "--format=%ct", f"{base}..HEAD").split("\n")[0]
            hours = (time.time() - int(first_commit)) / 3600 if first_commit.isdigit() else 0
            if (count >= MAX_COMMITS or hours >= MAX_HOURS) and not has_pull_request(repo, branch):
                deny(f"branch '{branch}' has {count} commits over {hours:.0f} hours without a pull request; "
                     "stop and tell Juani")
    allow()


def staged_secrets(repo):
    names = git(repo, "diff", "--cached", "--name-only").splitlines()
    bad = [n for n in names if re.search(r"(^|/)\.env($|\.)", n) and not n.endswith(".env.example")]
    if bad:
        return f"a .env file is staged in {os.path.basename(repo)}: {', '.join(bad)}"
    diff = git(repo, "diff", "--cached", "-U0", "--no-color")
    added = "\n".join(line for line in diff.splitlines() if line.startswith("+") and not line.startswith("+++"))
    pattern = (r"(sk-(proj-|ant-|or-)?[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}"
               r"|AIza[0-9A-Za-z_-]{30,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[abpr]-[A-Za-z0-9-]{10,})")
    if re.search(pattern, added):
        return f"a staged change in {os.path.basename(repo)} looks like a secret key"
    return ""


def main():
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            raise ValueError("payload is not an object")
        check(payload)
    except SystemExit:
        raise
    except Exception as e:  # fail closed
        deny(f"guard error ({type(e).__name__}: {e}); fix the guard before running git")


if __name__ == "__main__":
    main()
