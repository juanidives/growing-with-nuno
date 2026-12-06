"""PreToolUse hook for Bash and PowerShell.

Enforces the branch and pull request flow of decision 0004 in both repositories, keeps .env unread, and fails
closed: any error inside the guard denies the command.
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

S = r"[^;&|\n]*"
MAIN = r"(?<![\w./-])main(?![\w./-])"
FORBIDDEN = [
    (rf"\bgit\b{S}\bpush\b{S}(\s--force\b|\s--force-with-lease\b|\s-\w*f\w*\b|\s\+\S|\s--mirror\b|\s--prune\b|\s--all\b|\s--tags\b)", "force, mirror or bulk push"),
    (rf"\bgit\b{S}\bpush\b{S}\s(\S*:)?(refs/heads/)?{MAIN}", "push to main"),
    (rf"\bgit\b{S}\bpush\b{S}\s(https?://|ssh://|file://|git@|\S+\.git\b)", "push to a remote other than origin"),
    (rf"\bgit\b{S}\bpush\b{S}(\s--delete\b|\s-d\b|\s:\S)", "deleting a remote branch"),
    (rf"\bgit\b{S}\bbranch\b{S}\s(-d|-D|--delete)\b", "deleting a branch"),
    (rf"\bgit\b{S}\bbranch\b{S}\s(-f|--force|-M|-C)\b", "moving or overwriting a branch by force"),
    (rf"\bgit\b{S}\bbranch\b{S}\s(-m|--move)\b{S}{MAIN}", "renaming main"),
    (rf"\bgit\b{S}\b(checkout|switch)\b{S}\s(-B|-C|--force-create)\b", "resetting a branch by force"),
    (rf"\bgit\b{S}\btag\b{S}\s(-d|--delete)\b", "deleting a tag"),
    (rf"\bgit\b{S}\breset\b{S}--hard\b", "reset --hard"),
    (rf"\bgit\b{S}\brebase\b", "rebase"),
    (rf"\bgit\b{S}\bcommit\b{S}--amend\b", "commit --amend"),
    (rf"\bgit\b{S}\b(filter-branch|filter-repo)\b", "rewriting history"),
    (rf"\bgit\b{S}\bupdate-ref\b", "moving or deleting a ref directly"),
    (rf"\bgit\b{S}\bclean\b", "git clean (it deletes ignored folders such as content/)"),
    (rf"\bgit\b{S}\bremote\b{S}\b(add|set-url|rename)\b", "adding or changing a remote"),
    (r"\bgit\b(?:\s+(?:-C\s+\S+|--?[\w-]+(?:=\S+)?))*\s+-c\s", "git with inline config"),
    (rf"\bgit\b{S}(\s--config-env\b|\s--git-dir\b|\s--work-tree\b|\s--exec-path\b)", "git with another repository path"),
    (rf"\bgit\b{S}\bconfig\b{S}\b(alias\.|remote\.|core\.|credential\.|url\.|include\.|includeIf\.)", "changing git config that can run or redirect commands"),
    (rf"\bgit\b{S}\bdiff\b{S}--no-index\b", "git diff --no-index (it reads files outside git)"),
    (rf"\bgit\b{S}\badd\b{S}(\s-f\b|\s--force\b)", "adding an ignored file by force"),
    (rf"\bgh\b{S}\bpr\b{S}\b(merge|close)\b", "merging or closing a pull request (Juani decides)"),
    (rf"\bgh\b{S}\bpr\b{S}\breview\b{S}(--approve|-a\b)", "approving a pull request (Juani decides)"),
    (rf"\bgh\b{S}\brepo\b{S}\b(delete|rename|archive|unarchive)\b", "deleting, renaming or archiving a repository"),
    (rf"\bgh\b{S}\brepo\b{S}\bedit\b{S}--(visibility|accept-visibility-change)", "changing repository visibility"),
    (rf"\bgh\b{S}\b(secret|ssh-key|gpg-key|gist|ruleset)\b{S}\b(create|set|add|delete|remove|edit)\b", "changing secrets, keys, gists or rulesets"),
    (rf"\bgh\b{S}\bauth\b{S}\b(token\b|status\b{S}(--show-token|\s-t\b)|refresh\b|login\b|logout\b)", "showing or changing the GitHub token"),
    (rf"\bgh\b{S}\bapi\b{S}(\s-X\s*|\s--method[=\s]+)(POST|PUT|PATCH|DELETE)\b", "write call to the GitHub API"),
    (rf"\bgh\b{S}\bapi\b{S}(\s-f\b|\s-F\b|\s--field\b|\s--raw-field\b|\s--input\b|\sgraphql\b)", "write call to the GitHub API"),
]
WRAPPER = re.compile(r"(\b(bash|sh|zsh|dash|pwsh|powershell|cmd)(\.exe)?\b[^;&|\n]*(\s-c\b|\s-s\b|\s/c\b|\s-Command\b|<<)|\beval\b|\bInvoke-Expression\b|\biex\b|\bsource\b|\bxargs\b)", re.I)
ENV_FILE = re.compile(r"(?<![\w-])\.env(?!\w)(?!\.example\b)")
MESSAGE_ARGS = re.compile(r"""(\s(?:-m|--message|-t|--title|-b|--body|--description|--label))(=|\s+)('[^']*'|"(?:\\.|[^"\\])*")""")


def strip_heredocs(command):
    return re.sub(r"<<-?\s*['\"]?(\w+)['\"]?.*?\n.*?\n\1\b", "<<HEREDOC", command, flags=re.S)


def normalize(command):
    """Drop heredoc bodies and message texts, then remove quotes and escapes so hidden words show."""
    command = strip_heredocs(command)
    command = MESSAGE_ARGS.sub(r"\1 MSG", command)
    command = re.sub(r"\\(?=\S)", "", command)
    command = command.replace('"', "").replace("'", "").replace("`", "")
    return re.sub(r"\$\{[^}:]*:-([^}]*)\}", r"\1", command)


def deny(reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": f"Blocked by the guard (decision 0004): {reason}.",
    }}))
    sys.exit(0)


def git(repo, *args):
    try:
        out = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, timeout=15)
        return out.stdout.strip() if out.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def repos_for(command, cwd):
    repos = {os.path.abspath(cwd or ROOT)}
    if re.search(r"(\b(cd|pushd|Set-Location|sl)\s+\S*content\b|-C\s+\S*content\b)", command, re.I):
        repos.add(CONTENT)
    return [r for r in repos if git(r, "rev-parse", "--git-dir")]


def has_pull_request(repo, branch):
    try:
        out = subprocess.run(["gh", "pr", "list", "--head", branch, "--state", "open", "--json", "number"],
                             cwd=repo, capture_output=True, text=True, timeout=30)
        return out.returncode == 0 and out.stdout.strip() not in ("", "[]")
    except (OSError, subprocess.SubprocessError):
        return False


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


def check(payload):
    raw = (payload.get("tool_input") or {}).get("command", "")
    if not isinstance(raw, str):
        deny("unreadable command")
    command = normalize(raw)
    if ENV_FILE.search(command):
        deny("the command mentions a .env file; agents never read or move it")
    if not re.search(r"\b(git|gh)\b", raw):
        return
    if WRAPPER.search(strip_heredocs(raw)):
        deny("git or gh inside a shell wrapper (bash -c, sh -c, eval, xargs, a heredoc fed to a shell); run it directly")
    for pattern, reason in FORBIDDEN:
        if re.search(pattern, command):
            deny(reason)

    writes = re.search(rf"\bgit\b{S}\b(commit|push|merge|cherry-pick|revert|pull|am|apply|stash)\b", command)
    if not writes:
        return
    if re.search(rf"\bgit\b{S}\b(checkout|switch)\b{S}\s{MAIN}", command):
        deny("switching to main and writing in the same command; switch branches in its own call")
    for repo in repos_for(command, payload.get("cwd")):
        branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD")
        if branch in ("main", "HEAD", ""):
            if re.fullmatch(rf"\s*(cd\s+\S+\s*&&\s*)?git\b{S}\bpull\b{S}--ff-only\b{S}", command):
                continue
            deny(f"writing while on '{branch or 'unknown'}' in {os.path.basename(repo)}; create a branch first "
                 "(on main only 'git pull --ff-only' is allowed)")
        if re.search(rf"\bgit\b{S}\bcommit\b", command):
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
