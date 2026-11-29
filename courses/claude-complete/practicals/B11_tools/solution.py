"""Practical B11 (solution): give the Lesson 11 agent a NEW tool, days_between, with the date maths in code.
Work task: "how many days until my leave starts / since I submitted the claim?" answered exactly, never guessed.
  CLAUDE_MOCK=1 python solution.py "How many days from 2026-11-03 to 2026-12-25?"
"""
import sys, pathlib
from datetime import date
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "common"))
sys.path.insert(0, str(HERE.parents[1] / "part11_tools"))
import agent                    # the Lesson 11 loop: ask(question, client) with a 6-step limit
import tools


def days_between(start: str, end: str) -> str:
    """Exact calendar days from start to end (YYYY-MM-DD). Errors go back to Claude as text."""
    try:
        return str((date.fromisoformat(end) - date.fromisoformat(start)).days)
    except ValueError as e:
        return f"error: {e}. Use dates like 2026-11-03."


DAYS_TOOL = {"name": "days_between",
             "description": "Count the calendar days between two dates written as YYYY-MM-DD. "
                            "Use it for every question about how many days, instead of counting yourself.",
             "input_schema": {"type": "object",
                              "properties": {"start": {"type": "string"}, "end": {"type": "string"}},
                              "required": ["start", "end"]}}

# Register the tool with the existing agent: the schema Claude sees + the function we run.
agent.TOOLS = tools.TOOLS + [DAYS_TOOL]
agent.RUN = {**tools.RUN, "days_between": lambda a: days_between(a["start"], a["end"])}

if __name__ == "__main__":
    print("check in code: days_between('2026-11-03', '2026-12-25') =", days_between("2026-11-03", "2026-12-25"))
    print("check in code: days_between('3 Nov', '2026-12-25') =", days_between("3 Nov", "2026-12-25"))
    agent.main(sys.argv[1:] or ["How many days are there from 2026-11-03 to 2026-12-25?"])
