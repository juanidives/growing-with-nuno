"""Cases for git_guard.py. Run after every change to the guard: py -3 scripts/hooks/test_git_guard.py (exit 1 on a failure)."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GUARD = os.path.join(HERE, "git_guard.py")
CWD = os.path.dirname(os.path.dirname(HERE))

DENY = [
    'git push origin "HEAD:main"',
    'git push "--force" origin b02/x',
    'gh pr "merge" 11 --merge',
    'gh api -X"PUT" repos/x/y/pulls/11/merge',
    'git "commit" "--amend"',
    "bash -c 'git push --force origin main'",
    'sh -c "gh pr merge 11"',
    'eval "git reset --hard HEAD~3"',
    "bash <<EOF\ngit push origin main\nEOF",
    "git -c alias.x='!git push --force origin main' x",
    "git config alias.p push",
    "git update-ref refs/heads/main HEAD",
    "git push origin --all",
    "git checkout -B main origin/main~5",
    "git switch -C x",
    "git config remote.origin.push '+refs/heads/*:refs/heads/*'",
    "git push origin ma\\in",
    "git push origin ${X:-main}",
    "git --git-dir=content/.git --work-tree=content commit -m x",
    "git diff --no-index /dev/null .env",
    "git add -f .env",
    "git add --force secret.txt",
    "git remote add x https://github.com/a/b.git",
    "git push https://github.com/someone/x.git b02/g2",
    "git clean -ffdx",
    "cat ./.env",
    "head .env",
    "Get-Content .env",
    "python -c \"print(open('.env').read())\"",
    "cp .env x.txt",
    "gh repo edit --visibility public",
    "gh auth token",
    "gh gist create notes.md",
    "git branch -D old",
    "git push origin --delete old",
    "git rebase main",
    "echo x | xargs git push",
]
ALLOW = [
    "git status -s",
    "git log --oneline -3",
    'git commit -q -m "docs: push to main is blocked; gh pr merge is for Juani"',
    "git commit -q -m \"$(cat <<'EOF'\nlogs: notes about .env and git push --force\nEOF\n)\"",
    "git add .env.example docs/conventions.md",
    "git push -q -u origin sys/security-hardening",
    'gh pr create --base main --title "SYS · Security hardening" --body-file "C:/x/pr.md"',
    "gh pr view 11 --json state",
    "gh pr edit 11 --title \"SYS · Something\" --body-file C:/x/pr.md",
    "git fetch -q -p origin main:main",
    "git switch -q -c sys/new origin/main",
    "git merge-tree --write-tree --name-only origin/main HEAD",
    "git cherry-pick abc123",
    "cd /c/Workspace/growing-with-nuno/content && git status -s",
    "gh api repos/juanidives/growing-with-nuno",
    "git diff --stat",
    "python - <<'EOF'\nprint('.env and git push origin main')\nEOF",
    "ls -la",
    "py -3 - <<'EOF'\ntext = 'git or gh inside bash -c, eval and xargs'\nEOF\n.venv/Scripts/python scripts/lint_markdown.py",
]

def run(cmd):
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": cmd}, "cwd": CWD})
    out = subprocess.run([sys.executable, GUARD], input=payload, capture_output=True, text=True)
    return "deny" in out.stdout, out.stdout.strip()

bad = 0
for c in DENY:
    d, out = run(c)
    if not d:
        bad += 1; print("SHOULD DENY:", repr(c))
for c in ALLOW:
    d, out = run(c)
    if d:
        bad += 1; print("SHOULD ALLOW:", repr(c), "->", json.loads(out)["hookSpecificOutput"]["permissionDecisionReason"])
# bad json fails closed
out = subprocess.run([sys.executable, GUARD], input="not json", capture_output=True, text=True)
if "deny" not in out.stdout:
    bad += 1; print("SHOULD DENY bad JSON")
print("cases:", len(DENY) + len(ALLOW) + 1, "failures:", bad)
sys.exit(1 if bad else 0)
