---
name: check-literary
description: Checklist to verify a manuscript against the written editorial and format rules (structure, counts, character rules in the text). Used by the verifier agent at G2. Taste belongs to the literary-reviewer agent, not here.
---

# Check: literary rules

Check the manuscript against written rules only. Every item points to the file that holds the rule. Read that file; never rely on memory. Matters of taste go to open questions.

## 1. Structure and counts

Sources: `content/canon/format.md`, `content/canon/editorial.md`

- The number of scenes and activities matches the format.
- `book_spec.json` lists scenes and activities in page order, and every text in it matches `manuscript/manuscript.md` word for word.
- Every scene and activity has a `planned` row in `art/illustrations.csv`, and no row is missing a scene.
- Front matter, closing line and the next-book page are filled.
- The story follows the shape in `editorial.md` (Structure of every book).

## 2. The brief

Source: the book's `brief/brief.md` and `gates.md`

- Every core experience appears, in the order of the story path, unless `gates.md` records a change.
- Every approved decision in the brief is kept.
- The manuscript notes of the brief are answered or listed as open questions.

## 3. Continuity with the previous book

Sources: the previous book's `book_spec.json`, `content/canon/editorial.md`

- The previous book's `back_matter.next_text` promise is kept.
- The last page announces the next book from `content/canon/series.yaml`. A working title is flagged as provisional.

## 4. Text and art

Source: `content/canon/editorial.md` (Structure of every book)

- Text is short and sits apart from the art: no text that must appear inside an illustration.
- Language and morals are checked by `check-canon` (sections 6 and 7).

## 5. Character rules in the text

Sources: `content/canon/characters/`, `content/canon/editorial.md` (Continuity)

- No scene text or visual description breaks the character rules in `content/canon/characters/` or the Continuity section of `editorial.md`.
- An action the character rules do not cover yet is described neutrally and listed for G3a.

## 6. Readers

Source: `content/canon/editorial.md` (Readers)

- Activities fit the suggested reader age.
- Activities do not assume the reader's family.

