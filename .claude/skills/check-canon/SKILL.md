---
name: check-canon
description: Checklist to verify that any piece of book work (brief, manuscript, prompts, illustrations, listing) agrees with the series canon in content/canon/. Used by the verifier agent at every gate.
---

# Check: canon

Check the work against the canon. Every item points to the file that holds the rule. Read that file; never rely on memory.

## 1. Series

Source: `content/canon/series.yaml`

- The book id exists, and the work matches its age range, focus and core value.
- The experiences in the work match the book's experiences, or the difference is approved in `gates.md`.
- Approved items stay approved. Proposed items are treated as proposals.

## 2. Characters

Sources: `content/canon/characters/roster.md` and one file per character.

- Every character in the work is `approved` in the roster, or its activation is approved in `gates.md`.
- Names follow the naming rule in the roster.
- Each character keeps the identity, personality and rules of its file, at the right age.
- Characters without a visual design are flagged before any art is made.

## 3. Locations

Sources: `content/canon/locations/atlas.md` and the `Lnn` files.

- Every place in the work maps to a location id.
- A `proposed` location used for the first time is flagged: it needs design and approval at G3a.
- No new geography, distances or routes without approval.

## 4. Symbols

Source: `content/canon/symbols.md`

- Recurring objects follow their rules.
- Objects that belong to later books do not appear earlier.

## 5. Continuity

Sources: `content/books/` (earlier books) and `content/canon/editorial.md`.

- Promises made at the end of the previous book (its `back_matter.next_text`) are kept.
- Frozen books are never changed.
- Timeline and ages agree with earlier books.

## 6. Editorial and development principles

Sources: `content/canon/editorial.md` and `content/canon/child-development.md`.

- The work teaches through experience, without morals or speeches.
- Important moments show both the child's view and the caregivers' view.
- Sensitive topics follow their written guidance.
- No stereotypes of species, family, gender, ability or culture.

## 7. Language

Source: `CLAUDE.md`

- Files are in English. Book text is US English only, with no Spanish or Portuguese words.
