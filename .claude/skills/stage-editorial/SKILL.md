---
name: stage-editorial
description: Runs the manuscript stage of a book. Writes the storyboard and the book text from the brief approved at G1, fills book_spec.json and the planned rows of illustrations.csv, and takes the manuscript to gate G2. Use when a book's G1 is closed or Juani works on a manuscript.
---

# Stage: editorial (manuscript to G2)

## Goal

A manuscript Juani can approve at G2: every scene, activity and editorial page with its final text, and a visual description the art stage can draw from. No illustrations and no prompts; that is the art stage.

## Read first

1. The book's `brief/brief.md` and `gates.md` (the G1 decision and anything it changed).
2. `content/canon/series.yaml`: the book's entry, and the next book's entry for the last page.
3. `content/canon/editorial.md` and `content/canon/format.md`.
4. `content/canon/child-development.md`.
5. `content/canon/characters/roster.md` and the file of every character the book uses.
6. `content/canon/locations/atlas.md` and every location the book uses.
7. `content/canon/symbols.md`.
8. The previous book's `book_spec.json` (its voice, and the promise in `back_matter.next_text`) and its `reviews/`: the literary lessons of the series live there.

## Writes only in

The book's `manuscript/`, `book_spec.json`, and the `planned` rows of `art/illustrations.csv`.

## Outputs

1. `manuscript/manuscript.md`, the storyboard:
   - Header: book id, title, status, sources, narrator voice in one line.
   - Front matter: copyright lines, dedication, welcome title and text.
   - One block per scene, in page order, grouped by the movements of the brief's story path:

     ```text
     ### S001
     Text: <final book text>
     Experience: <CD-Bnn-Enn, or "bridge">
     Emotion: <Nuno's feeling; the adults' when it matters>
     Purpose: <what this scene adds to the story>
     Visual: <what the illustration shows, in one or two sentences, with room to color>
     Characters: <ids>   Location: <Lnn>
     ```

   - One block per activity: title, text, visual.
   - Back matter: closing line and the next-book page.
   - Open questions for G2, numbered, each with options and one recommendation.
2. `book_spec.json`: `front_matter`, `scenes`, `activities` and `back_matter` with the final text only, in page order. Same text as the manuscript, word for word.
3. `art/illustrations.csv`: one `planned` row per scene and per activity (`Bnn-Snnn`, `Bnn-Annn`), with the visual description, characters and location. Status `planned`, attempts 0, cost 0.00.

## Writing rules

- Count and pages come from `format.md`. The brief's story path decides the arc; the movements are not chapters.
- One narrator voice for the whole book. Keep the series voice of the previous book unless a gate changed it.
- Each text adds what the image cannot show: a thought, a question, an expectation, a feeling, or a link to the scene before. A caption that repeats the picture is a weak scene.
- A thread runs through the scenes: a want, a small doubt or a wait that the reader can follow and root for. Tension can be small (a try, a wait, a surprise); it never needs danger.
- Short, natural US English that reads aloud well: rhythm, sound, a page-turn when a scene ends on a question or a pause. No word the reader cannot hear the meaning of.
- No morals or speeches. An adult may say one short, warm line; the story shows the rest.
- Vary the soft words. Tender adjectives lose force when every page uses them.
- Recurring symbols appear with a purpose, never as decoration on every page.
- The ending closes the book's own story before it opens the next one.
- Never describe something the canon has not designed yet as fixed (an object's look, a place's layout, an action the character rules do not cover yet). Keep the text neutral and list it for G3a.
- Every text and visual description follows the character rules in `content/canon/characters/` and the Continuity section of `editorial.md`, gestures included.
- The story shape of `editorial.md` (Structure of every book). No two scenes do the same job. Chronology and the hero's growth stay consistent from scene to scene.
- Both perspectives, child and caregivers, in every core experience.
- Activities fit the reader's age (`editorial.md`, Readers), not the hero's age, and never assume the reader's family.
- Every scene leaves room to color: few characters, clear shapes, no crowded backgrounds.

## Working with Juani

- He writes in Spanish or Portuguese; the manuscript is in English. Before saving a decision, show the English wording.
- Ask nothing inside the stage that the brief or the canon already answers. Collect real choices as open questions for G2.
- Never rewrite an approved decision. A change to the brief or the canon goes to the open questions.

## Closing the stage

1. Run `.venv/Scripts/python scripts/validate_specs.py Bnn` and `.venv/Scripts/python scripts/lint_markdown.py`, and fix every failure.
2. Run the `verifier` agent with the book id, stage `manuscript` and the files `manuscript/manuscript.md`, `book_spec.json` and `art/illustrations.csv`. Fix blockers and majors.
3. Run the `literary-reviewer` agent on the same files. The project manager saves its report as `reviews/YYYY-MM-DD-literary-review.md`. Apply the changes that make the text better without breaking a decision; list the rest as open questions. Never change text the reviewer says already works.
4. The project manager writes both summaries and the open questions in the G2 section of `gates.md`.
5. Open the pull requests as the `project-manager` skill describes (decision 0004). The PR body asks Juani for the G2 decision.
6. After the merge, on the next stage's branch: set `gates.G2` to the merge date and `stage` to `art` in `book_spec.json`. The project manager writes his decision in `gates.md`.
