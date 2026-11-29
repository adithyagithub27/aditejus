"""One place to make the Claude client, used by every demo in this course.

Rules this file enforces (Part B, lesson 10):
  * The API key comes ONLY from the environment variable ANTHROPIC_API_KEY.
    It is never written in code, never printed, never saved to a log.
  * Cheap by default: Claude Haiku 5.5 and a small max_tokens.
  * A hard cap on the number of calls per run (CLAUDE_MAX_CALLS), so a bug
    in a loop can never burn money.
  * CLAUDE_MOCK=1 swaps in an offline fake client, so you can run and test
    every demo with no key and no internet.

Prices checked 2026-10-30 on platform.claude.com/docs/en/about-claude/pricing:
Claude Haiku 5.5, prompts up to 100,000 tokens: $0.10 per million input
tokens, $0.50 per million output tokens, cache hits $0.01, 5-minute cache
writes $0.125.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")
MAX_TOKENS = int(os.environ.get("CLAUDE_MAX_TOKENS", "400"))
MAX_CALLS = int(os.environ.get("CLAUDE_MAX_CALLS", "25"))

# USD per million tokens, Claude Haiku 5.5, prompt <= 100k tokens (2026-10-30)
PRICE = {"input": 0.10, "output": 0.50, "cache_write": 0.125, "cache_read": 0.01}

# Haiku 5.5 thinks by default and thinking tokens count toward max_tokens
# (platform.claude.com/docs/en/models/haiku-5-5/whats-new-haiku-5-5, 2026-10-30).
# With a small max_tokens we switch thinking off so the answer is not cut off.
NO_THINKING = {"type": "disabled"}


def is_mock() -> bool:
    return os.environ.get("CLAUDE_MOCK", "") == "1"


class BudgetError(RuntimeError):
    pass


class _CountingMessages:
    """Wraps client.messages: counts calls and adds up token usage."""

    def __init__(self, inner, ledger):
        self._inner = inner
        self._ledger = ledger

    def _tick(self):
        self._ledger["calls"] += 1
        if self._ledger["calls"] > MAX_CALLS:
            raise BudgetError(f"Stopped: more than {MAX_CALLS} calls in one run (CLAUDE_MAX_CALLS).")

    def _record(self, usage):
        if usage is None:
            return
        for key, field in (("input", "input_tokens"), ("output", "output_tokens"),
                           ("cache_write", "cache_creation_input_tokens"),
                           ("cache_read", "cache_read_input_tokens")):
            self._ledger[key] += int(getattr(usage, field, 0) or 0)

    def create(self, **kw):
        self._tick()
        resp = self._inner.create(**kw)
        self._record(getattr(resp, "usage", None))
        return resp

    def parse(self, **kw):
        self._tick()
        resp = self._inner.parse(**kw)
        self._record(getattr(resp, "usage", None))
        return resp

    def stream(self, **kw):
        self._tick()
        ledger_record = self._record
        cm = self._inner.stream(**kw)

        class _Wrap:
            def __enter__(s):
                s.st = cm.__enter__()
                return s.st

            def __exit__(s, *exc):
                try:
                    final = s.st.get_final_message()
                    ledger_record(getattr(final, "usage", None))
                except Exception:
                    pass
                return cm.__exit__(*exc)

        return _Wrap()


class ClaudeClient:
    """Thin wrapper: .messages behaves like the SDK, plus a cost ledger."""

    def __init__(self, inner):
        self.ledger = {"calls": 0, "input": 0, "output": 0, "cache_write": 0, "cache_read": 0}
        self.messages = _CountingMessages(inner.messages, self.ledger)
        self.mock = is_mock()

    def cost_usd(self) -> float:
        return sum(self.ledger[k] * PRICE[k] for k in PRICE) / 1_000_000

    def summary(self) -> str:
        l = self.ledger
        tag = " (MOCK, offline)" if self.mock else ""
        return (f"[usage{tag}] model={MODEL} calls={l['calls']} in={l['input']} out={l['output']} "
                f"cache_write={l['cache_write']} cache_read={l['cache_read']} "
                f"cost=${self.cost_usd():.6f}")

    def save_usage(self, name: str) -> None:
        """Append this run's usage to a JSON-lines file (CI sums it into cost.json)."""
        out = os.environ.get("CLAUDE_USAGE_FILE")
        if not out:
            return
        rec = {"demo": name, "model": MODEL, "mock": self.mock, **self.ledger,
               "cost_usd": round(self.cost_usd(), 6)}
        with open(out, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")


def get_client(**sdk_options) -> ClaudeClient:
    """sdk_options go to anthropic.Anthropic(), e.g. max_retries=3, timeout=30 (lesson 15)."""
    if is_mock():
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from mock_client import MockAnthropic
        return ClaudeClient(MockAnthropic())
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ANTHROPIC_API_KEY is not set. Put your key in the environment "
                 "(never in the code), or run with CLAUDE_MOCK=1 to practise offline.")
    import anthropic  # imported here so the mock path needs no SDK
    return ClaudeClient(anthropic.Anthropic(**sdk_options))  # the SDK reads ANTHROPIC_API_KEY itself


def text_of(response) -> str:
    """Join the text blocks. Pick blocks by type, never by position."""
    return "".join(b.text for b in response.content if getattr(b, "type", "") == "text")
