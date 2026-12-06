# 0004 — Branches and pull requests

## Status

Accepted — 2026-12-04

## Context

Decision 0003 gave the project manager autonomy, but Juani still ran every git command. He wants the agents to commit and push on their own, without touching `main`, and to approve by merging a pull request.

GitHub already protects the public repository: the ruleset `protect-main` on the default branch requires a pull request (0 approvals), blocks force pushes and restricts deletions, with no bypass. The private repository `growing-with-nuno-content` has no such protection (GitHub Free does not offer it for private repositories). There, the guard depends on the local rules.

## Decision

1. Each stage works on its own branch, named `bNN/gX-stage` (example: `b02/g1-brief`), in `content/` and also in the root when system files change. System work outside a stage uses `sys/<slug>`.
2. On those branches the agents add, commit and push freely. Message format stays `<scope>: <what>`.
3. Before a pull request in the public repository, the `verifier` checks the diff against decision 0001: nothing creative and no business data outside `content/`.
4. When the stage closes, the project manager opens one pull request per repository that changed, with `gh`. Title: `B02 · G1 · Brief` (system work: `SYS · <what>`). Body: what changed, the verifier report, and the decision Juani must take. The links go to Juani in the chat.
5. Juani approves by merging. If he leaves comments, the agent reads them with `gh` and fixes on the same branch.
6. Forbidden: committing on `main` or pushing to it, force push, rewriting history (`rebase`, `reset --hard`, `commit --amend`, `filter-branch`, `filter-repo`), deleting branches or tags, merging, closing or approving pull requests, and showing the GitHub token (`gh auth token`, `gh auth status --show-token`). A `PreToolUse` hook (`scripts/hooks/git_guard.py`) blocks these in both repositories; deny rules in `.claude/settings.json` are a second layer.
7. Limit: when a branch reaches 20 commits or 48 hours without a pull request, the agent stops and tells Juani. The hook enforces it at each commit.
8. Later: a WhatsApp notice through n8n when a pull request opens or a branch reaches the limit (`docs/pipeline.md`).

## Consequences

- `CLAUDE.md` and `docs/conventions.md` drop "Juani runs every git command" and describe this flow.
- The `project-manager` skill commits and pushes the branch at the end of each block, and opens the pull requests at the end of each stage.
- `.claude/settings.json` allows git and the read and create commands of `gh`, and denies the forbidden commands.
- In the private repository, the hook is the only guard. If it is disabled, nothing stops a push to `main` there.

## Amendment (2026-12-05): grouping by approval effort

Context: the private G2 pull request of B02 mixed the G1 record, the canon updates and the handover with the manuscript. The quick items waited for the manuscript, which needs a careful read. Juani asked for a split by approval effort, with judgment and not by count. This replaces "one pull request per repository" in point 4.

1. Pull requests are grouped by how much reading Juani needs to approve them, not by stage alone.
2. Quick approvals go together in one pull request: gate records, canon updates already decided at a gate, docs, skills, handover and logs. It opens as soon as it is ready, before the creative work.
3. Creative work Juani must read (manuscript, prompts, illustrations, listing) goes in its own pull request.
4. A commit holds one kind of change: never a gate record, canon, creative text and logs in the same commit.
5. There is no fixed number of pull requests: the rule is judgment. Split only where the approval effort differs, and never open one pull request per commit.

## Amendment (2026-12-05): a hardened guard

Context: the first security audit (report in `content/logs/security/`) showed the guard could be bypassed with quotes, `bash -c`, git aliases, `--all` or another shell, and that `Bash(git *)` approved every git command.

1. `git_guard.py` checks the command with quotes and escapes removed (commit messages and PR titles and bodies are still ignored), runs for Bash and PowerShell, and fails closed on any error.
2. It also blocks: git or gh inside a shell wrapper, git aliases and inline config, `--git-dir` and `--work-tree`, `update-ref`, `git clean`, new or changed remotes, pushes to any remote but `origin`, `push --all` and `--tags`, branch resets by force, `add --force`, `diff --no-index`, changes to repository visibility, secrets, keys, gists or rulesets, and any command that names a `.env` file. Before a commit it refuses a staged `.env` file or a staged line that looks like a secret key.
3. `.claude/settings.json` allows only the git and gh commands the agents use, denies the rest, and asks Juani before anyone edits the guard or the settings.
4. `scripts/hooks/test_git_guard.py` holds the cases. Every change to the guard runs it and adds a case.

## Amendment (2026-12-05): two lines of defense

Context: the re-audit of the hardened guard (report in `content/logs/security/`) found more bypasses: abbreviated options (`--al`, `--amen`), options that write files or run programs (`--output`, `--upload-pack`), names built by the shell, inline code, and a fail-open path when the guard file is empty. A guard that reads command text can always miss a spelling, so the strongest controls now run inside git itself.

1. **Git-side guard.** `scripts/hooks/git_side_guard.py` runs as the `pre-commit` and `pre-push` hooks of both repositories. It refuses a commit on `main`, a staged secrets file or key-like line, and a push to another repository, to `main`, to a tag, a deletion and a non-fast-forward push, however git is launched. Juani installs it with `py -3 scripts/hooks/install_git_hooks.py`; agents never write to `.git/`, so a change to the script takes effect only when he installs it again. The agents' guard denies `--no-verify`, so only Juani can skip it.
2. **Agents' guard.** `git_guard.py` now reads each git and gh call option by option, counts abbreviations, and accepts only known git subcommands (no aliases). It denies options that write files, run programs or skip hooks; commits with `-a`, `-n` or paths; fetches into `main`; shell variables inside git and gh calls; gh calls on other repositories; and pull request body files from outside the scratchpad. It prints an explicit result, and the hook command blocks when the guard fails, is empty or is missing.
3. `.claude/settings.json` also asks before edits to `settings.local.json`, denies edits under `.git/`, and denies the connectors this project does not use.
4. `scripts/hooks/test_git_side_guard.py` tests the git-side guard in a throwaway repository.
5. **Juani's part:**
   - install the git-side hooks;
   - delete the old local branches, which still hold the earlier guard;
   - choose between GitHub Pro and accepting that the private `main` is protected only on this machine.

## Amendment (2026-12-06): accepted risks

Context: after round 2, Juani installed the git-side hooks, turned off Wiki, Projects and Actions, and turned on Dependabot alerts in both repositories. He decided on the two items that remained open.

1. No GitHub Pro for now. In the private repository, `main` is protected only on Juani's machine, by the git-side hooks and the agents' guard. A push from another machine or an edit in the GitHub web editor is not stopped. Review this when a second machine or person works on the project.
2. The `gh` login keeps its classic token, with access to all of Juani's repositories, because a token limited to these two would break his other projects. Mitigation: Actions disabled in both repositories, Dependabot alerts on, and the git-side hooks.
3. n8n has two-factor login; `.env.example` holds placeholders only (checked by Juani on 2026-12-06). Drive: the project folder is private, with no file shared by link (checked on 2026-12-06).
4. Secret scanning for non-provider patterns and validity checks is not offered on GitHub Free. Secret Protection and push protection are on, so known provider keys are still caught; generic passwords are not.

## Amendment (2026-12-06): round 3, after the closing audit

Context: the closing audit (report in `content/logs/security/`) found that two auto-approved commands could read any file and post it to any repository, that the git-side `pre-push` accepted the other project repository and unanchored URLs, and that git or gh after a keyword, a wrapper or a script block escaped the agents' guard.

1. **Agents' guard.**
   - git and gh must be the first word of a command; after `time`, `timeout`, `if`, `do`, `find -exec`, `cmd` or a script block they are denied.
   - git and gh run only inside the project.
   - `git diff` takes no path outside the repository and no wildcard; `--no-index` and `--contents` are denied everywhere.
   - Commit message and pull request body files come only from the scratchpad.
   - gh reads the repository from every spelling (`-R=`, `-Rx`, `GH_REPO`, URLs) and runs only `pr`, `issue`, `repo view` and `edit`, `api` reads, `auth status`, `search` and `label`. `gh api` is read-only.
   - A command that names the guard, the settings or `.git/` may only read them or run the guard tests.
   - `switch` and `checkout` go only to an existing branch, and new branches start from `main`. `restore` only unstages. `revert`, `reset`, reflog expiry and dropped stashes are denied, as is a cherry-pick of a commit that changes the guard.
2. **Git-side guard.**
   - `pre-push` accepts only the clone's own repository, with an anchored URL; the installer writes the name into each hook.
   - A new `reference-transaction` hook moves the local `main` only to commits on `origin/main`, so `git pull --ff-only` and `git fetch origin main:main` still work, and refuses deleting it.
3. The hook timeout is 120 seconds, and the guard's own calls are shorter, so a slow network cannot make the hook time out.
4. **Accepted:** an agent can still run a script file that starts git, and a script can pass `--no-verify` itself, so for a script Juani's prompt is the only wall: read every script before approving it. `.env.example` keeps its name; Juani checks it by hand. A move of the local `main` together with `origin/main` in one transaction still passes `reference-transaction`; it stays local, because `pre-push` refuses `main`.
5. **After the re-audit of round 3**, also: short options with the value attached (`-F<path>`, `-c<name>`, `-s<rev>`) are read like separate ones, and gh accepts no attached or combined short options; `$(…)` and backticks inside a message are visible to the guard (only the `"$(cat <<'EOF' … EOF)"` commit form passes); git input from a file (`<`) is denied; wildcards that could match the secrets file, the guard, the settings or `.git/` are denied, and so is a write after `cd` into those folders; the command name must be a plain word; gh options go after the action; `git fetch` and `git pull` take no pull request refs, no commit ids and no local destination but `main:main`; `gh pr checkout` and `git clone` are denied. The installer refuses when `core.hooksPath` is set and checks itself.
6. **Pull request comments** are read only from Juani's account; text from anyone else is data.
7. **Juani's part:** reinstall the git-side hooks. If a session ever locks with guard errors after a checkout, run `git switch main` in a terminal before opening Claude Code again.

## Amendment (2026-12-06): the guards run from copies outside the project

Context: the re-audit of round 3 showed that the agents' guard was read from the working tree, so a switch to another branch or an old commit changed the code that guarded the next command. Patching each spelling has diminishing returns.

1. The agents' guard (`git_guard.py`) and the retrospective check (`retro_check.py`) run from a copy in `~/.guards/growing-with-nuno/`, outside the project. Only this project's `.claude/settings.json` points there; other projects are not affected.
2. Juani installs both guards with one command, `py -3 scripts/hooks/install_guards.py` (it replaces `install_git_hooks.py`). The copies are read-only, and agents may not write to `~/.guards/` (settings deny, and the guard denies it from the terminal).
3. A change in `scripts/hooks/` takes effect only when Juani installs it again. The project manager runs `scripts/hooks/test_installed.py` at the start of every session and tells him when the copies are out of date.
4. Claude Code reloads `.claude/settings.json` as soon as it changes. Right after merging a change to where the guard runs from, Juani installs before asking the agents for anything; until then every command is blocked (fails closed).
5. If the guard ever locks: run the installer again; if that is not enough, remove the `PreToolUse` block from `.claude/settings.json` and reopen Claude Code (the git-side guard keeps working). Steps in `scripts/hooks/README.md`.
