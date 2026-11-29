"""Practical B11 (starter): give the Lesson 11 agent a NEW tool, days_between, with the date maths in code.
Fill in the TODOs, then:  CLAUDE_MOCK=1 python starter.py     (solution: solution.py)
"""
import sys, pathlib
from datetime import date
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "common"))
sys.path.insert(0, str(HERE.parents[1] / "part11_tools"))
import agent
import tools


def days_between(start: str, end: str) -> str:
    """TODO 1: exact days from start to end (date.fromisoformat); on a bad date return 'error: ...' text,
    never raise: the text goes back to Claude so it can retry."""
    raise NotImplementedError


DAYS_TOOL = {
    "name": "days_between",
    "description": "TODO 2: say WHAT it does and WHEN Claude should use it",
    "input_schema": {},          # TODO 3: an object with string properties start and end, both required
}

# TODO 4: register it: agent.TOOLS = tools.TOOLS + [DAYS_TOOL]; agent.RUN = {...tools.RUN, "days_between": ...}

if __name__ == "__main__":
    agent.main(sys.argv[1:] or ["How many days are there from 2026-11-03 to 2026-12-25?"])
