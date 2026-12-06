"""PreToolUse hook for Bash and PowerShell.

Enforces the branch and pull request flow of decision 0004 in both repositories, keeps .env unread, and fails
closed. It reads every git and gh call option by option (git accepts any unique prefix of a long option, so
prefixes are checked too). The git-side hooks in .git/hooks (git_side_guard.py) are the second line.
Every change here needs Juani's OK and a case in test_git_guard.py.
"""
import json
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONTENT = os.path.join(ROOT, "content")
MAX_COMMITS = 20
MAX_HOURS = 48
REPOS = {"juanidives/growing-with-nuno", "juanidives/growing-with-nuno-content"}
BODY_DIR = "/temp/claude/"

GIT_SUBCOMMANDS = {
    "status", "log", "diff", "show", "add", "commit", "push", "fetch", "pull", "switch", "checkout", "cherry-pick",
    "merge-tree", "merge-base", "branch", "rev-parse", "rev-list", "ls-files", "ls-tree", "check-ignore", "remote",
    "stash", "restore", "mv", "rm", "tag", "config", "grep", "blame", "shortlog", "describe", "reflog", "cat-file",
    "help", "version", "init", "clone", "revert", "cherry", "name-rev", "for-each-ref", "show-ref", "symbolic-ref",
    "count-objects", "var", "diff-tree", "diff-index", "notes", "fsck", "ls-remote", "whatchanged", "range-diff",
}
GIT_DENIED_SUBCOMMANDS = {
    "rebase": "rebase", "filter-branch": "rewriting history", "filter-repo": "rewriting history",
    "update-ref": "moving or deleting a ref directly", "clean": "git clean (it deletes ignored folders such as content/)",
    "worktree": "git worktree (a second checkout outside the guard)", "merge": "merging (Juani merges pull requests)",
    "am": "applying mailboxes", "apply": "applying patches outside git add", "gc": "garbage collection",
    "replace": "replacing objects", "submodule": "submodules", "archive": "archives",
}
GIT_GLOBAL_OK = {"--no-pager", "-P", "--no-optional-locks"}
GH_DENIED = {
    "secret", "ssh-key", "gpg-key", "gist", "ruleset", "variable", "workflow", "extension", "alias", "codespace",
    "release", "attestation", "cache", "run",
}
WRAPPER = re.compile(
    r"((^|[;&|(]\s*)(bash|sh|zsh|dash|pwsh|powershell|cmd)(\.exe)?\b[^;&|\n]*(\s-c\b|\s-s\b|\s/c\b|\s-Command\b|<<)"
    r"|(^|[;&|(]\s*)(eval|source|iex|Invoke-Expression|\.)\s"
    r"|\bxargs\b[^;&|\n]*\b(git|gh)\b"
    r"|(?<!&)&\s*[($'\"])", re.I | re.M)
ENV_FILE = re.compile(r"(?<![\w-])\.env(?!\w)(?!\.example\b)")
MESSAGE_ARGS = re.compile(r"""(\s(?:-m|--message|-t|--title|-b|--body|--description|--label))(=|\s+)('[^']*'|"(?:\\.|[^"\\])*")""")
INLINE_CODE = re.compile(r"(subprocess|os\.system|popen|child_process|execSync|spawn|Start-Process|system\s*\()", re.I)
GIT_STRING = re.compile(r"""['"](git|gh)(\.exe)?['"]""")
EXPANSION = re.compile(r"\$[A-Za-z_{(]")
MAIN_REF = re.compile(r"^(\+?)(\S*:)?(refs/heads/)?main$")
PREFIXES = {"time", "nohup", "command", "exec", "sudo", "nice", "builtin"}


def strip_heredocs(command):
    """Drop heredoc bodies but keep the rest of the line that opens them."""
    return re.sub(r"<<-?\s*['\"]?(\w+)['\"]?([^\n]*)\n.*?\n[ \t]*\1[ \t]*(?=\n|$|\))", r"<<HEREDOC\2",
                  command, flags=re.S)


def normalize(command, slash):
    command = MESSAGE_ARGS.sub(r"\1 MSG", strip_heredocs(command))
    command = re.sub(r"\\(?=\S)", "/" if slash else "", command)
    command = command.replace('"', "").replace("'", "").replace("`", "")
    return re.sub(r"\$\{[^}:]*:-([^}]*)\}", r"\1", command)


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
    try:
        out = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, timeout=8)
        return out.stdout.strip() if out.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def has_pull_request(repo, branch):
    try:
        out = subprocess.run(["gh", "pr", "list", "--head", branch, "--state", "open", "--json", "number"],
                             cwd=repo, capture_output=True, text=True, timeout=15)
        return out.returncode == 0 and out.stdout.strip() not in ("", "[]")
    except (OSError, subprocess.SubprocessError):
        return False


def is_prefix(option, names, minimum=3):
    """True if --option is a prefix (git abbreviation) of a forbidden long option, or the option itself."""
    name = option.split("=", 1)[0]
    if not name.startswith("--"):
        return False
    name = name[2:]
    return any(len(name) >= min(minimum, len(n)) and n.startswith(name) for n in names) or name in names


def short_flags(token):
    return set(token[1:]) if re.fullmatch(r"-[A-Za-z]+", token) else set()


def is_git(token):
    return re.fullmatch(r"(.*[/\\])?git(\.exe)?", token, re.I) is not None


def is_gh(token):
    return re.fullmatch(r"(.*[/\\])?gh(\.exe)?", token, re.I) is not None


def check_git(tokens, repos, cwd):
    i = 0
    target = None
    while i < len(tokens) and tokens[i].startswith("-"):
        t = tokens[i]
        if t == "-C" and i + 1 < len(tokens):
            target = tokens[i + 1]
            if re.search(r"[$*?\[(]", target):
                deny("git -C with a path the guard cannot resolve")
            i += 2
            continue
        if t not in GIT_GLOBAL_OK:
            deny(f"git global option {t} (config, aliases or another repository path)")
        i += 1
    if i >= len(tokens):
        return None
    sub, args = tokens[i], tokens[i + 1:]
    if sub in GIT_DENIED_SUBCOMMANDS:
        deny(GIT_DENIED_SUBCOMMANDS[sub])
    if sub not in GIT_SUBCOMMANDS:
        deny(f"unknown git subcommand '{sub}' (aliases are not allowed)")
    if target:
        base = cwd or ROOT
        repos.add(os.path.abspath(os.path.join(base, target)))

    longs = [a for a in args if a.startswith("--")]
    shorts = set().union(*[short_flags(a) for a in args if not a.startswith("--")] or [set()])
    positional = [a for a in args if not a.startswith("-")]

    if any(is_prefix(a, ["output", "upload-pack", "receive-pack", "exec", "no-verify", "git-dir", "work-tree"], 2)
           for a in longs):
        deny(f"git {sub} with an option that writes files, runs programs or skips the git-side hooks")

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
        consumed, rest = set(), []
        skip = False
        for a in args:
            if skip:
                skip = False
                continue
            if a in ("-m", "-F", "-C", "-c", "--author", "--date", "--file", "--message", "-t", "--template",
                     "--cleanup", "--trailer", "--fixup", "--squash"):
                skip = True
                continue
            if a.startswith("-") or a == "MSG":
                continue
            rest.append(a)
        if rest:
            deny("commit with paths; run git add alone, then commit")
    elif sub == "reset":
        if any(is_prefix(a, ["hard", "merge", "keep"], 2) for a in longs):
            deny("reset --hard")
    elif sub == "branch":
        if any(is_prefix(a, ["delete", "force", "copy"], 3) for a in longs) or shorts & {"d", "D", "f", "M", "C", "c"}:
            deny("deleting, copying or moving a branch by force")
        if (any(is_prefix(a, ["move"], 3) for a in longs) or "m" in shorts) and "main" in positional:
            deny("renaming main")
    elif sub in ("checkout", "switch"):
        if any(is_prefix(a, ["force", "force-create", "discard-changes", "orphan"], 3) for a in longs) or shorts & {"B", "C", "f"}:
            deny("switching or resetting a branch by force")
        if sub == "checkout" and "--" in args and any(re.search(r"scripts/hooks|\.claude", a) for a in args):
            deny("restoring guard or settings files from another commit")
    elif sub == "restore":
        if any(re.search(r"scripts/hooks|\.claude", a) for a in args):
            deny("restoring guard or settings files")
    elif sub == "tag":
        if any(is_prefix(a, ["delete", "force"], 3) for a in longs) or shorts & {"d", "f"}:
            deny("deleting or moving a tag")
    elif sub == "remote":
        if positional and positional[0] not in ("show", "get-url"):
            deny("adding or changing a remote")
    elif sub == "config":
        reads = {"--get", "--get-all", "--get-regexp", "--list", "-l", "--show-origin", "--show-scope", "--name-only"}
        if not (set(args) & reads or (positional and positional[0] in ("get", "list"))):
            deny("changing git config (it can run commands or redirect pushes)")
    elif sub == "diff":
        if any(is_prefix(a, ["no-index"], 4) for a in longs):
            deny("git diff --no-index (it reads files outside git)")
    elif sub == "add":
        if any(is_prefix(a, ["force"], 3) for a in longs) or "f" in shorts:
            deny("adding an ignored file by force")
    elif sub in ("fetch", "pull", "ls-remote", "clone"):
        if sub == "ls-remote" and "u" in shorts:
            deny("ls-remote -u (runs a program)")
        if positional and positional[0] not in ("origin",) and sub != "clone":
            deny(f"git {sub} from a remote other than origin")
        for a in positional[1:]:
            if ":" in a and MAIN_REF.match(a) and not (a == "main:main" and positional[0] == "origin"):
                deny("fetch into main")
    return sub


def check_gh(tokens):
    if not tokens:
        return
    sub = tokens[0]
    rest = tokens[1:]
    action = rest[0] if rest else ""
    for k, a in enumerate(tokens):
        value = None
        if a in ("-R", "--repo") and k + 1 < len(tokens):
            value = tokens[k + 1]
        elif a.startswith("--repo="):
            value = a.split("=", 1)[1]
        if value is not None and re.sub(r"^(https?://)?(github\.com/)?", "", value).removesuffix(".git") not in REPOS:
            deny("gh on a repository outside this project")
        if a in ("-F", "--body-file") and sub == "pr" and k + 1 < len(tokens):
            if BODY_DIR not in tokens[k + 1].replace("\\", "/").lower():
                deny("pull request body files come only from the scratchpad")
        elif a.startswith("--body-file=") and BODY_DIR not in a.replace("\\", "/").lower():
            deny("pull request body files come only from the scratchpad")
    if sub in GH_DENIED:
        deny(f"gh {sub} (secrets, keys, gists, rulesets, workflows, aliases, releases)")
    if sub == "pr" and action in ("merge", "close", "ready"):
        deny("merging or closing a pull request (Juani decides)")
    if sub == "pr" and action == "review" and any(a in ("--approve", "-a") for a in rest):
        deny("approving a pull request (Juani decides)")
    if sub == "repo" and action in ("delete", "rename", "archive", "unarchive", "sync", "fork", "set-default"):
        deny("deleting, renaming, archiving or syncing a repository")
    if sub == "repo" and action == "edit" and any(
            re.match(r"--(visibility|accept-visibility-change|default-branch|template|enable-|allow-)", a) for a in rest):
        deny("changing repository visibility or settings that protect main")
    if sub == "auth" and (action in ("token", "refresh", "login", "logout", "setup-git", "switch")
                          or any(a in ("--show-token", "-t") for a in rest)):
        deny("showing or changing the GitHub token")
    if sub == "config" and action == "set":
        deny("changing gh config")
    if sub == "api":
        joined = " ".join(rest)
        if re.search(r"(-X\s*|--method[=\s]+)(POST|PUT|PATCH|DELETE)\b", joined, re.I) or re.search(
                r"(^|\s)(-f|-F|--field|--raw-field|--input|graphql)(\s|=|$)", joined):
            deny("write call to the GitHub API")


def segments(command):
    for part in re.split(r"&&|\|\||[;|&\n()]", command):
        tokens = part.split()
        while tokens and re.fullmatch(r"\w+=\S*", tokens[0]):
            tokens = tokens[1:]
        if tokens:
            yield tokens


def check(payload):
    tool_input = payload.get("tool_input") or {}
    raw = tool_input.get("command")
    if not isinstance(raw, str):
        deny("no command to check")
    variants = [normalize(raw, slash=False), normalize(raw, slash=True)]
    if any(ENV_FILE.search(v) for v in variants):
        deny("the command mentions a .env file; agents never read or move it")
    if re.search(r"(^|[;|]|(?<!&)&)\s*&\s*[($'\"]|(^|[;|\n])\s*&\s*[($'\"]", strip_heredocs(raw)):
        deny("a call operator (&) on a built or quoted command; call the program by name")
    mentions = any(re.search(r"(\b|[/\\])(git|gh)(\.exe)?\b", v, re.I) for v in variants + [raw])
    if not mentions:
        allow()
    if WRAPPER.search(MESSAGE_ARGS.sub(r"\1 MSG", strip_heredocs(raw))):
        deny("git or gh inside a shell wrapper or call operator (bash -c, eval, source, xargs, &); run it directly")
    if INLINE_CODE.search(raw) and GIT_STRING.search(raw):
        deny("inline code that runs git or gh; run git directly")
    if any(re.search(r"\bGIT_[A-Z_]+=|(^|[;&|]\s*)env\s", v) for v in variants):
        deny("git environment variables or env prefixes")

    repos = set()
    cwd = payload.get("cwd") or ROOT
    writes = False
    on_main_ok = False
    for v in variants:
        for tokens in segments(v):
            k = 0
            while k < len(tokens) - 1 and tokens[k].lower() in PREFIXES:
                k += 1
            t = tokens[k]
            if EXPANSION.match(t):
                deny("a command word built from a variable next to git or gh")
            if not (is_git(t) or is_gh(t)):
                continue
            rest = tokens[k + 1:]
            if EXPANSION.search(" ".join(rest)):
                deny("shell variables or expansions inside a git or gh command")
            if is_git(t):
                sub = check_git(rest, repos, cwd)
                if sub in ("commit", "push", "cherry-pick", "revert", "pull", "stash", "reset", "restore", "mv", "rm", "tag"):
                    writes = True
                    if sub == "pull" and "--ff-only" in rest:
                        on_main_ok = True
            else:
                check_gh(rest)
    if not writes:
        allow()

    if re.search(r"\b(checkout|switch)\b[^;&|\n]*\smain\b[^\n]*(commit|push|cherry-pick|pull)", variants[0]):
        deny("switching to main and writing in the same command; switch branches in its own call")
    repos.add(os.path.abspath(cwd))
    if re.search(r"\b(cd|pushd|Push-Location|Set-Location|sl)\s+\S*content\b", variants[1], re.I):
        repos.add(CONTENT)
    for repo in [r for r in repos if git(r, "rev-parse", "--git-dir")]:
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
            first = git(repo, "log", "--reverse", "--format=%ct", f"{base}..HEAD").split("\n")[0]
            hours = (time.time() - int(first)) / 3600 if first.isdigit() else 0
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
