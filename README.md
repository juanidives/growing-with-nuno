# Growing with Nuno

Production system for the *Growing with Nuno* coloring book series (12 books, Amazon KDP).

| What | Where |
| --- | --- |
| The system: rules, decisions, templates, scripts, agents and skills | This repository |
| Creative work and business data | A private repository, mounted as `content/` |
| Images and PDFs | Google Drive |
| Secrets | `.env` |

Rules: `docs/conventions.md` · Decision records: `docs/decisions/`

## Setup

```
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
```

Scripts run with `.venv/Scripts/python`. Hooks in `scripts/hooks/` use only the standard library and run with the system Python. A new package enters `requirements.txt`, pinned, only with the script that uses it.
