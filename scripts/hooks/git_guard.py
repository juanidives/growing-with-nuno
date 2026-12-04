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

SEG = r"[^;&|\n]*"
FORBIDDEN = [
    (rf"\bgit\b{SEG}\bpush\b{SEG}(\s--force\b|\s--force-with-lease\b|\s-f\b|\s\+\S)", "force push"),
    (rf"\bgit\b{SEG}\bpush\b{SEG}\s(\S*:)?(refs/heads/)?main\b", "push to main"),
    (rf"\bgit\b{SEG}\bpush\b{SEG}(\s--delete\b|\s-d\b|\s:\S)", "deleting a remote branch"),
    (rf"\bgit\b{SEG}\bbranch\b{SEG}\s(-d|-D|--delete)\b", "deleting a branch"),
    (rf"\bgit\b{SEG}\breset\b{SEG}--hard\b", "reset --hard"),
    (rf"\bgit\b{SEG}\brebase\b", "rebase"),
    (rf"\bgit\b{SEG}\bcommit\b{SEG}--amend\b", "commit --amend"),
    (r"\bgit\b[^;&|\n]*\b(filter-branch|filter-repo)\b", "rewriting history"),
    (rf"\bgit\b{SEG}\bupdate-ref\b{SEG}\s-d\b", "deleting a ref"),
    (r"\bgh\s+pr\s+merge\b", "merging a pull request (Juani merges)"),
    (r"\bgh\s+repo\s+delete\b", "deleting a repository"),
    (r"\bgh\s+auth\s+(token|status\b[^;&|\n]*(--show-token|-t\b))", "showing the GitHub token"),
    (rf"\bgh\s+api\b{SEG}(\s-X\s*|\s--method[=\s]+)(POST|PUT|PATCH|DELETE)\b", "write call to the GitHub API"),
]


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
    if re.search(r"(\bcd\s+[\"']?\S*content\b|-C\s+[\"']?\S*content\b)", command):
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
    command = (payload.get("tool_input") or {}).get("command", "")
    if not re.search(r"\b(git|gh)\b", command):
        return
    for pattern, reason in FORBIDDEN:
        if re.search(pattern, command):
            deny(reason)

    commits = re.search(rf"\bgit\b{SEG}\bcommit\b", command)
    pushes = re.search(rf"\bgit\b{SEG}\bpush\b", command)
    if not (commits or pushes):
        return
    for repo in repos_for(command, payload.get("cwd")):
        branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD")
        if branch in ("main", "HEAD"):
            deny(f"commit or push while on '{branch}' in {os.path.basename(repo)}; create a branch first")
        if commits:
            base = "origin/main" if git(repo, "rev-parse", "--verify", "origin/main") else "main"
            count = int(git(repo, "rev-list", "--count", f"{base}..HEAD") or 0)
            first = git(repo, "log", "--reverse", "--format=%ct", f"{base}..HEAD").split("\n")[0]
            hours = (time.time() - int(first)) / 3600 if first.isdigit() else 0
            if (count >= MAX_COMMITS or hours >= MAX_HOURS) and not has_pull_request(repo, branch):
                deny(f"branch '{branch}' has {count} commits over {hours:.0f} hours without a pull request; "
                     "stop and tell Juani")


if __name__ == "__main__":
    main()
