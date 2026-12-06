"""Stop hook: ask for the retrospective when work changed today and lessons.md has no entry for today (decision 0003)."""
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def project_root():
    """The installed copy (outside the project) reads the project path that install_guards.py wrote next to it."""
    marker = os.path.join(HERE, "project_root.txt")
    if os.path.exists(marker):
        with open(marker, encoding="utf-8") as f:
            return f.read().strip()
    return os.path.dirname(os.path.dirname(HERE))


ROOT = project_root()
LESSONS = os.path.join(ROOT, "content", "logs", "lessons.md")
WATCHED = [".claude", "docs", "templates", "scripts", "content"]
SKIP_DIRS = {".git", "usage", "__pycache__"}


def changed_today(today):
    for top in WATCHED:
        for dirpath, dirnames, filenames in os.walk(os.path.join(ROOT, top)):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for name in filenames:
                path = os.path.join(dirpath, name)
                if path == LESSONS:
                    continue
                try:
                    mtime = datetime.date.fromtimestamp(os.path.getmtime(path))
                except OSError:
                    continue
                if mtime == today:
                    return True
    return False


def main():
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        payload = {}
    if payload.get("stop_hook_active"):
        return
    today = datetime.date.today()
    if os.path.exists(LESSONS):
        with open(LESSONS, encoding="utf-8") as f:
            if f"## {today.isoformat()}" in f.read():
                return
    if not changed_today(today):
        return
    print(json.dumps({
        "decision": "block",
        "reason": (
            f"Files changed today and content/logs/lessons.md has no entry for {today.isoformat()}. "
            "Write the retrospective (format in the project-manager skill, section 'Learning loop'), "
            "apply each lesson to the file it affects, then finish."
        ),
    }))


if __name__ == "__main__":
    main()
