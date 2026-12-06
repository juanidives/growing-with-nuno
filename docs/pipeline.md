# Pipeline

Stages, gates and the status of the tools for each stage. Update this file when a tool is built or a pending item is closed.

## Project manager

The `project-manager` skill runs every session: it reports status, drives each stage, builds missing tools, keeps this file current and runs the learning loop (decision 0003).

## Stages

| Stage | Gate | Skill | Checklists for the verifier | Status |
| --- | --- | --- | --- | --- |
| Brief | G1 | `stage-development` | `check-canon` | Ready |
| Manuscript | G2 | `stage-editorial` | `check-canon`, `check-literary`; then agent `literary-reviewer` | Ready (built 2026-12-05, first use on B02) |
| Art calibration | G3a | `stage-art` | `check-canon`, `check-visual` | Build before G3a; needs the image scripts |
| Illustrations | G3b | `stage-art` | `check-canon`, `check-visual`; then agent `literary-reviewer` (text with the chosen images) | Same as G3a |
| Layout | Part of G4 | none | Preflight script | Generalize the B01 build script |
| Release | G4 | `stage-release` | `check-canon`, `kdp-metadata`; then agent `literary-reviewer` (the layout in page order) | Build before G4 |

## Specialists and support

From the ChatGPT handover (`content/handover/handover.md`, build order approved 2026-12-04).

| Tool | Type | Used for | Status |
| --- | --- | --- | --- |
| `child-development-specialist` | Skill | Research conversations; the development matrix | Ready |
| `literary-reviewer` | Agent | Independent literary review at G2, G3b and G4 | Ready (built 2026-12-05; rebuilt the same day from Juani's fuller role text) |
| `security-auditor` | Agent | Read-only security audit of both repositories, their history and GitHub settings. Runs monthly, before anything is made public, before each G4, and after a pull request that adds scripts, hooks, settings, dependencies or n8n workflows | Ready (built 2026-12-05) |
| `marketing` | Skill | Marketing of published books, beside the stages (decision 0006) | Ready (built 2026-12-06, first use on B01) |
| `check-creative` | Checklist | Marketing pieces, before Juani sees them | Ready (built 2026-12-06) |
| `finance` | Skill | Margins, scenarios, cash and real results of the whole series, before every money decision (decision 0007) | Ready (built 2026-12-06) |
| `worldbuilding` | Skill | After the pilot | Not started |
| `brand-studio` | Skill | Only if the work outgrows `marketing` (decision 0006) | Not started |
| `scripts/finance.py` | Script | The financial model; data in `content/finance/` | Ready (built 2026-12-06) |
| `scripts/validate_specs.py` | Script | Book specs against the schema, canon YAML parses; run at every stage close | Ready |
| `scripts/lint_markdown.py` | Script | Markdown format of the files changed on the branch (bare URLs, fences, lists, headings); run before every pull request and at every stage close. Same switches as the editor's markdownlint (`.pymarkdown.json`, `.markdownlint.json`: line length, inline HTML and first-line heading are off). Skips the original handover role texts, which are never edited | Ready (built 2026-12-05) |

## How to build a missing tool

1. Build it right before its stage starts, not earlier. Using it on a real book shows what is missing.
2. Follow the format of `stage-development` (skill) and `check-canon` (checklist).
3. Keep skills generic. They point to `content/canon/` and never copy creative details (decision 0001). This includes the character rules (anatomy, gestures): point to the file that holds them, never restate them.
4. A new agent type loads only in a new Claude Code session. Until then, run a general-purpose agent told to follow the agent file exactly, read-only, and say so in the report header.
5. Build without stopping; the `verifier` checks it against decision 0001; Juani reviews in a batch at the next gate and commits (decision 0003).
6. After each gate, update the skill with what Juani approved or rejected, and log it in `content/logs/lessons.md`. This is how the system learns.

## Pending items

- **check-visual:** choose between the 10-point editorial standard (`content/canon/style/art-direction.md`) and the 5-point quick check agreed for the pilot: the character is recognizable, no serious anatomy errors, closed lines, no grays, nothing cut at the margins.
- **Art method:** generate drafts at low quality; the final is a new render that uses the chosen draft as a reference image. Reach print resolution by vectorizing or upscaling, or by generating at print size. Decide at G3a with 3 calibration scenes.
- **Vector option for line art:** test GPT Image 2.6 with `output_format: svg` at G3a. A vector file prints at any size, with no upscaling. Compare it with the PNG method on the same calibration scenes.
- **Image budget:** prepaid credit in the image API account, auto-recharge off. The amount for the pilot is in `content/books/B02-grandpas-garden/gates.md`. The API key goes in `.env` when G3a starts.
- **Autonomy, later:** scheduled runs that advance the next step and notify Juani on WhatsApp only at gates (decision 0003, point 5).
- **Scripts:** `image_gen` (logs every call to `content/logs/image-costs.csv`), `vectorize`, `build` (generalize the B01 build script, found in `B01-source.zip` in the B01 release folder in Drive), `preflight`.
- **Usage:** save a Claude usage snapshot to `content/logs/usage/` when each gate closes.
- **n8n:** gate notifications during the pilot, and a WhatsApp notice when a pull request opens or a branch reaches the limit of decision 0004 (GitHub webhook to n8n to Evolution API). Export the workflow JSON to `n8n/`.
- **KDP:** confirm the reading age against the canon before the B02 listing.
- **Format:** ratify the proposed safety margin in `content/canon/format.md`.
- **Drive:** delete candidates 30 days after a book goes live.
- **Portfolio:** turn this repository's README into a case study after the B02 pilot, with the numbers Juani chooses to publish. The README explains the system only: no publication dates or history of the tools used before; a short note that the illustrations are AI-generated is enough. Add each new cover to `docs/assets/` (decision 0005). Diagrams go there as designed SVG, not Mermaid: GitHub puts zoom controls over Mermaid diagrams.
