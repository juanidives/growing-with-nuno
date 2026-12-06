"""Git-side guard: runs inside git as the pre-commit and pre-push hooks of both repositories (decision 0004).

It works however git is launched (any shell, any spelling, any tool), so it backs up git_guard.py.
Installed by Juani with: py -3 scripts/hooks/install_git_hooks.py
Agents never edit .git/; a change here takes effect only when Juani installs it again.

pre-commit: refuses a commit on main, a staged .env file and a staged line that looks like a secret key.
pre-push:   refuses a push to another repository, to main, to a tag, a deletion and a non-fast-forward push.
Bypass for Juani only, in an emergency: git commit --no-verify / git push --no-verify (the agents' guard denies it).
"""
import re
import subprocess
import sys

ZERO = "0" * 40
ALLOWED_REMOTES = re.compile(r"github\.com[:/]juanidives/growing-with-nuno(-content)?(\.git)?/?$", re.I)
KEY = re.compile(r"(sk-(proj-|ant-|or-)?[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}"
                 r"|AIza[0-9A-Za-z_-]{30,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[abpr]-[A-Za-z0-9-]{10,})")


def git(*args):
    out = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return out.returncode, out.stdout.strip()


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


def pre_push(remote, url):
    if not ALLOWED_REMOTES.search(url or ""):
        refuse(f"push to '{remote}' ({url}) refused; only this project's two GitHub repositories")
    for line in sys.stdin.read().splitlines():
        parts = line.split()
        if len(parts) != 4:
            continue
        local_ref, local_sha, remote_ref, remote_sha = parts
        if remote_ref in ("refs/heads/main", "main"):
            refuse("push to main refused; open a pull request (decision 0004)")
        if remote_ref.startswith("refs/tags/"):
            refuse("pushing tags is refused")
        if local_sha == ZERO:
            refuse(f"deleting {remote_ref} refused; Juani deletes branches")
        if remote_sha != ZERO:
            rc, _ = git("merge-base", "--is-ancestor", remote_sha, local_sha)
            if rc != 0:
                refuse(f"non-fast-forward push to {remote_ref} refused (history rewrite or unknown remote state)")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        if mode == "pre-commit":
            pre_commit()
        elif mode == "pre-push":
            pre_push(sys.argv[2] if len(sys.argv) > 2 else "", sys.argv[3] if len(sys.argv) > 3 else "")
        else:
            refuse(f"unknown mode '{mode}'")
    except SystemExit:
        raise
    except Exception as e:  # fail closed
        refuse(f"guard error ({type(e).__name__}: {e})")


if __name__ == "__main__":
    main()
