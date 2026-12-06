"""Cases for git_side_guard.py, in throwaway repositories under the system temp folder (never the project).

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
NAME = "growing-with-nuno-content"
GOOD_URL = f"https://github.com/juanidives/{NAME}.git"
OFF = ("-c", "core.hooksPath=/dev/null")


def run(repo, *args, stdin=None):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, input=stdin)


def side(repo, *args, stdin=""):
    return subprocess.run([sys.executable, GUARD, *args], cwd=repo, capture_output=True, text=True, input=stdin)


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def install(hooks):
    """Same wrappers as install_git_hooks.py, but with this Python and this guard."""
    os.makedirs(hooks, exist_ok=True)
    py, guard = sys.executable.replace("\\", "/"), GUARD.replace("\\", "/")
    for hook, args in (("pre-commit", "pre-commit"), ("pre-push", f"pre-push {NAME}"),
                       ("reference-transaction", "reference-transaction")):
        write(os.path.join(hooks, hook), f'#!/bin/sh\nexec "{py}" "{guard}" {args} "$@"\n')
        os.chmod(os.path.join(hooks, hook), 0o755)


def commit(repo, name):
    write(os.path.join(repo, name), name + "\n")
    run(repo, "add", name)
    run(repo, *OFF, "commit", "-q", "-m", name)
    return run(repo, "rev-parse", "HEAD").stdout.strip()


def main():
    bad = 0
    tmp = tempfile.mkdtemp(prefix="guard-test-")

    def expect(label, result, ok):
        nonlocal bad
        if (result.returncode == 0) != ok:
            bad += 1
            print(("SHOULD PASS: " if ok else "SHOULD REFUSE: ") + label, result.stderr.strip())

    try:
        origin = os.path.join(tmp, "o.git")
        repo = os.path.join(tmp, "r")
        other = os.path.join(tmp, "other")
        run(tmp, "init", "-q", "--bare", "-b", "main", origin)
        run(tmp, "init", "-q", "-b", "main", repo)
        for r in (repo,):
            run(r, "config", "user.email", "test@example.com")
            run(r, "config", "user.name", "test")
        first = commit(repo, "a.txt")
        run(repo, "remote", "add", "origin", origin)
        run(repo, *OFF, "push", "-q", "origin", "main")
        run(repo, *OFF, "fetch", "-q", "origin")

        # pre-commit
        expect("pre-commit on main", side(repo, "pre-commit"), False)
        run(repo, *OFF, "switch", "-q", "-c", "sys/x")
        expect("pre-commit on a branch", side(repo, "pre-commit"), True)
        write(os.path.join(repo, ".env"), "X=1\n")
        run(repo, "add", "-f", ".env")
        expect("staged secrets file", side(repo, "pre-commit"), False)
        run(repo, "rm", "-q", "--cached", ".env")
        write(os.path.join(repo, "k.txt"), "key = ghp_" + "a" * 36 + "\n")
        run(repo, "add", "k.txt")
        expect("staged key-like line", side(repo, "pre-commit"), False)
        run(repo, "rm", "-q", "--cached", "k.txt")
        second = commit(repo, "b.txt")

        # pre-push
        line = lambda local, remote_ref, remote_sha: f"refs/heads/sys/x {local} {remote_ref} {remote_sha}\n"
        push = lambda url, stdin, name=NAME: side(repo, "pre-push", name, "origin", url, stdin=stdin)
        new = line(second, "refs/heads/sys/x", ZERO)
        expect("push new branch", push(GOOD_URL, new), True)
        expect("push over ssh", push(f"git@github.com:juanidives/{NAME}.git", new), True)
        expect("push fast-forward", push(GOOD_URL, line(second, "refs/heads/sys/x", first)), True)
        expect("push to main", push(GOOD_URL, line(second, "refs/heads/main", first)), False)
        expect("push to a tag", push(GOOD_URL, line(second, "refs/tags/v1", ZERO)), False)
        expect("delete a branch", push(GOOD_URL, line(ZERO, "refs/heads/sys/x", first)), False)
        expect("non-fast-forward", push(GOOD_URL, line(first, "refs/heads/sys/x", second)), False)
        expect("unknown remote state", push(GOOD_URL, line(second, "refs/heads/sys/x", "f" * 40)), False)
        expect("push to another repository", push("https://github.com/someone/x.git", new), False)
        expect("private clone pushing to the public repository",
               push("https://github.com/juanidives/growing-with-nuno.git", new), False)
        expect("prefixed host", push(f"https://attacker.example/github.com/juanidives/{NAME}.git", new), False)
        expect("local path", push(f"C:/temp/github.com/juanidives/{NAME}", new), False)
        expect("hook without a repository name", push(GOOD_URL, new, name=""), False)
        expect("unknown mode", side(repo, "post-commit"), False)

        # reference-transaction, with real git operations and the hooks installed
        install(os.path.join(tmp, "hooks"))
        run(repo, "config", "core.hooksPath", os.path.join(tmp, "hooks").replace("\\", "/"))
        run(tmp, "clone", "-q", origin, other)
        run(other, "config", "user.email", "test@example.com")
        run(other, "config", "user.name", "test")
        merged = commit(other, "c.txt")
        run(other, *OFF, "push", "-q", "origin", "main")

        expect("fetch origin main:main from a branch", run(repo, "fetch", "-q", "origin", "main:main"), True)
        expect("move main to a commit not on origin", run(repo, "branch", "-f", "main", second), False)
        expect("delete main", run(repo, "update-ref", "-d", "refs/heads/main"), False)
        expect("move a work branch", run(repo, "branch", "-f", "sys/y", second), True)
        run(repo, "switch", "-q", "main")
        merged2 = commit(other, "d.txt")
        run(other, *OFF, "push", "-q", "origin", "main")
        expect("pull --ff-only on main", run(repo, "pull", "-q", "--ff-only", "origin", "main"), True)
        expect("cherry-pick on main", run(repo, "cherry-pick", second), False)
        expect("commit on main", run(repo, "commit", "-q", "--allow-empty", "-m", "x"), False)
        if run(repo, "rev-parse", "main").stdout.strip() != merged2:
            bad += 1
            print("SHOULD BE: main at the merged commit after pull", merged)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("failures:", bad)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
