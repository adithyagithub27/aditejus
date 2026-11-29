"""Practical B14 (solution): prove Study Buddy works on YOUR notes, offline.  python -m pytest -q test_my_buddy.py"""
import os, sys, pathlib
from types import SimpleNamespace as NS
import pytest

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
os.environ["CLAUDE_MOCK"] = "1"
sys.path.insert(0, str(ROOT / "common"))
sys.path.insert(0, str(ROOT / "part14_capstone"))
import study_buddy as sb


@pytest.fixture(autouse=True)
def my_notes(monkeypatch):
    monkeypatch.setattr(sb, "NOTES", HERE / "my_notes")


@pytest.mark.parametrize("question, file", [
    ("What is net salary?", "payroll_basics.md"),
    ("How much PF does an employee pay?", "payroll_basics.md"),
    ("Why does my VLOOKUP show #N/A?", "excel_basics.md"),
])
def test_retrieve_finds_the_right_note(question, file):
    assert sb.retrieve(question)[0][0] == file


def test_no_hits_means_no_model_call():
    class Boom:                                     # any call to Claude fails the test
        messages = None
    assert "could not find" in sb.ask(Boom(), "Explain photosynthesis").lower()


def test_quiz_rejects_a_bad_answer_index():
    bad = sb.Quiz(questions=[sb.Question(question="q", options=["a", "b", "c", "d"], answer_index=7,
                                         source_file="excel_basics.md")])
    client = NS(messages=NS(parse=lambda **kw: NS(parsed_output=bad)))
    with pytest.raises(ValueError):
        sb.quiz(client, "vlookup")
