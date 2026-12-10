# Claude Complete Course: Beginner to Developer — code (Part B)

<!-- ADITEJUS-COURSE-LINK -->
> Full video course on Udemy: [Claude AI & Claude Code: Beginner to Production](https://www.udemy.com/course/claude-ai-claude-code-beginner-to-production/?couponCode=CLAUDE-BEST-DEC08), coupon valid until Dec 13 2026, 15:04 IST (lowest Udemy price in your country).
<!-- /ADITEJUS-COURSE-LINK -->

Code for lessons 9–14 of the ADITEJUS "Claude Complete Course". Every program runs **offline with a mock client** (`CLAUDE_MOCK=1`) and **for real** with an Anthropic API key in the environment. All companies, people and files are made up.

Facts checked on official pages on **2026-10-30**: model `claude-haiku-5-5` (released 2026-10-07), $0.10 / $0.50 per million input/output tokens for prompts up to 100k tokens, cache read $0.01, 5-min cache write $0.125, batch −50% (platform.claude.com/docs/en/about-claude/pricing); thinking on by default and counted toward `max_tokens`, `temperature`/`top_p`/`top_k` and prefill return errors (platform.claude.com/docs/en/models/haiku-5-5/whats-new-haiku-5-5); structured outputs on all models without a beta header; prompt-cache minimum 512 tokens for Haiku 5.5; Claude Code 2.1.314 flags (`claude --help`, npm, code.claude.com/docs/en/headless.md); MCP Python SDK 2.3.0 (`MCPServer`, formerly FastMCP).

## Layout
| Folder | Lesson | What it does |
|---|---|---|
| `common/claude_client.py` | all | Client from `ANTHROPIC_API_KEY` only; Haiku 5.5 + small `max_tokens`; call cap `CLAUDE_MAX_CALLS` (25); cost ledger; `CLAUDE_MOCK=1` switch |
| `common/mock_client.py` | all | Offline fake with the SDK's shapes (text/tool_use blocks, stream, parse, usage, cache counters). Output is marked `MOCK` |
| `part09_claude_code/` | 9 | `leave_calc/` practice repo (fails on purpose: missing 6-day cap) + `run_claude_code.sh` (headless Claude Code: plan → fix → diff, budget-capped) |
| `part10_api/` | 10 | first call · streaming · system prompt · chat history |
| `part11_tools/` | 11 | safe calculator (no `eval`) + file search; agent loop with a 6-step limit |
| `part12_mcp/` | 12 | MCP server (`search_notes`, `list_notes`), a plain MCP client, Claude using the MCP tools |
| `part13_structured/` | 13 | `messages.parse` + Pydantic → CSV · prompt caching on a ~1k-token handbook · 8-case mini eval |
| `part14_capstone/` | 14 | `study_buddy.py` (87 lines): answer from notes with source, refuse when not covered, quiz via structured output |
| `tests/` | 14 | 21 pytest tests, mock client only |
| `ci/run_all.sh` | – | runs every API demo, one log per demo + `usage.jsonl` |
| `ci/run-demos.yml` | – | GitHub Actions workflow (manual): tests → real demos → Claude Code demo → cost.json → leak check → artifact |

## Run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest                                   # 21 passed, no key
CLAUDE_MOCK=1 bash ci/run_all.sh rec_mock          # every demo offline
export ANTHROPIC_API_KEY=...                       # your own key, never in code
bash ci/run_all.sh outputs                         # real run; cost in outputs/usage.jsonl
```

## The key (never in this workspace)
Your key is stored only as the GitHub Actions secret **`ANTHROPIC_API_KEY`** in your own repository. Code reads it from the environment (`anthropic.Anthropic()` reads `ANTHROPIC_API_KEY`; `claude --bare` uses it too). The workflow passes it only to the steps that call Claude, fails early if it is missing, and refuses to upload outputs that look like they contain a key. A test checks that no file in the repo contains a key prefix.

**Install in your own repository:** copy this whole folder to `courses/claude-complete/` in your repository, and `ci/run-demos.yml` to `.github/workflows/claude-course-demos.yml`. Then Actions → claude-course-demos → Run workflow. Download the artifact `claude-course-demo-outputs` and keep it next to the lessons. (Or keep the code in a public repo and set the `code_repo` input.)

## Cost estimate (Haiku 5.5, prices of 2026-10-30)
| Part | Calls | Tokens (estimate) | Cost |
|---|---|---|---|
| API demos (14 runs in `run_all.sh`) | ~35 | ~70k input, ~12k output (tool schemas + system prompts included) | ~$0.01 |
| Claude Code plan + fix (`run_claude_code.sh`) | 2 runs | ~0.3–1M input (Claude Code's own system prompt and tools are large, much of it cached) | ~$0.03–0.15 |
| **Typical full run** | | | **~$0.05–0.20** |
| Hard ceiling per run | 25 calls × 14 demos at ≤800 output tokens; Claude Code `--max-budget-usd` 0.30 + 0.50 | | **≈ $1.0** |

So even five full runs at the ceiling stay under **$5**; a realistic total for recording (1–3 runs) is well under $1. The real figure is written to `outputs/cost.json` by the workflow (Claude Code's number is its own client-side estimate). Suggested key setup: a dedicated Console key with a $5 monthly spend limit, revoked after recording.

MIT licence. Made-up data only.
