# Practical B9 (starter): fix a bug and add a feature with Claude Code, then check its work (30 min)
`starter/` = the leave calculator (one failing test on purpose) + `test_encash.py` (4 new failing tests).
1. Copy `starter/` to a new folder, `git init`, commit. Run `python -m pytest -q` and note what fails.
2. Plan mode: "Explain why the tests fail. Do not edit anything."
3. Fix with limited tools: "Fix leave.py (not the tests) so all tests pass, then run python -m pytest -q", e.g.
   `claude -p "..." --permission-mode acceptEdits --allowedTools "Read" "Edit" "Bash(python -m pytest *)" --max-budget-usd 0.50`
4. Read the diff (`git diff`). Look for hard-coding to the tests (e.g. `if used == 17.5`). Run the tests yourself. Commit.
5. Record: the diff, the test result, the cost line from the JSON output, and anything you rejected.
