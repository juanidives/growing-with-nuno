# 0001 — Public system, private content

## Status

Accepted — 2026-12-04

## Context

The project needs two things at once. The technical work must be visible, because it is part of Juani's professional profile. The creative work and the business data must stay private, as in any case study.

Requirements:

| Question | Answer |
| --- | --- |
| Who sees it | Technical work: public. Creative work and business data: private. |
| Where it runs | Juani's Windows PC (VS Code + Claude Code). n8n on kailor-server. |
| Budget | Claude Pro and ChatGPT Plus, already paid. Image generation pilot capped at USD 50. |
| If something is lost | Every file has a copy on GitHub or Google Drive. Secrets are backed up in Apple Passwords. |
| Who edits | Agents write only inside their stage folders. Juani approves every gate. |
| Language | Files in English. Conversation in Spanish or Portuguese. |

Ignoring the creative folders with `.gitignore` alone would hide them, but they would have no history and no backup.

## Decision

1. Two repositories:
   - Public `juanidives/growing-with-nuno`: the system. `CLAUDE.md`, `docs/`, `templates/`, `scripts/`, `n8n/`, `.claude/`.
   - Private `juanidives/growing-with-nuno-content`: the content. `canon/`, `books/`, `marketing/`, `logs/`.
2. On disk, the private repository lives inside the public one as `content/`. The public repository ignores `content/`.
3. Skills and agents stay generic. They describe how to do the work and point to `content/canon/` for the specifics. They never copy creative details.
4. Templates in the public repository use sample data only.
5. Sales, costs and other business data stay in `content/`. The public README shows only the numbers Juani chooses to publish.

## Consequences

- Paths change: `canon/` becomes `content/canon/`, `books/` becomes `content/books/`, `marketing/` becomes `content/marketing/`, `logs/` becomes `content/logs/`.
- `.gitignore`, `docs/conventions.md`, `CLAUDE.md` and `README.md` must be updated.
- `canon/series.yaml` moves to `content/canon/series.yaml`. It was never committed to the public repository.
- Juani commits in two places: in `content/` when creative work changes, in the root when the system changes.
- The public repository can become a portfolio case study after the B02 pilot.
