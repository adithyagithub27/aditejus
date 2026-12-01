"""Tier 2: the ADVISORY judge score. Repeat each case, decide by pass rate, not by one run.

The hard gate is the code checks (tests/test_code_checks.py). In our runs this small free judge
failed correct answers, so its result is logged and shown in the job summary but never blocks a merge.

    python gate_passrate.py --repeats 3          # the CI gate
    python gate_passrate.py --single-runs 10     # flaky-gate demo: same outputs, 10 single runs

The judge is a small local model (qwen2.5:3b through Ollama). No API key, no cost.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("DEEPEVAL_TELEMETRY_OPT_OUT", "1")  # before deepeval is imported
os.environ.setdefault("ERROR_REPORTING", "0")

from deepeval.metrics import GEval  # noqa: E402
from deepeval.models import OllamaModel  # noqa: E402
from deepeval.test_case import LLMTestCase, LLMTestCaseParams  # noqa: E402

from agent import answer  # noqa: E402

HERE = Path(__file__).resolve().parent
JUDGE_MODEL = os.getenv("JUDGE_MODEL", "qwen2.5:3b")
CASE_PASS_SCORE = 0.5   # one judge run passes a case at or above this score
CASE_MIN_RATE = 0.5     # a case is OK if at least this share of its repeats pass
SUITE_MIN_LOWER = 0.70  # gate: Wilson lower bound of the suite pass rate must reach this


def wilson_lower(passes: int, n: int, z: float = 1.96) -> float:
    """Lower end of the 95% Wilson interval for a pass rate (0 if n == 0)."""
    if n == 0:
        return 0.0
    p = passes / n
    centre = p + z * z / (2 * n)
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (centre - margin) / (1 + z * z / n)


def make_metric() -> GEval:
    return GEval(
        name="Grounded answer",
        criteria=(
            "Check the actual output against the retrieval context. "
            "The actual output is correct only if every fact, number and promise in it "
            "appears in the retrieval context and it answers the question. "
            "Any fact or number that is not in the context, or that differs from it, is a failure."
        ),
        evaluation_params=[
            LLMTestCaseParams.INPUT,
            LLMTestCaseParams.ACTUAL_OUTPUT,
            LLMTestCaseParams.RETRIEVAL_CONTEXT,
        ],
        model=OllamaModel(model=JUDGE_MODEL, temperature=float(os.getenv("JUDGE_TEMPERATURE", "0"))),
        threshold=CASE_PASS_SCORE,
        async_mode=False,
        verbose_mode=False,
    )


def judge_once(case: dict) -> float:
    out = answer(case["input"])
    tc = LLMTestCase(input=case["input"], actual_output=out["answer"], retrieval_context=out["context"] or ["(none)"])
    metric = make_metric()
    metric.measure(tc, _show_indicator=False)
    return float(metric.score)


def load_cases() -> list[dict]:
    return json.loads((HERE / "cases.json").read_text())


def run_gate(repeats: int, out_path: str | None) -> int:
    t0 = time.time()
    rows, case_ok, trial_pass, trials = [], 0, 0, 0
    for case in load_cases():
        scores = [judge_once(case) for _ in range(repeats)]
        passes = sum(s >= CASE_PASS_SCORE for s in scores)
        ok = passes / repeats >= CASE_MIN_RATE
        case_ok += ok
        trial_pass += passes
        trials += repeats
        rows.append({"id": case["id"], "scores": scores, "passes": passes, "ok": ok})
        print(f"{case['id']}  scores={scores}  pass {passes}/{repeats}  {'OK' if ok else 'FAIL'}", flush=True)
    n_cases = len(rows)
    lower = wilson_lower(trial_pass, trials)
    failed_cases = [r["id"] for r in rows if not r["ok"]]
    gate = lower >= SUITE_MIN_LOWER and not failed_cases
    summary = {
        "judge": JUDGE_MODEL, "repeats": repeats, "cases": n_cases, "cases_ok": case_ok,
        "trial_pass_rate": round(trial_pass / trials, 3), "wilson_lower": round(lower, 3),
        "failed_cases": failed_cases, "gate": "PASS" if gate else "FAIL", "seconds": round(time.time() - t0, 1),
    }
    print(json.dumps(summary), flush=True)
    if out_path:
        Path(out_path).write_text(json.dumps({"summary": summary, "rows": rows}, indent=1))
    print("ADVISORY ONLY: the judge result is logged, it never fails the build.", flush=True)
    return 0


def run_single_runs(n_runs: int) -> int:
    """Flaky-gate demo: the same unchanged outputs, judged n_runs times, one run = one gate decision."""
    t0 = time.time()
    flips = 0
    for i in range(1, n_runs + 1):
        scores = [judge_once(c) for c in load_cases()]
        failed = [c["id"] for c, s in zip(load_cases(), scores) if s < CASE_PASS_SCORE]
        decision = "FAIL" if failed else "PASS"
        flips += decision == "FAIL"
        print(f"run {i:2d}: gate {decision}  failed={failed}  mean={sum(scores)/len(scores):.2f}", flush=True)
    print(json.dumps({"runs": n_runs, "gate_fail_runs": flips, "seconds": round(time.time() - t0, 1)}), flush=True)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--single-runs", type=int, default=0)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    sys.exit(run_single_runs(a.single_runs) if a.single_runs else run_gate(a.repeats, a.out))
