# 0002 — Homes for the roles from the handover

## Status

Accepted — 2026-12-04

## Context

The project began in ChatGPT with 14 role areas (see `content/handover/handover.md`). Several roles produce work that has no home in the current layout:

- The child development role builds a 60-experience matrix and holds research conversations.
- The literary review role writes long reports for each book.
- Some gates belong to the whole series, not to one book: CD-B (the development matrix) and the creative gates of the worldbuilding role.
- The original role texts must be kept as the source of each adaptation.

## Decision

1. `content/development/` holds the child development work:
   - `matrix.csv`: one row per experience, using the matrix fields in `content/canon/child-development.md`.
   - `sessions/YYYY-MM-DD-topic.md`: one file per conversation, with sources, options discussed and decisions.
2. The matrix is built book by book. A book's five experiences become `selected by Juani` when its G1 closes. Gate CD-B consolidates all 60 at the end. Book production does not wait for the full matrix.
3. `content/books/Bnn-slug/reviews/` holds review reports for the book (literary and others), named `YYYY-MM-DD-topic.md`. Reviewer agents never write files: the project manager saves their reports.
4. `content/gates.md` holds the series gates (CD-B and later creative gates), with the same format as a book's `gates.md`.
5. `content/handover/` holds the original ChatGPT role texts, as sent. Never edited.
6. New commit scopes in `content/`: `development` and `handover`.

## Consequences

- `docs/conventions.md` gains these folders in the layout, in "Who writes where" and in the commit scopes.
- Open decision 0 of the B02 brief (release B02 before the full matrix) is answered by point 2. Juani confirms it at G1.
- The `child-development-specialist` skill writes only in `content/development/`. `stage-development` stays the only writer of `brief/`.
