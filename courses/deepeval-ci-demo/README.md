# DeepEval CI demo: a gate that does not flake, with a free local judge

<!-- ADITEJUS-COURSE-LINK -->
> Full video course on Udemy: [Testing AI Agents with Python: LLM Evaluation with DeepEval](https://www.udemy.com/course/testing-ai-agents-with-python-llm-evaluation-with-deepeval/?couponCode=REDDIT-NOV-FREE), coupon valid until Dec 23 2026, 10:29 IST (free for the first 100 learners).
<!-- /ADITEJUS-COURSE-LINK -->

Course demo for the DeepEval course (section 22). Everything runs on GitHub's free runners for a public repo. No API keys, no secrets, no paid judge: the judge is `qwen2.5:3b` running inside the runner through Ollama. DeepEval telemetry is switched off.

Verified with `deepeval==4.3.6` (December 2026). DeepEval ships often and scores can move between versions, so the version is pinned in `requirements.txt`.

## Why the judge is advisory, not a gate

The hard gate is the deterministic code checks. In our runs the small free judge (qwen2.5:3b) failed correct answers, so a gate built on it would block good changes. It is still useful as a logged trend, and the course teaches this honestly: measure a judge before you let it block anything.

## What is here

| File | What it does |
|---|---|
| `agent.py` | A tiny support agent: looks up a knowledge-base entry and answers from it. No LLM. |
| `cases.json` | 10 test cases with the facts every answer must contain. |
| `tests/test_code_checks.py` | Tier 1: free, instant code checks. Run on every change. |
| `gate_passrate.py` | Tier 2, advisory: a DeepEval GEval judge, each case repeated 3 times, pass rate with a Wilson lower bound. Logged in the job summary, never blocks a merge. |
| `../../.github/workflows/deepeval-ci-demo.yml` | The workflow. Runs only when files under this folder change. |

## Try it yourself

1. Fork the repository.
2. In your fork, open the Actions tab and enable workflows.
3. Edit `KB["refund"]` in `courses/deepeval-ci-demo/agent.py`, for example change "30-day" to "60-day", and push to a branch or open a pull request.
4. Watch the checks: tier 1 (the hard gate) fails, and the judge job is skipped because it needs tier 1.
5. Revert the change and push again: both tiers pass.

For the flaky-gate demo, run the workflow by hand (Actions, deepeval-ci-demo, Run workflow) and set `flaky_demo` to a number such as 5.

## Run locally

```
pip install -r requirements.txt
python -m pytest -q                 # tier 1
ollama pull qwen2.5:3b && python gate_passrate.py --repeats 3    # tier 2
```
