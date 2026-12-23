# The guards

Two programs check what the AI agents do with git and GitHub in this project. They exist so the agents can work alone without breaking `main`, losing history or leaking anything private. Rules: decision 0004 in `docs/decisions/`.

## 1. The agents' guard: `git_guard.py`

Claude Code runs it before every command an agent types in the terminal (Bash or PowerShell). If it says no, the command does not run and the agent sees why.

It blocks:

- writing to `main`: commits, pushes, merges, closing or approving pull requests (only Juani does that);
- force pushes, history rewrites, and deleting branches or tags;
- any command that names the `.env` file, and commits that hold a secret key;
- reading files outside the project, or sending anything to a repository that is not one of the two project repositories;
- changing the guard, the settings or `.git/` from the terminal, or going back to an old version of the guard;
- fetching or opening pull requests from other people;
- tricks that hide a command: `bash -c`, names built from variables, quotes or wildcards, git inside another program;
- a branch with 20 commits or 48 hours without a pull request.

**Where it runs from:** a copy in `~/.guards/growing-with-nuno/` (your user folder), outside the project. No branch, checkout or agent can change the copy that runs. Only this project's `.claude/settings.json` points to it, so other projects are not affected.

## 2. The git-side guard: `git_side_guard.py`

Git itself runs it, in both repositories (`.git/hooks`), however git is started. It is the second line if something gets past the first.

- `pre-commit`: no commit on `main`, no `.env` file, no secret key.
- `pre-push`: each folder pushes only to its own repository (`content/` can never push to the public one); no push to `main`, no tags, no deletions, no force push.
- `reference-transaction`: the local `main` only moves to match GitHub (`git pull`), never with new work.

It applies to Juani's own git commands too, but it only stops what he never does anyway.

## Install or update

After a pull request that changes `scripts/hooks/` is merged, in VS Code open **Terminal → New Terminal**, then:

```powershell
cd C:\Workspace\projetos\growing-with-nuno
git switch main
git pull --ff-only
py -3 scripts/hooks/install_guards.py
```

The installer checks itself. It must print `refused (good)` twice, `allowed (good)` once, and `done.`

Claude Code reloads `.claude/settings.json` as soon as it changes on disk. If a merged pull request changes where the guard runs from, install right after `git pull`, before you ask the agents for anything: until then every command is blocked.

The project manager runs `py -3 scripts/hooks/test_installed.py` at the start of each session, and says when the installed copies are out of date.

## If something locks

The lock only affects this project; other projects keep working.

1. Run the installer again (steps above). It puts back the copy.
2. If Claude Code still blocks every command, open `.claude/settings.json` in VS Code, delete the `"PreToolUse"` block, save, and reopen Claude Code. The project then runs without the agents' guard (the git-side guard still works). Tell the project manager, and put the block back after the fix.
3. If a session locks right after an agent switched branches, run `git switch main` in a terminal before you open Claude Code again.
