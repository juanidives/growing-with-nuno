"""Check that the installed guards match the ones in this repository. Read-only.

Usage: py -3 scripts/hooks/test_installed.py (exit 1 when Juani must run install_guards.py again).
The project manager runs it at the start of every session.
"""
import filecmp
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
GUARD_DIR = os.path.join(os.path.expanduser("~"), ".guards", "growing-with-nuno")


def hooks_dir(repo):
    out = subprocess.run(["git", "-C", repo, "rev-parse", "--git-path", "hooks"], capture_output=True, text=True)
    path = out.stdout.strip()
    return path if os.path.isabs(path) else os.path.join(repo, path)


def main():
    pairs = [(os.path.join(HERE, n), os.path.join(GUARD_DIR, n)) for n in ("git_guard.py", "retro_check.py")]
    for repo in (ROOT, os.path.join(ROOT, "content")):
        hooks = hooks_dir(repo)
        pairs.append((os.path.join(HERE, "git_side_guard.py"), os.path.join(hooks, "git_side_guard.py")))
        for hook in ("pre-commit", "pre-push", "reference-transaction"):
            if not os.path.exists(os.path.join(hooks, hook)):
                pairs.append((hook, os.path.join(hooks, hook)))
    stale = [installed for source, installed in pairs
             if not os.path.exists(installed) or not os.path.exists(source) or not filecmp.cmp(source, installed, shallow=False)]
    if stale:
        print("out of date or missing (Juani: py -3 scripts/hooks/install_guards.py):")
        for path in stale:
            print("  " + path)
        sys.exit(1)
    print("installed guards: up to date")


if __name__ == "__main__":
    main()
