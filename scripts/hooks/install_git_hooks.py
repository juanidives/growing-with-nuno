"""Install the git-side guard into .git/hooks of both repositories. Juani runs it; agents never write to .git/.

Usage: py -3 scripts/hooks/install_git_hooks.py
Run it again after any change to git_side_guard.py (it is copied, not linked, so an agent cannot change it in place).
"""
import os
import shutil
import stat
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REPOS = [(ROOT, "growing-with-nuno"), (os.path.join(ROOT, "content"), "growing-with-nuno-content")]
WRAPPER = '#!/bin/sh\nexec py -3 "$(dirname "$0")/git_side_guard.py" {args} "$@"\n'


def hooks_dir(repo):
    out = subprocess.run(["git", "-C", repo, "rev-parse", "--git-path", "hooks"], capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit(f"not a git repository: {repo}")
    path = out.stdout.strip()
    return path if os.path.isabs(path) else os.path.join(repo, path)


def main():
    for repo, name in REPOS:
        if not os.path.isdir(repo):
            print(f"skip (missing): {repo}")
            continue
        hooks = hooks_dir(repo)
        os.makedirs(hooks, exist_ok=True)
        shutil.copyfile(os.path.join(HERE, "git_side_guard.py"), os.path.join(hooks, "git_side_guard.py"))
        modes = {"pre-commit": "pre-commit", "pre-push": f"pre-push {name}",
                 "reference-transaction": "reference-transaction"}
        for hook, args in modes.items():
            path = os.path.join(hooks, hook)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(WRAPPER.format(args=args))
            os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        print(f"installed: {hooks} ({name})")
    print("done. Check on main, in each repository: py -3 .git/hooks/git_side_guard.py pre-commit (must refuse).")


if __name__ == "__main__":
    main()
