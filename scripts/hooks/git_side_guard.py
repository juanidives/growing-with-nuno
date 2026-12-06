"""Git-side guard: runs inside git as hooks of both repositories (decision 0004).

It works however git is launched (any shell, any spelling, any tool), so it backs up git_guard.py.
Installed by Juani with: py -3 scripts/hooks/install_git_hooks.py
Agents never edit .git/; a change here takes effect only when Juani installs it again.

pre-commit:            refuses a commit on main, a staged .env file and a staged line that looks like a secret key.
pre-push:              refuses a push to any repository but this clone's own, to main, to a tag, a deletion and a
                       non-fast-forward push. The installer passes the clone's own repository name.
reference-transaction: refuses any move of the local main except to a commit that is on origin/main
                       (git pull --ff-only and git fetch origin main:main still work), and deleting it.
Bypass for Juani only, in an emergency: --no-verify on commit and push (the agents' guard denies it).
"""
import re
import subprocess
import sys

OWNER = "juanidives"
NAMES = {"growing-with-nuno", "growing-with-nuno-content"}
KEY = re.compile(r"(sk-(proj-|ant-|or-)?[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}"
                 r"|AIza[0-9A-Za-z_-]{30,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[abpr]-[A-Za-z0-9-]{10,})")


def git(*args):
    out = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return out.returncode, out.stdout.strip()


def zero(sha):
    return set(sha) == {"0"}


def refuse(message):
    print(f"[git-side guard] {message}", file=sys.stderr)
    sys.exit(1)


def pre_commit():
    _, branch = git("rev-parse", "--abbrev-ref", "HEAD")
    if branch in ("main", "HEAD", ""):
        refuse(f"commit on '{branch or 'unknown'}' refused; work on a branch (decision 0004)")
    _, names = git("diff", "--cached", "--name-only")
    bad = [n for n in names.splitlines() if re.search(r"(^|/)\.env($|\.)", n) and not n.endswith(".env.example")]
    if bad:
        refuse(f"secrets file staged: {', '.join(bad)}")
    _, diff = git("diff", "--cached", "-U0", "--no-color")
    added = "\n".join(l for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++"))
    if KEY.search(added):
        refuse("a staged line looks like a secret key; remove it and rotate the key")


def pre_push(expected, remote, url):
    if expected not in NAMES:
        refuse(f"hook installed without this clone's repository name ('{expected}'); reinstall it")
    own = rf"(https://github\.com/|git@github\.com:|ssh://git@github\.com/){OWNER}/{re.escape(expected)}(\.git)?/?"
    if not re.fullmatch(own, url or "", re.I):
        refuse(f"push to '{remote}' ({url}) refused; this clone pushes only to {OWNER}/{expected}")
    for line in sys.stdin.read().splitlines():
        parts = line.split()
        if len(parts) != 4:
            continue
        local_ref, local_sha, remote_ref, remote_sha = parts
        if remote_ref in ("refs/heads/main", "main"):
            refuse("push to main refused; open a pull request (decision 0004)")
        if remote_ref.startswith("refs/tags/"):
            refuse("pushing tags is refused")
        if zero(local_sha):
            refuse(f"deleting {remote_ref} refused; Juani deletes branches")
        if not zero(remote_sha):
            rc, _ = git("merge-base", "--is-ancestor", remote_sha, local_sha)
            if rc != 0:
                refuse(f"non-fast-forward push to {remote_ref} refused (history rewrite or unknown remote state)")


def reference_transaction(state):
    updates = [line.split() for line in sys.stdin.read().splitlines() if len(line.split()) == 3]
    if state != "prepared":
        return
    fetched = {new for old, new, ref in updates if ref == "refs/remotes/origin/main"}
    for old, new, ref in updates:
        if ref != "refs/heads/main":
            continue
        if zero(new):
            refuse("deleting main refused")
        if new in fetched:
            continue
        rc, _ = git("merge-base", "--is-ancestor", new, "refs/remotes/origin/main")
        if rc != 0:
            refuse("main moves only to commits that are on origin/main; work on a branch (decision 0004)")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    args = sys.argv[2:] + [""] * 3
    try:
        if mode == "pre-commit":
            pre_commit()
        elif mode == "pre-push":
            pre_push(args[0], args[1], args[2])
        elif mode == "reference-transaction":
            reference_transaction(args[0])
        else:
            refuse(f"unknown mode '{mode}'")
    except SystemExit:
        raise
    except Exception as e:  # fail closed
        refuse(f"guard error ({type(e).__name__}: {e})")


if __name__ == "__main__":
    main()
