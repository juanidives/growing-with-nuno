---
name: stage-development
description: Runs the development stage of a book. Builds or finishes the brief (five core experiences, story path, continuity needs, open decisions) and takes it to gate G1. Use when Juani works on a book's brief or asks to start a new book.
---

# Stage: development (brief to G1)

## Goal

A brief Juani can approve at G1: the five core experiences of the book, the story path, and what the later stages need. No scenes and no final text; that is the manuscript stage.

## Read first

1. `content/canon/series.yaml`: the book's entry.
2. `content/canon/child-development.md`: principles, selection method, candidate vectors.
3. `content/canon/editorial.md`.
4. `content/canon/characters/roster.md` and the file of every character the book uses.
5. `content/canon/locations/atlas.md` and every location the book uses.
6. `content/canon/symbols.md`.
7. The previous book's `book_spec.json`: its `back_matter` is a promise this book must keep.
8. The book's current `brief/brief.md` and `gates.md`, if they exist.

## Starting a new book

1. Create `content/books/Bnn-slug/` with `book_spec.json` (from `templates/book_spec.json`, stage `brief`) and `gates.md` (from `templates/gates.md`).
2. Create `brief/brief.md` with the sections below.

## Brief sections

1. **Identity**: focus, Nuno's age, title, core value (quoted literally from `series.yaml`), provisional tagline, premise, difference from the previous book.
2. **The promise from the previous book**.
3. **Development base**: evidence with links. Keep evidence, interpretation and creative proposal apart.
4. **Five experiences**: one row each with ID (`CD-Bnn-E01`), experience, the child's view, the adults' view, where (location ids) and who, values and pillars. Then a short note per experience.
5. **Emotions and learnings**: candidates.
6. **Story path**: movements, not chapters and not a scene count.
7. **Approved decisions**: date, decision, scope. Newest last.
8. **Continuity requirements**: what later stages must respect, and every new design needed at G3a.
9. **Brief for the manuscript stage**.
10. **Open decisions for G1**: numbered, each with its options.
11. **Sources**.

## Working with Juani

- He writes in Spanish or Portuguese; the brief is in English. Before saving a decision, show the English wording.
- For each open decision, give the options with their trade-offs and recommend one.
- Change only the section under discussion. Never rewrite an approved decision.
- A candidate character or a new location needs the activation steps in `roster.md` or `atlas.md`.
- Nuno's worth never depends on success. Both perspectives, child and caregivers, in every experience.

## Closing the stage

1. Every open decision is answered, or Juani defers it explicitly.
2. Run `.venv/Scripts/python scripts/validate_specs.py Bnn` and `.venv/Scripts/python scripts/lint_markdown.py`, and fix every failure. Then run the `verifier` agent with the book id, stage `brief` and the files `brief/brief.md` and `book_spec.json`.
3. Fix blockers and majors. List what stays open.
4. Write the verifier summary and the open questions in the G1 section of `gates.md`.
5. Open the pull requests as the `project-manager` skill describes (decision 0004). The PR body asks Juani for the G1 decision.
6. Juani approves by merging. If he comments, fix on the same branch.
7. After the merge, on the next stage's branch (`bNN/g2-manuscript`): set `gates.G1` to the merge date and `stage` to `manuscript` in `book_spec.json`. The project manager writes his decision in `gates.md`.
