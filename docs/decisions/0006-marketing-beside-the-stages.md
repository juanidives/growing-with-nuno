# 0006 — Marketing runs beside the book stages

## Status

Proposed — 2026-12-06. Accepted when Juani merges the pull request.

## Context

A published book needs marketing while the next book is still in production. The rule "never start the next stage while a gate is open" keeps one book's stages in order; marketing a published book is not a stage of the next one.

## Decision

1. The `marketing` skill works only on published books, beside the stages of the book in production. An open gate does not stop it.
2. One skill covers strategy and pieces. A separate `brand-studio` skill is built only if the work outgrows it.
3. The skill writes only in `content/marketing/` and in `marketing/` in Drive.
4. The `verifier` checks pieces with `check-creative` before Juani sees them.
5. Juani publishes, pays, opens accounts and approves every price or listing change.

## Consequences

- `docs/conventions.md` gains the skill in "Who writes where".
- `docs/pipeline.md` and the `verifier` gain the skill and the checklist.
