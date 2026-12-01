"""Tier 1: code checks. Free, instant, deterministic: they run on every change."""

import json
from pathlib import Path

import pytest

from agent import answer

CASES = json.loads((Path(__file__).resolve().parents[1] / "cases.json").read_text())


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_answer_contains_the_golden_facts(case):
    text = answer(case["input"])["answer"]
    for fact in case["facts"]:
        assert fact in text, f"{case['id']}: expected {fact!r} in: {text}"


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_answer_is_short_and_not_empty(case):
    words = len(answer(case["input"])["answer"].split())
    assert 3 <= words <= 40
