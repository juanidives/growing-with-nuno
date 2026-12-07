<p align="center">
  <img src="docs/assets/b01-front-cover.jpg" alt="Cover of Nuno's Little World, book 1 of Growing with Nuno" width="360"/>
</p>

<h1 align="center">Growing with Nuno</h1>

<p align="center">
  <b>An AI agent team that produces a 12-book coloring storybook series for Amazon KDP,<br/>with a human approving every gate.</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Claude_Code-agents_%26_skills-1F4D2B?style=flat&logo=anthropic" alt="Claude Code"/>
  <img src="https://img.shields.io/badge/Python-scripts_%26_hooks-1F4D2B?style=flat&logo=python" alt="Python"/>
  <img src="https://img.shields.io/badge/n8n-self--hosted-1F4D2B?style=flat&logo=n8n" alt="n8n"/>
  <img src="https://img.shields.io/badge/Amazon_KDP-US_market-1F4D2B?style=flat&logo=amazon" alt="Amazon KDP"/>
  <img src="https://img.shields.io/badge/books-1_of_12_on_sale-E0A526?style=flat" alt="1 of 12 books on sale"/>
</p>

---

## 🐺 About

*Growing with Nuno* follows a little wolf as he grows up, one book per stage of childhood. Each book is a coloring storybook for young children: a short story told through illustrations to color, plus bonus activities.

This repository is **the system that makes the books**, not the books themselves. It is a production line run by AI agents in [Claude Code](https://claude.com/claude-code): a project manager that drives the work, one stage skill per step (brief, manuscript, art, listing), built as each stage arrives, and an independent verifier that checks every stage against the series canon. I approve each gate by merging a pull request.

As a project manager with 14 years in Data & Analytics, I built it the way I would run any delivery portfolio: one home for each piece of data, written decisions, quality gates, and a retrospective after every session.

---

## 📚 The series

| # | Book | Stage | Status |
| --- | --- | --- | --- |
| B01 | *Nuno's Little World* — A Gentle Beginning Full of Love | Release | ✅ On sale |
| B02 | Pilot of this system | Brief → Manuscript | 🚧 In progress |
| B03–B12 | One book per stage of childhood | — | Planned |

B02 is the pilot: the first book built end to end by this agent system.

Illustrations are generated with AI from approved character reference sheets. A person chooses every image at a gate, and each book declares its AI-generated content to Amazon KDP, as KDP requires.

---

## ⚙️ How a book is made

Each book moves through four stages. A stage ends with the verifier's report and a gate that only I can close.

<p align="center">
  <img src="docs/assets/growing-with-nuno-pipeline.svg" alt="Book pipeline: Brief, G1, Manuscript, G2, Art calibration, G3a, Illustrations, G3b, Layout and release, G4, Amazon KDP" width="100%"/>
</p>

| Stage | Skill | Gate | I decide | Skill status |
| --- | --- | --- | --- | --- |
| Brief | `stage-development` | G1 | The child development focus and the book's five core experiences | ✅ Ready |
| Manuscript | `stage-editorial` | G2 | Text and book structure | ✅ Ready |
| Art | `stage-art` | G3a · G3b | Reference sheets and calibration scenes, then every final illustration | Planned |
| Release | `stage-release` | G4 | Layout, listing and whether to publish | Planned |

**At the close of every stage:**

1. The `verifier` agent reviews the work with a clean context, against written checklists only.
2. The stage agent fixes what it found, or lists what it could not fix.
3. At G2, G3b and G4, the `literary-reviewer` agent reads the book as a senior editor would, for the reader: arc, voice, read-aloud, text and image, series continuity.
4. The summaries and the open questions go to the book's `gates.md`.
5. A pull request opens. Merging it is the gate decision.

---

## 🤖 The agent team

| Agent | Type | Role |
| --- | --- | --- |
| `project-manager` | Skill | Reports status at the start of every session, proposes the next step, drives each stage, builds missing tools and runs the learning loop |
| `child-development-specialist` | Skill | Research partner on child development and family life; builds the development matrix book by book |
| `stage-development` | Skill | Writes the brief and takes it to G1 |
| `check-canon` | Checklist | Checks any piece of book work against the series canon |
| `stage-editorial` | Skill | Writes the storyboard and the book text from the approved brief and takes it to G2 |
| `check-literary` | Checklist | Checks a manuscript against the written editorial and format rules |
| `marketing` | Skill | Plans and prepares the marketing of published books: Amazon page, ads, social posts |
| `finance` | Skill | Keeps margins, scenarios, cash and real results, so every plan uses the same numbers |
| `check-creative` | Checklist | Checks marketing pieces before I see them |
| `verifier` | Agent | Independent reviewer; reports problems and never edits a file |
| `literary-reviewer` | Agent | Independent editor at G2, G3b and G4; reviews in seven passes, scene by scene, and never edits a file |
| `security-auditor` | Agent | Independent, read-only audit of both repositories and their history: secrets, leaks of private data, scripts, hooks, permissions and GitHub settings |

Planned, built with their stages: `stage-art`, `stage-release` and the `check-visual` and `kdp-metadata` checklists.

Tools are built just before the stage that needs them, so a real book shows what is missing. The build order and status live in [`docs/pipeline.md`](docs/pipeline.md).

---

## 🧭 Design principles

| Principle | How it shows up |
| --- | --- |
| **Human in the loop** | Agents work on their own inside a stage and stop only for gates, spending, canon changes and anything that cannot be undone |
| **Public system, private content** | This repository is public; canon, manuscripts, prompts and business data live in a private repository mounted as `content/` ([decision 0001](docs/decisions/0001-public-system-private-content.md)) |
| **One home per piece of data** | Text in Git, images and PDFs in Google Drive, secrets in `.env`. No copies "just in case". The only exception: the images on this page ([decision 0005](docs/decisions/0005-readme-cover-images.md)) |
| **Agents read real files** | Markdown, JSON, YAML, CSV and PNG only. Never a Google Doc or Sheet |
| **Raw output is never edited** | Image candidates are kept as generated; a version is history, not a copy |
| **The system learns in files** | After every session and gate, a retrospective in the lessons log, and the skill or rule it affects is updated ([decision 0003](docs/decisions/0003-autonomy-and-learning-loop.md)) |
| **Guardrails as code** | A Claude Code hook blocks pushes to `main`, force pushes, history rewrites and merges by agents ([decision 0004](docs/decisions/0004-branches-and-pull-requests.md)) |

---

## 🗂️ Structure

```text
growing-with-nuno/
├── CLAUDE.md                  operating instructions for the agents
├── .claude/
│   ├── agents/                verifier, literary reviewer, security auditor
│   ├── skills/                project manager, stage skills, checklists
│   └── settings.json          hooks and permissions
├── docs/
│   ├── conventions.md         the rules: homes, names, statuses, who writes where
│   ├── pipeline.md            stages, gates and tool status
│   ├── decisions/             decision records (nnnn-slug.md)
│   └── assets/                covers and the pipeline diagram for this README
├── templates/                 book spec + JSON Schema, illustrations.csv, listing.yaml, gates.md
├── scripts/
│   ├── validate_specs.py      book specs against the schema; canon YAML parses
│   ├── lint_markdown.py       Markdown format of the files changed on a branch
│   └── hooks/                 the two guards, their installer and tests, retrospective check (see its README)
├── n8n/                       exported workflows (none yet; next: gate and PR notices on WhatsApp)
└── content/                   private repository, ignored here
```

Every name follows one pattern: `B02` for a book, `B02-S007` for a scene, `B02-S007-c02` for an image candidate, `CB001` for a character reference sheet. No `final` or `v2` in file names: status lives in data. Full rules in [`docs/conventions.md`](docs/conventions.md).

---

## 🚀 Setup

Requires [uv](https://docs.astral.sh/uv/) and [Claude Code](https://claude.com/claude-code).

```bash
uv venv
uv pip install --require-hashes -r requirements.lock
.venv/Scripts/python scripts/validate_specs.py
.venv/Scripts/python scripts/lint_markdown.py
```

Scripts run with `.venv/Scripts/python`. Hooks in `scripts/hooks/` use only the standard library and run with the system Python (`py -3`). A new package enters `requirements.txt`, pinned, only with the script that uses it; then `uv pip compile requirements.txt -o requirements.lock --generate-hashes` refreshes the lock file.

The `content/` repository is private. Without it, the system files, templates and scripts can still be read and reused.

---

## 🛠️ Stack

[![Claude Code](https://img.shields.io/badge/Claude_Code-1F4D2B?style=flat&logo=anthropic)](https://claude.com/claude-code)
[![Python](https://img.shields.io/badge/Python-1F4D2B?style=flat&logo=python)](https://python.org)
[![JSON Schema](https://img.shields.io/badge/JSON_Schema-1F4D2B?style=flat&logo=json)](https://json-schema.org)
[![n8n](https://img.shields.io/badge/n8n-1F4D2B?style=flat&logo=n8n)](https://n8n.io)
[![WhatsApp](https://img.shields.io/badge/WhatsApp_%28Evolution_API%29-1F4D2B?style=flat&logo=whatsapp)](https://github.com/EvolutionAPI/evolution-api)
[![Google Drive](https://img.shields.io/badge/Google_Drive-1F4D2B?style=flat&logo=googledrive)](https://workspace.google.com/products/drive/)
[![GitHub](https://img.shields.io/badge/GitHub_CLI-1F4D2B?style=flat&logo=github)](https://cli.github.com)
[![Amazon KDP](https://img.shields.io/badge/Amazon_KDP-1F4D2B?style=flat&logo=amazon)](https://kdp.amazon.com)

---

## 👤 Author

**Juan Antonio Morales** — Data Project Manager and AI Agent Builder, São Paulo.

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/juanantoniomorales/)
[![GitHub](https://img.shields.io/badge/GitHub-juanidives-181717?style=flat-square&logo=github)](https://github.com/juanidives)

<p align="center">
  <sub>Text, illustrations and characters of the series are © Juan Antonio Morales. All rights reserved.</sub>
</p>
