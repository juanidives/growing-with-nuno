"""Install the git-side guard into .git/hooks of both repositories. Juani runs it; agents never write to .git/.

Usage: py -3 scripts/hooks/install_git_hooks.py
Run it again after any change to git_side_guard.py (it is copied, not linked, so an agent cannot change it in place).
It refuses to install when core.hooksPath is set (git would ignore .git/hooks), and checks itself at the end.
"""
import os
import re
import shutil
import stat
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REPOS = [(ROOT, "growing-with-nuno"), (os.path.join(ROOT, "content"), "growing-with-nuno-content")]
WRAPPER = '#!/bin/sh\nexec py -3 "$(dirname "$0")/git_side_guard.py" {args} "$@"\n'


def git(repo, *args):
    out = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    return out.returncode, out.stdout.strip()


def main():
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
        print(f"installed: {name} (origin {origin})")

    failed = False
    for repo, name, origin, hooks in plan:
        other = "growing-with-nuno" if name.endswith("-content") else "growing-with-nuno-content"
        wrong = f"https://github.com/juanidives/{other}.git"
        check = subprocess.run([sys.executable, os.path.join(hooks, "git_side_guard.py"), "pre-push", name, "origin", wrong],
                               cwd=repo, input="", capture_output=True, text=True)
        ok = check.returncode != 0
        failed |= not ok
        print(f"check {name}: push to the other repository {'refused (good)' if ok else 'ALLOWED (bad)'}")
    if failed:
        sys.exit("the self-check failed; tell the project manager")
    print("done.")


if __name__ == "__main__":
    main()
