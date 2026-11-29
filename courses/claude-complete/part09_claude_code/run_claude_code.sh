#!/usr/bin/env bash
# Lesson 9 real run (in CI): Claude Code fixes the failing tests in leave_calc/, headless.
# Uses ANTHROPIC_API_KEY from the environment. Cheap and bounded: Haiku 5.5 and a hard budget.
# Flags checked on Claude Code 2.1.314 (`claude --help`, 2026-10-30) and
# code.claude.com/docs/en/permission-modes.md: -p, --model, --permission-mode,
# --allowedTools, --output-format, --max-budget-usd; code.claude.com/docs/en/headless.md (2026-10-30):
# --bare is recommended for CI and makes Claude Code use ANTHROPIC_API_KEY (it skips CLAUDE.md,
# so we pass the project CLAUDE.md with --append-system-prompt-file). JSON output has total_cost_usd.
set -euo pipefail
OUT="${1:-outputs}"
mkdir -p "$OUT"
WORK=$(mktemp -d)
cp -r "$(dirname "$0")/leave_calc/." "$WORK/"
cd "$WORK"
git init -q && git add -A && git -c user.email=ci@example.com -c user.name=ci commit -qm "start"

echo "### before: python -m pytest -q" | tee "$OUT/p09_before.log"
python -m pytest -q 2>&1 | tail -4 | tee -a "$OUT/p09_before.log" || true

echo "### claude -p (plan mode: read and propose only)" | tee "$OUT/p09_plan.log"
claude --bare -p "Read this project and explain in 5 short lines why the tests fail. Do not edit anything." \
  --model "${CLAUDE_MODEL:-claude-haiku-5-5}" --permission-mode plan --append-system-prompt-file CLAUDE.md \
  --max-budget-usd 0.30 --output-format json > "$OUT/p09_plan.json"
python -c "import json,sys;d=json.load(open('$OUT/p09_plan.json'));print(d.get('result','')); print('cost_usd', d.get('total_cost_usd'))" | tee -a "$OUT/p09_plan.log"

echo "### claude -p (acceptEdits: fix the code, run the tests)" | tee "$OUT/p09_fix.log"
claude --bare -p "The tests fail. Fix the code in leave.py (not the tests), then run python -m pytest -q and report the result in 3 lines." \
  --model "${CLAUDE_MODEL:-claude-haiku-5-5}" --permission-mode acceptEdits --append-system-prompt-file CLAUDE.md \
  --allowedTools "Read" "Edit" "Bash(python -m pytest *)" \
  --max-budget-usd 0.50 --output-format json > "$OUT/p09_fix.json"
python -c "import json;d=json.load(open('$OUT/p09_fix.json'));print(d.get('result','')); print('cost_usd', d.get('total_cost_usd'))" | tee -a "$OUT/p09_fix.log"

echo "### after: git diff and python -m pytest -q" | tee "$OUT/p09_after.log"
git --no-pager diff | tee -a "$OUT/p09_after.log"
python -m pytest -q 2>&1 | tail -3 | tee -a "$OUT/p09_after.log"
