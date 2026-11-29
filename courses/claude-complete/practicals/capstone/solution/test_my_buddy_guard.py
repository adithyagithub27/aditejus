"""Offline tests for the capstone guard:  python -m pytest -q test_my_buddy_guard.py"""
import os, sys, pathlib
from types import SimpleNamespace as NS
os.environ["CLAUDE_MOCK"] = "1"
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import my_buddy


def client_saying(text):
    reply = NS(content=[NS(type="text", text=text)])
    return NS(messages=NS(create=lambda **kw: reply))


def test_answer_with_source_passes():
    out = my_buddy.checked_answer(client_saying("Gross minus deductions. Source: payroll_basics.md"), "What is net salary?")
    assert "UNVERIFIED" not in out


def test_answer_without_source_is_flagged():
    out = my_buddy.checked_answer(client_saying("Gross minus deductions."), "What is net salary?")
    assert "UNVERIFIED" in out and "payroll_basics.md" in out


def test_not_in_notes_refuses_without_calling_claude():
    out = my_buddy.checked_answer(NS(messages=None), "Explain photosynthesis")
    assert "could not find" in out.lower()
