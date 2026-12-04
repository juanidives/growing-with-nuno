# Handover from the ChatGPT setup

The project began in ChatGPT: one project with 14 role areas, each with its own instructions and Google Docs. This file tracks how each role moves into this system. Juani sends the roles that add something; the obvious ones are mapped by the project manager from the current system. The whole team is mapped before anything is built.

Original texts are kept as sent in `content/handover/` and never edited.

Started 2026-12-04.

## Agreed so far

- Every role is adapted, not copied. Keep its intent and method. Drop what clashes with `docs/conventions.md`: Google Docs as the source, text written to Drive, the old gates, and canon pasted into the prompt.
- Each role gets a form: a skill (it talks with Juani or does stage work), an agent (independent review), a checklist (used by the verifier) or canon content.
- Each role states what it produces, where it writes, when it stops and who reviews it before Juani sees it.
- The team works and creates on its own. Juani approves at the gates.
- Nothing is built until the map below is complete and Juani approves it. Then it is built one file at a time.

## Received

| Item | Date | Notes |
| --- | --- | --- |
| General project instructions (`content/handover/project-instructions.md`) | 2026-12-04 | Already covered by `content/canon/` (format, brand, style, editorial), `CLAUDE.md`, the stage skills and the gates. Gap: no role looks at commercial viability yet. |
| 13 — Child Development, Psychology & Family Experience (`content/handover/role-13-child-development.md`) | 2026-12-04 | First draft of the adaptation below. |
| 12 — Worldbuilding, Creative Studio & Brand Experience (`content/handover/role-12-worldbuilding-brand.md`) | 2026-12-04 | Two roles in one. Proposal below. |
| 11 — Independent Literary & Editorial Review (`content/handover/role-11-literary-review.md`) | 2026-12-04 | Written for B01. Proposal below. |
| 06 — Book 01 — Design & Layout (`content/handover/role-06-design-layout.md`) | 2026-12-04 | B01 solved the design once; for later books it becomes scripts. Proposal below. |
| 03 — Book 01 — Editorial (`content/handover/role-03-editorial.md`) | 2026-12-04 | The base of `stage-editorial`. Proposal below. |
| 09 — Financial Control, with the PM authorization of 2026-12-03 (`content/handover/role-09-financial-control.md`) | 2026-12-04 | The model moves from Google Sheets to files plus a script. Proposal below. |
| 07 — Amazon KDP, with the PM authorization of 2026-12-02 (`content/handover/role-07-amazon-kdp.md`) | 2026-12-04 | Account setup is done; per-book work goes to `stage-release`. Proposal below. |
| 08 — Marketing & Sales, with the PM authorization of 2026-12-03 (`content/handover/role-08-marketing-sales.md`) | 2026-12-04 | Needed now for the B01 launch, not after the pilot. Proposal below. |

## Role map

Status: `Pending` (Juani may still send it), `Received`, `Mapped` (not sent; mapped from the current system), `Approved`, `Built`.

| Role | Status | Current home or proposed form |
| --- | --- | --- |
| 00 — Project Management | Mapped | `project-manager` skill (exists) |
| 01 — Character Bible | Mapped | `content/canon/characters/` and the reference sheets in Drive; new designs made by `stage-art` at G3a |
| 02 — Story Bible | Mapped | `content/canon/series.yaml`, `editorial.md`; continuity through `check-canon` |
| 03 — Book 01 Editorial | Received | `stage-editorial` skill; proposal below |
| 04 — Book 01 Illustrations | Mapped | `stage-art` skill, `check-visual` checklist and image scripts; see "Illustration risk" |
| 05 — Book 01 Activities | Mapped | Part of `stage-editorial` (activity text) and `stage-art` (activity art); no own skill |
| 06 — Book 01 Design & Layout | Received | Scripts `build` and `preflight`, typography in canon, cover in `stage-release`; proposal below |
| 07 — Amazon KDP | Received | `stage-release` skill and `kdp-metadata` checklist; proposal below |
| 08 — Marketing & Sales | Received | Skill `marketing`, paired with 12b; proposal below |
| 09 — Financial Control | Received | Skill `finance` plus a script; proposal below |
| 10 — Brazilian Market | Mapped | Later. A `pt-BR` spec per book, the same `build` script, a local platform to research then |
| 11 — Independent Literary & Editorial Review | Received | Agent `literary-reviewer` plus checklist `check-literary`; proposal below |
| 12 — Worldbuilding, Creative Studio & Brand Experience | Received | Split in two; proposal below |
| 13 — Child Development, Psychology & Family Experience | Received | Proposal below |

## Role 13 — proposal (not approved)

- Form: skill `child-development-specialist`, because it must hold a conversation with Juani.
- Keeps: a critical partner, not a researcher who only confirms; evidence, interpretation and creative proposal kept apart; the child's and the caregivers' view; individual, cultural and neurodiversity variability; independent research with traceable sources.
- Drops: the Google Docs links and writing to Drive; the principles and matrix fields already in `content/canon/child-development.md`; the long-term product vision.
- Changes: the 60-experience matrix is built book by book. A book's five experiences enter the matrix when Juani approves them at G1. Gate CD-B consolidates the matrix at the end. This answers open decision 0 of the B02 brief.
- Writes to: `content/development/` (proposed), with `matrix.csv` and `sessions/YYYY-MM-DD-topic.md`. Needs decision record 0002 and a row in "Who writes where".
- Boundary: `stage-development` is the only writer of `brief/`. The specialist feeds it.
- First session: B02, starting from the existing draft brief and its three open G1 decisions.

## Role 12 — proposal (not approved)

The role holds two jobs that work at different times.

**12a — Worldbuilding (needed now).**

- Form: skill `worldbuilding`. It proposes additions to the world: places, timeline, traditions, symbols, seasons, links between books.
- Much of the "World Bible" already exists in canon: `locations/atlas.md` and L01 to L08, `symbols.md`, `characters/roster.md`, `series.yaml`. The skill extends these files through proposals; it does not build a parallel bible.
- Keeps: three labels for every idea (approved canon, expansion proposal, non-canon commercial content); no spoilers of future books; book age is not reader age.
- Writes to: a proposals home in `content/` (to define with role 13). Canon changes only at a gate.
- For the B02 pilot it designs L02, the sapling and Deer's first meeting before G3a.
- The values architecture (section 4) moves to role 13, which owns the evidence. Role 12a only checks story coherence.

**12b — Creative studio and commercial brand (after the pilot).**

- Form: skill `brand-studio`, built when B02 approaches G4, together with role 08.
- Keeps: the creative benchmark; three creative territories before any volume production; the Commercial Brand Bible kept apart from the editorial identity in `brand.md`; adult-facing channels that protect children's privacy.
- Writes to: `content/marketing/` (text) and `marketing/` in Drive (images).
- Every image batch needs Juani's go (spending rule).

**For both.**

- The 10 excellence criteria (scale 1 to 5, target 40 of 50, none below 3, critical errors block) become a checklist `check-creative` for the verifier.
- The W1 to W4 gates are series gates, not book gates, like CD-B in role 13. They need a home: a series-level `content/gates.md` (proposed).
- Drops: Google Docs and Drive as the source; updating the old Project Tracker; the DRAFT, REVIEW, APPROVED labels in file names (status lives in data, not names).

## Role 11 — proposal (not approved)

- Form: a second independent agent, `literary-reviewer`, with a clean context. It does not replace the `verifier`. The verifier checks work against written rules and sends taste to open questions. This role is judgment: it looks for how to raise the quality, not for rule breaks.
- The rule-based part (US English, length, no moralizing, as written in `content/canon/editorial.md`) stays in the `check-literary` checklist for the verifier.
- Keeps: the three readings (first spontaneous read, read-aloud, editorial diagnosis); the report structure; findings tied to page and scene code; why each problem affects the reader; short examples in US English; no full rewrite; structural changes as separate recommendations; separating a simulated read-aloud from a real one; no visual comments on pages it could not inspect; no praise for effort.
- Generalized: the book-specific points (B01's star, birthday, ending) are not in the agent. Each run takes its investigation points from the book's brief and `book_spec.json`.
- When it runs:
  - G2, on the manuscript: text, arc, read-aloud. No text and image review yet.
  - G4, on the layout PDF in page order: the full review, text and images together.
- Output: the agent never writes files. The project manager saves its report to `content/books/Bnn-slug/reviews/literary-G2.md` (or `-G4`) and puts a summary in `gates.md`. Needs a row in "Who writes where".
- Language: the report file is in English, like every file. Juani gets the summary in his language. This replaces "written in Brazilian Portuguese".
- B01 history: the review ran twice on 2026-12-03 (V01: revision required; V08: approved, literary ready), with a conversation about the ending in between. Kept as sent in `content/books/B01-nunos-little-world/reviews/2026-12-03-literary-review.md`.
- Method to adopt from those reports: a 0 to 10 score on ten literary dimensions; text counts (words per scene, repeated words); a resolution matrix on the second run against the first; acceptance criteria with evidence and limits for each; and a warning against changing text that already works.
- The lessons for writing (text that adds what the image cannot, one consistent narrator voice, a thread that links the scenes, recurring symbols with a purpose, an ending that closes before it promises) feed `stage-editorial` when it is built. Book examples stay in `content/`.
- No real read-aloud test with people: it was not done for B01 and is not planned for later books (Juani, 2026-12-04). The reviewer still labels its read-aloud review as simulated and never counts a real test as a criterion that blocks a gate.

## Role 06 — proposal (not approved)

- The role was written to invent the design once, for B01. That work is done: format, pagination, margins and cover rules are in `content/canon/format.md`. For B02 on, layout is reuse, not design.
- Form: no skill. It becomes tools and canon:
  - Script `build`: generalized from the B01 build script (in `B01-source.zip`, B01 release folder in Drive). It reads `book_spec.json` and `art/final/`, and writes the interior PDF to `layout/` in Drive. Text stays apart from the art, so a translation is one more spec file (`pt-BR`), not new art. This replaces "editable files for translation".
  - Script `preflight`: the technical print checklist (page count, real 300 DPI, margins, embedded fonts, cover size from the page count).
  - Cover: the design brief lives in `cover/cover.md` (written by `stage-release`); the cover art follows the art stage rules and needs an image batch go.
- Gap in the canon: typography (fonts, sizes, text position, numbering) is not in `format.md`. It lives only inside the B01 build files. Extract it to the canon when the build script is generalized, approved at a gate.
- Keeps: no preliminary art in a final layout; no final layout before every text and every illustration is approved (G2 and G3b closed); check current KDP rules before computing the cover; no file approved without the technical check and Juani's go.
- When: before G4 of B02, as listed in `docs/pipeline.md`.

## Role 03 — proposal (not approved)

- Form: skill `stage-editorial`, generic for every book. Built right before the B02 manuscript work starts, after G1.
- Input: the brief approved at G1. The B01 role revised an existing storyboard; from B02 on the skill writes from the brief.
- Output, in the stage's own folders:
  - `manuscript/manuscript.md`: the storyboard. For each scene: text, emotion, narrative purpose, visual description, characters, location. Plus front matter, closing and the next-book page.
  - `book_spec.json`: scenes and activities in page order, with their final text only.
  - `art/illustrations.csv`: one `planned` row per scene and activity, with the visual description.
- Keeps: a beginning, a middle and an end; no repetitive scenes; consistent chronology and physical growth; short, natural, poetic US English; text apart from the art; no illustrations in this stage; proposed changes recorded, with Juani's go before they become official (G2).
- Adds the B01 literary lessons (see role 11) as writing rules, and the checks before G2: `verifier` with `check-canon` and `check-literary`, then `literary-reviewer`.
- The book-specific premises (theme, central message) are not in the skill; they come from `series.yaml` and the brief.

## Role 09 — proposal (not approved)

- Clash: the model lived in Google Sheets (`finance/financial-control.gsheet` in Drive). Agents cannot read a Google Sheet (principle 3), so the model would stay out of reach of the team.
- Form: skill `finance` plus script `finance`. The data are files; the formulas are code; a spreadsheet is only an output to look at.
  - `content/finance/assumptions.yaml`: every parameter (price, print cost, royalty rate, withholding, ad spend), each labeled `confirmed`, `approved` or `hypothesis`, with source and date.
  - `content/finance/expenses.csv`: real spending with proof only, one row per expense. Image costs keep their own log (`content/logs/image-costs.csv`) and are summed in.
  - `finance/kdp-reports/` in Drive: KDP exports as downloaded, never edited (already in the conventions).
  - The script computes royalty and margin per copy, break-even, three scenarios, a 12-month projection, ads break-even (ACOS, ROAS, CAC), cash flow and payback. It writes a report to `content/finance/reports/` and, if Juani wants it, an xlsx to `finance/` in Drive to look at.
- Keeps: real data, approved premises and hypotheses kept apart; current KDP rates checked before any decision; retail sales are not publisher income and royalties are not profit; no forecast taken as a result; no unproven expense recorded.
- When: not needed for the pilot's gates. The pilot measures the real cost of making one book (images plus Claude usage), which is the first real number for the model. Build after B02 closes G4, or earlier if Juani wants the B01 numbers now.
- Stops for: any ad spending or contract (Juani's go).

## Role 07 — proposal (not approved)

- The role mixed two kinds of work. One-time account work (author account from Brazil, tax forms, payments, withholding, ISBN source, trademark check) is done or decided: B01 went to KDP on 2026-12-04. Its records belong in `admin/` in Drive, as the conventions say. Per-book work repeats for every book.
- Form for the per-book work: skill `stage-release` plus checklist `kdp-metadata` for the verifier, built before G4 of B02.
  - `stage-release` fills `release/listing.yaml` (template exists): title, series number, description, reading age, keywords, categories, AI disclosure, ISBN, print data, price. Keywords and categories research is shared with role 08.
  - `kdp-metadata` checks the listing and the files against KDP rules: required fields, limits, AI disclosure, trim, page count, cover size from the KDP calculator.
  - Every KDP rule in the checklist carries the date it was last checked against the official KDP help pages. A rule older than the release is checked again first. Required rules and recommendations are kept apart.
- Juani does every step in KDP: upload, price, proof order, publish. The team prepares the files and a step-by-step upload list; it never acts in the account.
- Keeps: official, current sources only; tax notes are never professional advice; no publishing, price change or commercial action without Juani's go.
- Open item already in `docs/pipeline.md`: confirm the reading age before the B02 listing.
- Question for Juani: does the B01 KDP research and checklist (from this role) exist as a file? If yes, it seeds `kdp-metadata` and saves a full research round.

## Role 08 — proposal (not approved)

- Timing changes the plan: B01 is in KDP now, at the proof copy step. Its launch is current work and runs in parallel with the B02 pilot. Marketing cannot wait until after the pilot.
- Form: skill `marketing`, for strategy and campaigns. Role 12b (`brand-studio`) makes the visual pieces. Two skills with one boundary: `marketing` decides what, for whom, where and when; `brand-studio` makes how it looks. If the work proves small, they merge into one skill.
- Strategy deliverables, in `content/marketing/`: benchmark, buyer segments, positioning and value proposition, a check of the B01 description, keywords and categories, launch plan (organic and paid), channel plan (Amazon Ads, Instagram, Pinterest), content calendar, budget proposal, indicators and success criteria, growth plan for later books.
- Campaigns: text in `content/marketing/campaigns/YYYY-MM-slug/`; images and mockups in `marketing/campaigns/YYYY-MM-slug/` in Drive (already in the conventions). This replaces the old `07_Marketing_and_Sales` folder.
- It also covers the commercial viability gap found in the general project instructions.
- Keeps: the gentle, poetic, family tone; Nuno never a generic marketing mascot; the approved visual identity; verified market data, hypotheses and recommendations kept apart; no invented sales, reviews or results; reuse approved art before making new images.
- Stops for: publishing anything, ad spending, new external accounts, a public launch date, any listing or price change. Each is Juani's go.
- Interfaces: keywords and categories with `stage-release`; ads budget and results with `finance`.
- Question for Juani: did the old setup produce marketing work worth keeping (benchmark, Commercial Brand Kit V01, the B01 KDP description and keywords)? If yes, bring it; the skill starts from a diagnosis of what exists.

## Juani's priorities (2026-12-04)

- The roles that matter most: editorial, illustration, and the conversation roles (child development and worldbuilding). The conversation roles also feed a future website about Nuno's world.
- The obvious roles (00, 01, 02, 05, 10) were not sent; they are mapped from the current system.
- Illustration is the biggest risk of the handover: it took the most time in B01, and AI image models struggle to keep a character's features across images.

## Illustration risk

How the system attacks it, to build into `stage-art`:

- Every generation sends the approved reference sheets (from `content/canon/references.csv`) as input images, never only a text description of the character.
- A new character age or design gets its own reference sheet first, approved at G3a, before any scene uses it.
- Calibration before volume: three scenes at G3a test the method, the model and the cost. No full batch until G3a closes.
- Drafts at low quality and low cost; Juani picks; the final is rendered from the chosen draft as a reference.
- `check-visual` compares each candidate against its reference sheet (face, ears, markings, proportions, anatomy) before Juani sees it. Failed candidates never reach him.
- A scene that keeps failing is marked `blocked` and simplified, instead of spending more attempts.
- Every call is logged with its cost; Juani gives the go per batch.

## Build order (approved 2026-12-04)

The critical path stays as small as planned before the handover. The other roles join only where they add value to the pilot.

| When | What | Roles |
| --- | --- | --- |
| Now, before G1 of B02 | Decision record 0002 (homes for `content/development/`, `content/handover/`, book `reviews/`, series `content/gates.md`); skill `child-development-specialist` | 13 |
| When Juani decides | Skill `marketing` for the B01 launch, in parallel with the pilot | 08 |
| After G1 | Skill `stage-editorial`, checklist `check-literary`, agent `literary-reviewer` | 03, 05, 11 |
| Before G3a | Skill `stage-art` (it also designs L02, the sapling and Deer), checklist `check-visual`, script `image_gen` | 04, 01, 12a |
| Before G4 | Skill `stage-release`, checklist `kdp-metadata`, scripts `build` and `preflight`, typography in canon | 07, 06 |
| After the pilot | Skills `worldbuilding`, `brand-studio`, `finance`; Brazilian market | 12a, 12b, 09, 10 |
