"""Cases for git_side_guard.py, in a throwaway repository under the system temp folder (never the project).

Usage: py -3 scripts/hooks/test_git_side_guard.py (exit 1 on a failure).
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GUARD = os.path.join(HERE, "git_side_guard.py")
ZERO = "0" * 40
GOOD_URL = "https://github.com/juanidives/growing-with-nuno-content.git"


def run(repo, *args, stdin=None):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, input=stdin)


def side(repo, *args, stdin=""):
    return subprocess.run([sys.executable, GUARD, *args], cwd=repo, capture_output=True, text=True, input=stdin)


def main():
    bad = 0
    tmp = tempfile.mkdtemp(prefix="guard-test-")
    try:
        repo = os.path.join(tmp, "r")
        run(tmp, "init", "-q", "-b", "main", repo)
        run(repo, "config", "user.email", "test@example.com")
        run(repo, "config", "user.name", "test")
        with open(os.path.join(repo, "a.txt"), "w") as f:
            f.write("a\n")
        run(repo, "add", "a.txt")
        base = run(repo, "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "base")
        first = run(repo, "rev-parse", "HEAD").stdout.strip()

        def expect(label, result, ok):
            nonlocal bad
            if (result.returncode == 0) != ok:
                bad += 1
                print(("SHOULD PASS: " if ok else "SHOULD REFUSE: ") + label, result.stderr.strip())

        expect("pre-commit on main", side(repo, "pre-commit"), False)
        run(repo, "switch", "-q", "-c", "sys/x")
        expect("pre-commit on a branch", side(repo, "pre-commit"), True)
        with open(os.path.join(repo, ".env"), "w") as f:
            f.write("X=1\n")
        run(repo, "add", "-f", ".env")
        expect("staged secrets file", side(repo, "pre-commit"), False)
        run(repo, "rm", "-q", "--cached", ".env")
        with open(os.path.join(repo, "k.txt"), "w") as f:
            f.write("key = ghp_" + "a" * 36 + "\n")
        run(repo, "add", "k.txt")
        expect("staged key-like line", side(repo, "pre-commit"), False)
        run(repo, "rm", "-q", "--cached", "k.txt")

        with open(os.path.join(repo, "b.txt"), "w") as f:
            f.write("b\n")
        run(repo, "add", "b.txt")
        run(repo, "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "b")
        second = run(repo, "rev-parse", "HEAD").stdout.strip()

        line = lambda local, remote_ref, remote_sha: f"refs/heads/sys/x {local} {remote_ref} {remote_sha}\n"
        expect("push new branch", side(repo, "pre-push", "origin", GOOD_URL, stdin=line(second, "refs/heads/sys/x", ZERO)), True)
        expect("push fast-forward", side(repo, "pre-push", "origin", GOOD_URL, stdin=line(second, "refs/heads/sys/x", first)), True)
        expect("push to main", side(repo, "pre-push", "origin", GOOD_URL, stdin=line(second, "refs/heads/main", first)), False)
        expect("push to a tag", side(repo, "pre-push", "origin", GOOD_URL, stdin=line(second, "refs/tags/v1", ZERO)), False)
        expect("delete a branch", side(repo, "pre-push", "origin", GOOD_URL, stdin=line(ZERO, "refs/heads/sys/x", first)), False)
        expect("non-fast-forward", side(repo, "pre-push", "origin", GOOD_URL, stdin=line(first, "refs/heads/sys/x", second)), False)
        expect("unknown remote state", side(repo, "pre-push", "origin", GOOD_URL, stdin=line(second, "refs/heads/sys/x", "f" * 40)), False)
        expect("push to another repository", side(repo, "pre-push", "x", "https://github.com/someone/x.git", stdin=line(second, "refs/heads/sys/x", ZERO)), False)
        expect("unknown mode", side(repo, "post-commit"), False)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("failures:", bad)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
