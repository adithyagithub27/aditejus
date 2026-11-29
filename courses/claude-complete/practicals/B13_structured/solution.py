"""Practical B13 (solution): meeting notes -> checked action items -> CSV, with structured output.
Claude fills a Pydantic schema (messages.parse); OUR code then checks every row against the notes,
because a well-shaped answer can still be wrong.
  CLAUDE_MOCK=1 python solution.py      (offline: the mock fills the schema with 'MOCK ...', so every row is flagged)
  python solution.py                    (needs ANTHROPIC_API_KEY)
"""
import csv, sys, pathlib
from pydantic import BaseModel
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "common"))
from claude_client import get_client, MODEL, NO_THINKING

NOTES = (HERE.parent / "partA_files" / "meeting_notes_made_up.txt").read_text(encoding="utf-8")


class ActionItem(BaseModel):
    owner: str            # a first name from the notes, or "unclear"
    task: str
    due: str              # as written in the notes, or "none"


class ActionList(BaseModel):
    items: list[ActionItem]


def problems(item: ActionItem, notes: str) -> list[str]:
    low, found = notes.lower(), []
    if item.owner != "unclear" and item.owner.lower() not in low:
        found.append(f"owner '{item.owner}' is not in the notes")
    if item.due != "none" and item.due.lower() not in low:
        found.append(f"due '{item.due}' is not in the notes")
    return found


def main():
    client = get_client()
    r = client.messages.parse(
        model=MODEL, max_tokens=600, thinking=NO_THINKING, output_format=ActionList,
        messages=[{"role": "user", "content":
                   "List every action item in these stand-up notes. owner = the person's first name as written, "
                   "or 'unclear' if nobody owns it. due = the deadline exactly as written, or 'none'. "
                   "Absences and meetings are not action items.\n\n" + NOTES}])
    out = HERE / "action_items.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["owner", "task", "due", "needs_review"])
        for item in r.parsed_output.items:
            issues = problems(item, NOTES)
            w.writerow([item.owner, item.task, item.due, "; ".join(issues) or "no"])
            print(f"{item.owner:<10} {item.due:<10} {item.task}  -> {'CHECK: ' + '; '.join(issues) if issues else 'ok'}")
    print("saved", out.name)
    print(client.summary())


if __name__ == "__main__":
    main()
