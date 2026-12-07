# 0007 — The financial model lives in files

## Status

Proposed — 2026-12-06. Juani asked for it in the conversation. Accepted when Juani merges the pull request.

## Context

The financial model was a Google Sheet, which the agents do not work from (conventions, principle 3). The first marketing plan made its own estimates and ignored it. The skill was planned for after the pilot, but a published book already needs budget and price decisions.

## Decision

1. The `finance` skill is built now. It works beside the stages, like `marketing` (decision 0006).
2. Values live in `content/finance/`, each with a status, a source and a date. Formulas live in `scripts/finance.py`.
3. Every plan that uses money quotes the finance report.
4. The old sheet stays in Drive as history and is not updated.

## Consequences

- `docs/conventions.md`, `docs/pipeline.md`, `CLAUDE.md`, `README.md`, `marketing` and `project-manager` point to the new home.
- No business number is written in a public file (decision 0001).
