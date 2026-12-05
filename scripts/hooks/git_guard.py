"""PreToolUse hook for Bash: enforce the branch and pull request flow of decision 0004 in both repositories."""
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
    (rf"\bgit\b{S}\bpush\b{S}(\s--force\b|\s--force-with-lease\b|\s-\w*f\w*\b|\s\+\S|\s--mirror\b|\s--prune\b)", "force or mirror push"),
    (rf"\bgit\b{S}\bpush\b{S}\s(\S*:)?(refs/heads/)?{MAIN}", "push to main"),
    (rf"\bgit\b{S}\bpush\b{S}(\s--delete\b|\s-d\b|\s:\S)", "deleting a remote branch"),
    (rf"\bgit\b{S}\bbranch\b{S}\s(-d|-D|--delete)\b", "deleting a branch"),
    (rf"\bgit\b{S}\bbranch\b{S}\s(-f|--force)\b", "moving a branch by force"),
    (rf"\bgit\b{S}\btag\b{S}\s(-d|--delete)\b", "deleting a tag"),
    (rf"\bgit\b{S}\breset\b{S}--hard\b", "reset --hard"),
    (rf"\bgit\b{S}\brebase\b", "rebase"),
    (rf"\bgit\b{S}\bcommit\b{S}--amend\b", "commit --amend"),
    (rf"\bgit\b{S}\b(filter-branch|filter-repo)\b", "rewriting history"),
    (rf"\bgit\b{S}\bupdate-ref\b{S}\s-d\b", "deleting a ref"),
    (rf"\bgh\b{S}\bpr\b{S}\b(merge|close)\b", "merging or closing a pull request (Juani decides)"),
    (rf"\bgh\b{S}\bpr\b{S}\breview\b{S}(--approve|-a\b)", "approving a pull request (Juani decides)"),
    (rf"\bgh\b{S}\brepo\b{S}\bdelete\b", "deleting a repository"),
    (rf"\bgh\b{S}\bauth\b{S}\b(token\b|status\b{S}(--show-token|\s-t\b))", "showing the GitHub token"),
    (rf"\bgh\b{S}\bapi\b{S}(\s-X\s*|\s--method[=\s]+)(POST|PUT|PATCH|DELETE)\b", "write call to the GitHub API"),
    (rf"\bgh\b{S}\bapi\b{S}(\s-f\b|\s-F\b|\s--field\b|\s--raw-field\b|\s--input\b|\sgraphql\b)", "write call to the GitHub API"),
]


def strip_text(command):
    """Remove heredoc bodies and quoted strings so commit messages never look like commands."""
    command = re.sub(r"<<-?\s*['\"]?(\w+)['\"]?.*?\n.*?\n\1\b", "<<HEREDOC", command, flags=re.S)
    command = re.sub(r"'[^']*'", "''", command)
    return re.sub(r'"(\\.|[^"\\])*"', '""', command)


def deny(reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": f"Blocked by decision 0004: {reason}.",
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
    if re.search(r"(\bcd\s+\S*content\b|-C\s+\S*content\b)", command):
        repos.add(CONTENT)
    return [r for r in repos if git(r, "rev-parse", "--git-dir")]


def has_pull_request(repo, branch):
    try:
        out = subprocess.run(["gh", "pr", "list", "--head", branch, "--state", "open", "--json", "number"],
                             cwd=repo, capture_output=True, text=True, timeout=30)
        return out.returncode == 0 and out.stdout.strip() not in ("", "[]")
    except (OSError, subprocess.SubprocessError):
        return False


def main():
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        return
    raw = (payload.get("tool_input") or {}).get("command", "")
    if not re.search(r"\b(git|gh)\b", raw):
        return
    command = strip_text(raw)
    for pattern, reason in FORBIDDEN:
        if re.search(pattern, command):
            deny(reason)

    writes = re.search(rf"\bgit\b{S}\b(commit|push|merge|cherry-pick|revert|pull|am|apply)\b", command)
    if not writes:
        return
    if re.search(rf"\bgit\b{S}\b(checkout|switch)\b{S}\s{MAIN}", command):
        deny("switching to main and writing in the same command; switch branches in its own call")
    for repo in repos_for(command, payload.get("cwd")):
        branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD")
        if branch in ("main", "HEAD"):
            if re.fullmatch(rf"\s*(cd\s+\S+\s*&&\s*)?git\b{S}\bpull\b{S}--ff-only\b{S}", command):
                continue
            deny(f"writing while on '{branch}' in {os.path.basename(repo)}; create a branch first "
                 "(on main only 'git pull --ff-only' is allowed)")
        if re.search(rf"\bgit\b{S}\bcommit\b", command):
            base = "origin/main" if git(repo, "rev-parse", "--verify", "origin/main") else "main"
            count = int(git(repo, "rev-list", "--count", f"{base}..HEAD") or 0)
            first = git(repo, "log", "--reverse", "--format=%ct", f"{base}..HEAD").split("\n")[0]
            hours = (time.time() - int(first)) / 3600 if first.isdigit() else 0
            if (count >= MAX_COMMITS or hours >= MAX_HOURS) and not has_pull_request(repo, branch):
                deny(f"branch '{branch}' has {count} commits over {hours:.0f} hours without a pull request; "
                     "stop and tell Juani")


if __name__ == "__main__":
    main()
