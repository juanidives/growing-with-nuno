# Conventions

Rules for every person and agent in this project. To change a rule, write a decision record first (see the last section).

## Principles

1. Each piece of data has one home. No copies "just in case".
2. The file type decides the home: text in Git, images and PDFs in Google Drive, secrets in `.env`. One exception: web copies of covers and diagrams for the README live in `docs/assets/` (decision 0005).
3. Anything an agent must read is a real file (md, json, yaml, csv, png). Never a Google Doc or Google Sheet.
4. Raw output is never edited. A version is history, not a copy.
5. Same book, same path in both homes.
6. n8n moves files and sends messages. It never decides, and it never holds prompts or business logic.
7. Every structural change is written down as a decision record.
8. Creative work and business data live only in `content/`, a private repository. Skills, agents and templates stay generic: they point to `content/canon/` and never copy creative details (decision 0001).

## Language

- Juani talks to agents in Spanish or Portuguese. Agents answer in the language he writes in.
- Every file is written in English.
- Book text is US English only.

## Homes

| Home | Holds |
| --- | --- |
| Public repository (root) | The system: `CLAUDE.md`, docs, decision records, templates, scripts, n8n workflows, generic skills and agents |
| Private repository (`content/`) | Canon, book specs, manuscripts, prompts, listings, gate decisions, marketing, logs |
| Google Drive | Reference images, candidates, final illustrations, PDFs, release files, marketing assets, KDP reports |
| `.env` | API keys and webhook secrets. Agents never read it. |

## Repository layout

```text
growing-with-nuno/            public: the system
├─ CLAUDE.md
├─ README.md
├─ requirements.txt      pinned packages for scripts/
├─ requirements.lock     every package with hashes; install from it into .venv/ (ignored)
├─ .claude/
│   ├─ settings.json
│   ├─ agents/verifier.md
│   └─ skills/            one folder per skill, each with SKILL.md
├─ docs/
│   ├─ conventions.md
│   ├─ pipeline.md
│   ├─ decisions/
│   └─ assets/            README covers and diagrams only (decision 0005)
├─ templates/            book_spec (+ schema), illustrations.csv, listing.yaml, gates.md
├─ scripts/              run with .venv/Scripts/python
│   ├─ validate_specs.py  book specs against the schema, canon YAML parses
│   ├─ finance.py         financial model: reads and writes content/finance/ (decision 0007)
│   ├─ lint_markdown.py   Markdown format (rules in .pymarkdown.json and .markdownlint.json)
│   └─ hooks/            the agents' guard and the git-side guard, their installer, tests and README; standard library only
├─ n8n/
└─ content/               private repository, ignored by the public one
    ├─ canon/
    │   ├─ series.yaml        the 12 books: id, title, Nuno's age, development focus
    │   ├─ characters/        roster.md + one file per approved character
    │   ├─ locations/         atlas.md + L01 to L08
    │   ├─ style/             art direction
    │   ├─ symbols.md         recurring objects and their meaning
    │   ├─ format.md          trim size, pagination, print specs
    │   ├─ editorial.md
    │   ├─ brand.md
    │   ├─ child-development.md
    │   └─ references.csv     reference sheet id -> image file in Drive
    ├─ books/
    │   └─ B02-grandpas-garden/
    │       ├─ book_spec.json
    │       ├─ brief/brief.md
    │       ├─ manuscript/manuscript.md
    │       ├─ art/illustrations.csv
    │       ├─ art/prompts/   one file per illustration
    │       ├─ cover/cover.md
    │       ├─ release/listing.yaml
    │       ├─ reviews/       review reports, YYYY-MM-DD-topic.md
    │       └─ gates.md
    ├─ development/
    │   ├─ matrix.csv         the 60-experience matrix, built book by book
    │   └─ sessions/          one file per research conversation
    ├─ handover/              handover.md (role map) + original ChatGPT role texts, never edited
    ├─ gates.md               series gates (CD-B and later)
    ├─ finance/             assumptions.yaml, expenses.csv, actuals.csv, reports/ (decision 0007)
    ├─ marketing/
    └─ logs/
        ├─ lessons.md         retrospectives (decision 0003)
        ├─ image-costs.csv
        ├─ security/          security audit reports, YYYY-MM-DD-security-audit.md
        └─ usage/
```

## Google Drive layout

```text
Growing with Nuno/
├─ admin/        KDP account, tax, AI disclosure
├─ canon/
│   ├─ characters/   reference sheets CB001 to CB016
│   ├─ style/        concept board, collage, pilot scenes
│   └─ brand/        Nuno's paw
├─ research/     market and child development evidence (never edited)
├─ books/
│   └─ B02-grandpas-garden/
│       ├─ art/candidates/
│       ├─ art/final/
│       ├─ cover/
│       ├─ layout/
│       └─ release/2027-01-15/
├─ marketing/
│   └─ campaigns/2026-12-launch-b01/
├─ finance/      kdp-reports/ (exports as downloaded), financial-control (old sheet, history)
└─ archive/      2026-12-legacy/: the old structure, read only
```

A stage folder exists only in the home that has files for it. Folders never start with a number.

## Names and identifiers

| What | Format | Example |
| --- | --- | --- |
| Book | `Bnn-slug` | `B02-grandpas-garden` |
| Scene | `Bnn-Snnn` | `B02-S007.png` |
| Activity | `Bnn-Annn` | `B02-A003.png` |
| Cover | `Bnn-Cnnn` | `B02-C001.png` |
| Candidate | `Bnn-Snnn-cnn` | `B02-S007-c02.png` |
| Prompt | `Bnn-Snnn.md` | `B02-S007.md` |
| Character Bible sheet | `CBnnn-slug` | `CB001-nuno-first-year.png` |
| Location | `Lnn-slug` | `L02-grandparents-garden.md` |
| Gate | `G1` to `G4` | `G3a`, `G3b` |
| Release | `YYYY-MM-DD` | `release/2027-01-15/` |
| Decision record | `nnnn-slug` | `0001-public-system-private-content.md` |
| Branch | `bNN/gX-stage` or `sys/slug` | `b02/g1-brief` |

- Codes are uppercase (`B02`, `S007`, `CB001`). Slugs are lowercase, with hyphens, no spaces, no accents.
- The candidate `c` is lowercase so it never looks like the cover `C`.
- Numbers keep their leading zeros so files sort correctly.
- Names never carry a status or a version: no `final`, `v2`, `approved`.
- A candidate number is never reused.
- Translations add the language tag: `manuscript.pt-BR.md`, `listing.pt-BR.yaml`.

## Illustration status

Each illustration is one row in `art/illustrations.csv`.

| Status | Meaning |
| --- | --- |
| `planned` | The row exists, with the scene taken from the manuscript |
| `drafted` | Low-quality candidates exist |
| `in_review` | Waiting for Juani's choice at G3b |
| `approved` | Juani chose a candidate |
| `final` | Rendered at final quality from the chosen candidate and passed the 5-point check |
| `placed` | Used in a layout build |
| `blocked` | The scene does not work and must be simplified |

Columns: `illustration_id, type, description, characters, location, status, chosen_candidate, model, quality, attempts, cost_usd, updated`.

Page order is not stored here. It comes from the order of `scenes` and `activities` in `book_spec.json`, validated by `templates/book_spec.schema.json`.

## Book stages and gates

The current stage lives in `book_spec.json`. Gate decisions live in `gates.md`, with date and reason.

| Gate | Closes | Juani decides |
| --- | --- | --- |
| G1 | Brief | Child development focus and the book's core experiences |
| G2 | Manuscript | Text and book structure |
| G3a | Art calibration | New reference sheets and the calibration scenes |
| G3b | Illustrations | Final selection of every illustration |
| G4 | Release | Layout, listing and whether to publish |

## Who writes where

Book paths in this table are inside `content/books/Bnn-slug/`.

| Writer | Writes only in |
| --- | --- |
| `stage-development` skill | `brief/` |
| `stage-editorial` skill | `manuscript/`, `book_spec.json`, planned rows of `illustrations.csv` |
| `stage-art` skill | `art/` in the repository; `art/` in Drive through scripts |
| `stage-release` skill | `release/listing.yaml`, `cover/cover.md` |
| `child-development-specialist` skill | `content/development/` |
| `marketing` skill | `content/marketing/`; `marketing/` in Drive (decision 0006) |
| `finance` skill | `content/finance/`; `finance/kdp-reports/` in Drive (decision 0007) |
| Project manager | System files (skills, agents, checklists, scripts, templates, docs) under decision 0003; a book's `gates.md` and `reviews/`; `content/gates.md`; `content/handover/`; `content/logs/` |
| `verifier` agent | Nothing. Its summary goes to `gates.md`; for marketing, to the campaign file |
| `literary-reviewer` agent | Nothing. The project manager saves its report to the book's `reviews/` and a summary to `gates.md` |
| `security-auditor` agent | Nothing. The project manager saves its report to `content/logs/security/`, never in the public repository |
| Juani | `content/canon/series.yaml` and every gate approval |

`content/canon/` changes only after Juani approves the change at a gate. The commit message names the gate.

## Versions, freezing and cleanup

- Text is versioned by Git. A gate closes when Juani merges its pull request.
- Candidates are never edited. They are deleted 30 days after the book goes live; the prompt and the cost stay in the repository.
- A final illustration changes only with a decision in `gates.md`.
- A release folder is frozen. A new upload to KDP is a new dated folder.
- `layout/` in Drive keeps only the latest build.
- Claude Code deletes session logs after 30 days by default. Save a usage snapshot to `content/logs/usage/` when each gate closes.

## n8n

- Runs on a self-hosted n8n. Its URL lives in the local secrets file, never in a public file (decision 0001, amendment).
- No language-model calls during the pilot.
- Notifications go to WhatsApp through Evolution API.
- Workflows are exported as JSON to `n8n/`. URLs and tokens live in `.env`, never inside the JSON.

## Branches, commits and pull requests

Decision 0004.

- Work happens on a branch, never on `main`: `bNN/gX-stage` for a stage (`b02/g1-brief`), `sys/<slug>` for system work outside a stage. Same branch name in the root and in `content/` when both change.
- Agents commit and push freely on their branch. Forbidden: commit on or push to `main` (only `git pull --ff-only` there), force push, `rebase`, `reset --hard`, `commit --amend`, `filter-branch`, `filter-repo`, deleting branches or tags, merging, closing or approving pull requests, showing the GitHub token, `git clean`, `update-ref`, new remotes, git aliases and inline config, pushing to any remote but `origin`, adding ignored files by force, `revert` and `reset`, git or gh inside a shell wrapper (`bash -c`, `eval`), after another command (`time`, `timeout`, a loop) or outside the project, `gh api` writes, and shell writes to the guard, the settings or `.git/`. `scripts/hooks/git_guard.py` blocks them for Bash and PowerShell and fails closed; it also blocks any command that names a `.env` file and any commit that stages one or a secret key. The git-side hooks (`pre-commit`, `pre-push`, `reference-transaction`) are the second line (decision 0004, amendments).
- A branch with 20 commits or 48 hours without a pull request stops, and Juani is told.
- Pull requests are grouped by approval effort (decision 0004, amendment): quick approvals (gate records, canon decided at a gate, docs, skills, handover, logs) in one pull request, opened as soon as ready; creative work Juani must read (manuscript, prompts, illustrations, listing) in its own. A commit holds one kind of change. No fixed number: split only where the approval effort differs, never one pull request per commit.
- At the end of a stage: the verifier checks the public diff against decision 0001, then the pull requests in each repository that changed. Title `B02 · G1 · Brief` (system work: `SYS · <what>`); body with what changed, the verifier report and the decision Juani must take.
- Juani approves by merging. Comments are read with `gh` and fixed on the same branch.
- Creative work and business data are committed in `content/`. System changes are committed in the root.
- Message format: `<scope>: <what>`. In `content/` the scope is a book id (`B02`), `canon`, `development`, `handover`, `marketing`, `finance` or `logs`. In the root it is `docs`, `scripts`, `templates`, `n8n` or `chore`. Example: `B02: G2 approved`.

## Decision records

One file per decision in `docs/decisions/`, named `nnnn-slug.md`, with five sections: Title, Status, Context, Decision, Consequences.
