#!/usr/bin/env bash
# Run every Part B API demo and save one log per demo (same format as rec/*.log).
# Real run:    ANTHROPIC_API_KEY in env  ->  bash ci/run_all.sh outputs
# Offline run: CLAUDE_MOCK=1 bash ci/run_all.sh rec_mock
set -uo pipefail
cd "$(dirname "$0")/.."
OUT="${1:-outputs}"; mkdir -p "$OUT"; OUT="$(cd "$OUT" && pwd)"
export CLAUDE_USAGE_FILE="$OUT/usage.jsonl"; : > "$CLAUDE_USAGE_FILE"
PY="${PYTHON:-python}"
run() {  # run <log name> <args...>   (ONLY="a b" runs just those demos)
  local name="$1"; shift
  if [ -n "${ONLY:-}" ] && [[ " $ONLY " != *" $name "* ]]; then return; fi
  local t0; t0=$(date +%s.%N)
  { echo "~/claude-complete\$ python $*"; "$PY" "$@"; local rc=$?
    echo "[exit $rc, $("$PY" -c "print(round($(date +%s.%N)-$t0,1))") s]"; } > "$OUT/$name.log" 2>&1
  echo "---- $name"; tail -n 3 "$OUT/$name.log"
}
run p10_first_call     part10_api/1_first_call.py
run p10_stream         part10_api/2_stream.py
run p10_system_prompt  part10_api/3_system_prompt.py
run p10_chat_memory    part10_api/4_chat_memory.py
run p11_agent          part11_tools/agent.py
run p11_agent_travel   part11_tools/agent.py "I travelled 3 days to Millbrook for work. What is my total food allowance?"
run p12_list_tools     part12_mcp/1_list_tools.py
run p12_claude_mcp     part12_mcp/2_claude_with_mcp.py
run p13_extract        part13_structured/1_extract.py
run p13_prompt_cache   part13_structured/2_prompt_cache.py
run p13_mini_eval      part13_structured/3_mini_eval.py
run p14_ask            part14_capstone/study_buddy.py ask "What is input tax credit?"
run p14_ask_missing    part14_capstone/study_buddy.py ask "Who won the 2010 football World Cup?"
run p14_quiz           part14_capstone/study_buddy.py quiz "accounting"
run p15_errors       part15_production/1_errors_and_retries.py
run p15_eval_gate    part15_production/2_eval_gate.py
run p15_batch        part15_production/3_batch.py
run p15_cost_report  part15_production/4_cost_report.py "$OUT/usage.jsonl" 100
cp part13_structured/expenses.csv part13_structured/eval_result.json "$OUT/" 2>/dev/null || true
