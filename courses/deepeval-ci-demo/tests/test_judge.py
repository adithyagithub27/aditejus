"""Tier 2: the advisory judge score as a pytest test (marker: judge). Never fails the build."""

import pytest

import gate_passrate


@pytest.mark.judge
def test_judge_score_is_logged():
    assert gate_passrate.run_gate(repeats=3, out_path="judge_results.json") == 0
