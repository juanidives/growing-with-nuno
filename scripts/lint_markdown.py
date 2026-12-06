"""Lint Markdown files with the rules in .pymarkdown.json (same rules as .markdownlint.json for the editor).

Usage:
  .venv/Scripts/python scripts/lint_markdown.py            Markdown changed on the current branch, in the root and in content/
  .venv/Scripts/python scripts/lint_markdown.py PATH ...   these files or folders
Original texts that are never edited are skipped (EXCLUDE).
Exit code 1 if any problem is found.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / ".pymarkdown.json"
EXCLUDE = ("content/handover/role-", "content/handover/project-instructions.md")


def git_lines(repo, *args):
    out = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8")
    if out.returncode != 0:
        print(f"warning: git {' '.join(args)} failed in {relative(repo) or '.'}: {out.stderr.strip()}")
        return []
    return [line for line in out.stdout.splitlines() if line.strip()]


def changed_files():
    files = []
    for repo in (ROOT, ROOT / "content"):
        if not (repo / ".git").exists():
            continue
        names = git_lines(repo, "diff", "--name-only", "--diff-filter=ACMR", "origin/main...HEAD")
        names += git_lines(repo, "diff", "--name-only", "--diff-filter=ACMR", "HEAD")
        names += git_lines(repo, "ls-files", "--others", "--exclude-standard")
        files += [repo / n for n in dict.fromkeys(names) if n.endswith(".md")]
    return files


def expand(paths):
    files = []
    for p in map(Path, paths):
        p = p if p.is_absolute() else Path.cwd() / p
        files += sorted(p.rglob("*.md")) if p.is_dir() else [p]
    return files


def relative(path):
    try:
        rel = path.resolve().relative_to(ROOT).as_posix()
        return "" if rel == "." else rel
    except ValueError:
        return path.as_posix()


def main(args):
    files = expand(args) if args else changed_files()
    files = [f for f in files if f.exists() and ".venv" not in f.parts and not relative(f).startswith(EXCLUDE)]
    if not files:
        print("no Markdown files to lint")
        return 0
    result = subprocess.run(
        [sys.executable, "-m", "pymarkdown", "--config", str(CONFIG), "scan", *map(str, files)],
        capture_output=True, text=True, encoding="utf-8",
    )
    problems = [line for line in (result.stdout + result.stderr).splitlines() if line.strip()]
    prefix = ROOT.as_posix().lower() + "/"
    for line in problems:
        line = line.replace("\\", "/")
        print(line[len(prefix):] if line.lower().startswith(prefix) else line)
    print(f"files: {len(files)}  problems: {len(problems)}")
    if result.returncode not in (0, 1) or (result.returncode and not problems):
        print(f"pymarkdown failed with exit code {result.returncode}")
        return 1
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
