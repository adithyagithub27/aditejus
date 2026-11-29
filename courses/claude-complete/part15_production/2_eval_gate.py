"""Lesson 15, step 2: an eval GATE. Run the lesson-13 eval and refuse to ship when the score drops.
In CI this step fails the workflow (exit code 1) if fewer than MIN_PASS of the 8 cases pass,
so a prompt change that breaks answers can never be deployed by accident."""
import json, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
sys.path.insert(0, str(HERE.parent / "part13_structured"))
from claude_client import get_client
import importlib
ev = importlib.import_module("3_mini_eval")

MIN_PASS = 7


def main():
    client = get_client()
    cases = json.loads((HERE.parent / "part13_structured" / "eval_cases.json").read_text(encoding="utf-8"))
    rows = ev.score(client, cases)
    passed = sum(r["ok"] for r in rows)
    for r in rows:
        if not r["ok"]:
            print(f"FAIL  want={r['label']} got={r['got']}  {r['text']}")
    print(f"score {passed}/{len(rows)}, gate needs {MIN_PASS}")
    print(client.summary())
    client.save_usage("p15_eval_gate")
    if passed < MIN_PASS:
        print("GATE FAILED: do not deploy this prompt")
        sys.exit(1)
    print("GATE PASSED: safe to deploy")


if __name__ == "__main__":
    main()
