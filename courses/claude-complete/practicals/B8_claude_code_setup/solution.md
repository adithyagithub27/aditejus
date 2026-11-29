# Practical B8 (worked example)
`claude --version` on the course machine printed 2.1.314 (2026-10-30); yours may be newer.
CLAUDE.md for the leave calculator (this is the one shipped in `part09_claude_code/leave_calc/CLAUDE.md`):
```
# Project notes for Claude
- Python 3.10+, no extra packages. Run tests with: python -m pytest -q
- Leave policy: 24 days a year, half days are 0.5, at most 6 days carry over.
- Keep functions small. Do not change a test to make it pass; fix the code.
- Never edit files outside this folder.
```
Why it works: the test command is exact, the business rule (6-day cap) is written down, and the "don't change tests" rule blocks the most common bad fix.
Plan-mode answer you should get: the project computes leave left, carry-over and a report line; tests run with `python -m pytest -q`; one test fails because carry-over is not capped at 6. Nothing was edited (git status is clean).
Modes: exploring -> **plan**; a small fix you will read -> **default** (or acceptEdits with a commit first); CI -> **dontAsk** with an explicit allowed-tools list. bypassPermissions only inside an isolated container/VM.
