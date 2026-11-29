"""Practical B14 (starter): prove Study Buddy works on YOUR notes, offline.
1. Put 2-3 short .md notes of your own subject in my_notes/ (one fact per line).
2. Fill in the TODOs, then:  python -m pytest -q starter_test_my_buddy.py      (solution: test_my_buddy.py)"""
import os, sys, pathlib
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


# TODO 1: 3 (question, expected file) pairs from YOUR notes; assert sb.retrieve(question)[0][0] == file
# TODO 2: a question your notes do NOT cover: sb.ask(...) must refuse WITHOUT calling the client
#         (pass a client object that would crash if used)
# TODO 3: a fake client whose messages.parse returns a Quiz with answer_index=7; sb.quiz must raise ValueError
