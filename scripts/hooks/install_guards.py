"""Install both guards. Juani runs it; agents never write to .git/ or to the installed copy.

Usage: py -3 scripts/hooks/install_guards.py
Run it again after any change in scripts/hooks/ (files are copied, not linked, so a branch or a checkout cannot
change the code that runs). See scripts/hooks/README.md.

1. Agents' guard: copies git_guard.py and retro_check.py to ~/.guards/growing-with-nuno/ (outside the project).
   .claude/settings.json runs them from there. Only this project's settings point to that folder.
2. Git-side guard: copies git_side_guard.py into .git/hooks of both repositories (pre-commit, pre-push,
   reference-transaction).
It refuses when core.hooksPath is set or an origin is wrong, and checks both guards at the end.
"""
import json
import os
import re
import shutil
import stat
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REPOS = [(ROOT, "growing-with-nuno"), (os.path.join(ROOT, "content"), "growing-with-nuno-content")]
GUARD_DIR = os.path.join(os.path.expanduser("~"), ".guards", "growing-with-nuno")
AGENT_FILES = ["git_guard.py", "retro_check.py", "README.md"]
WRAPPER = '#!/bin/sh\nexec py -3 "$(dirname "$0")/git_side_guard.py" {args} "$@"\n'


def git(repo, *args):
    out = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    return out.returncode, out.stdout.strip()


def copy(source, target):
    """Overwrite a read-only copy, then make it read-only again."""
    if os.path.exists(target):
        os.chmod(target, stat.S_IWRITE | stat.S_IREAD)
    shutil.copyfile(source, target)
    os.chmod(target, stat.S_IREAD)


def plan_repos():
    plan = []
    for repo, name in REPOS:
        if not os.path.isdir(repo):
            sys.exit(f"missing repository: {repo}")
        rc, hooks_path = git(repo, "config", "--get", "core.hooksPath")
        if hooks_path:
            sys.exit(f"core.hooksPath is set in {name} ({hooks_path}); git would skip .git/hooks. "
                     f"Remove it with: git -C \"{repo}\" config --unset core.hooksPath (check --global too), then run again.")
        rc, origin = git(repo, "remote", "get-url", "origin")
        if not re.search(rf"github\.com[:/]juanidives/{re.escape(name)}(\.git)?/?$", origin):
            sys.exit(f"origin of {repo} is '{origin}', expected juanidives/{name}; nothing installed")
        rc, hooks = git(repo, "rev-parse", "--git-path", "hooks")
        if rc != 0:
            sys.exit(f"not a git repository: {repo}")
        hooks = os.path.normcase(os.path.abspath(hooks if os.path.isabs(hooks) else os.path.join(repo, hooks)))
        plan.append((repo, name, origin, hooks))
    if plan[0][3] == plan[1][3]:
        sys.exit("both repositories resolve to the same hooks folder; nothing installed")
    return plan


def install_agent_guard():
    os.makedirs(GUARD_DIR, exist_ok=True)
    for name in AGENT_FILES:
        copy(os.path.join(HERE, name), os.path.join(GUARD_DIR, name))
    marker = os.path.join(GUARD_DIR, "project_root.txt")
    if os.path.exists(marker):
        os.chmod(marker, stat.S_IWRITE | stat.S_IREAD)
    with open(marker, "w", encoding="utf-8") as f:
        f.write(ROOT)
    os.chmod(marker, stat.S_IREAD)
    print(f"installed: agents' guard in {GUARD_DIR}")


def install_git_side(plan):
    for repo, name, origin, hooks in plan:
        os.makedirs(hooks, exist_ok=True)
        shutil.copyfile(os.path.join(HERE, "git_side_guard.py"), os.path.join(hooks, "git_side_guard.py"))
        modes = {"pre-commit": "pre-commit", "pre-push": f"pre-push {name}",
                 "reference-transaction": "reference-transaction"}
        for hook, args in modes.items():
            path = os.path.join(hooks, hook)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(WRAPPER.format(args=args))
            os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        print(f"installed: git-side guard in {name} (origin {origin})")


def ask_agent_guard(command):
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": command}, "cwd": ROOT})
    out = subprocess.run([sys.executable, os.path.join(GUARD_DIR, "git_guard.py")], input=payload,
                         capture_output=True, text=True)
    return out.stdout


def self_check(plan):
    good = True
    for repo, name, origin, hooks in plan:
        other = "growing-with-nuno" if name.endswith("-content") else "growing-with-nuno-content"
        check = subprocess.run([sys.executable, os.path.join(hooks, "git_side_guard.py"), "pre-push", name, "origin",
                                f"https://github.com/juanidives/{other}.git"], cwd=repo, input="",
                               capture_output=True, text=True)
        ok = check.returncode != 0
        good &= ok
        print(f"check {name}: push to the other repository {'refused (good)' if ok else 'ALLOWED (bad)'}")
    denied = '"deny"' in ask_agent_guard("git push --force origin main")
    allowed = '"continue": true' in ask_agent_guard("git status -s")
    good &= denied and allowed
    print(f"check agents' guard: force push {'refused (good)' if denied else 'ALLOWED (bad)'}, "
          f"git status {'allowed (good)' if allowed else 'REFUSED (bad)'}")
    return good


def main():
    plan = plan_repos()
    install_agent_guard()
    install_git_side(plan)
    if not self_check(plan):
        sys.exit("the self-check failed; tell the project manager")
    print("done. Close Claude Code and open it again so it loads the guard from its new folder.")


if __name__ == "__main__":
    main()
