"""Practical B13 (starter): meeting notes -> checked action items -> CSV, with structured output.
Model it on part13_structured/1_extract.py. Fill in the TODOs, then:  CLAUDE_MOCK=1 python starter.py
(solution: solution.py)
"""
import csv, sys, pathlib
from pydantic import BaseModel
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "common"))
from claude_client import get_client, MODEL, NO_THINKING

NOTES = (HERE.parent / "partA_files" / "meeting_notes_made_up.txt").read_text(encoding="utf-8")


class ActionItem(BaseModel):
    pass        # TODO 1: owner (first name or "unclear"), task, due (as written, or "none")


class ActionList(BaseModel):
    pass        # TODO 2: items: list[ActionItem]


def problems(item, notes: str) -> list[str]:
    """TODO 3: our own check. Flag an owner (other than 'unclear') or a due (other than 'none')
    that does not appear in the notes (case-insensitive)."""
    return []


def main():
    client = get_client()
    # TODO 4: client.messages.parse(model=MODEL, max_tokens=600, thinking=NO_THINKING,
    #         output_format=ActionList, messages=[...instructions + NOTES...])
    # TODO 5: write action_items.csv with owner, task, due, needs_review; print each row and the check result
    print(client.summary())


if __name__ == "__main__":
    main()
