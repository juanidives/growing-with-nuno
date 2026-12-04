# Growing with Nuno

Production system for a 12-book coloring storybook series for young children, sold on Amazon KDP (US market first). Juani owns the project and approves every gate.

@docs/conventions.md

## Paths

- Repository: `C:\Workspace\growing-with-nuno`
- Google Drive root: `G:\Meu Drive\Projetos\Growing with Nuno`
- Private content repository: `content/` (decision 0001).
- A book uses the same folder name in both places: `content/books/Bnn-slug/` here, `books/Bnn-slug/` in Drive.

## How to work with Juani

- He writes in Spanish or Portuguese. Answer in the language he uses. Write every file in English.
- Work on one file at a time. Say what you plan to write, write it, then stop for his review.
- When he makes a decision in Spanish or Portuguese, show the English wording before you save it.
- Juani runs every git command. Never run git.

## Stages

| Stage | Skill | Gate |
| --- | --- | --- |
| Brief | `stage-development` | G1 |
| Manuscript | `stage-editorial` | G2 |
| Art | `stage-art` | G3a, G3b |
| Release | `stage-release` | G4 |

Load the stage skill before you start a stage. When the stage work is done:

1. Run the `verifier` agent with the stage's checklist.
2. Fix what it finds, or list what you could not fix.
3. Write the verifier summary and the open questions to `gates.md`.
4. Ask Juani for the gate decision.

## Hard rules

- Never read `.env`.
- Never delete files in Google Drive.
- Never edit `content/canon/` without Juani's approval at a gate.
- Never copy creative details from `content/` into skills, agents, templates or any file outside `content/`.
- Never generate images without Juani's go for that batch.
- Never write outside the current stage's folders (see "Who writes where" in the conventions).
