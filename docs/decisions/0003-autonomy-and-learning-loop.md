# 0003 — Autonomy and learning loop

## Status

Accepted — 2026-12-04

## Context

Until now, every system file (skill, agent, checklist, script, doc) was built one at a time, and each one waited for Juani's review. That kept Juani writing in every session. He wants a team that works on its own, with him only at the gates, and that gets better from book to book.

An agent does not remember a conversation once it ends. What carries over is what is written: the repository, the skills, the canon and the project memory. Agents like OpenClaw or Hermes learn the same way, by writing files, but they do it on their own without being asked.

## Decision

1. The project manager builds system files without stopping for review. The `verifier` checks each new skill or checklist against decision 0001 (no creative details outside `content/`) before it is used. Juani reviews the system changes in one batch when the next gate closes, or earlier if he wants.
2. The project manager still stops for: gate decisions, spending money, changes to `content/canon/`, and anything that cannot be undone.
3. Learning loop. At the end of every work session and at every gate, the project manager writes a retrospective in `content/logs/lessons.md`: what worked, what failed, what changed. Then it updates the skills, checklists or memory the lesson affects. A lesson that stays only in the log has not been learned.
4. A `Stop` hook (`scripts/hooks/retro_check.py`) reminds the agent to write the retrospective when files changed today and `lessons.md` has no entry for today.
5. Later: scheduled runs that move the next step forward on their own and notify Juani on WhatsApp (through n8n) only when a gate needs him.

## Consequences

- `CLAUDE.md`: the rule "System files: one file at a time, then stop for his review" changes to point 1.
- The `project-manager` skill gains the retrospective step.
- B02 is the pilot: Juani takes part more while the path is built. The goal for B03 is that he only decides at the gates.
- Risk: more system change between reviews. Mitigation: the verifier check, the batch review at each gate, and git history (Juani commits).
