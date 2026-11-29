"""Lesson 13, step 1: structured output. Messy text in, a checked Python object out, then a CSV.
Uses client.messages.parse with a Pydantic model (structured outputs, all models, no beta
header needed; platform.claude.com/docs/en/build-with-claude/structured-outputs, 2026-10-30)."""
import csv, sys, pathlib
from pydantic import BaseModel
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from claude_client import get_client, MODEL, NO_THINKING

MESSY = """hi team, expenses from the Port Ellis trip:
taxi airport to hotel $38 on 4 nov, lunch with client at Harbor Grill 86.50 (4th),
hotel 2 nights 420 total, taxi back 31 on 6 nov. also printed brochures 75 on the 5th"""


class Expense(BaseModel):
    date: str          # like 2026-11-04
    description: str
    category: str      # travel, food, hotel or other
    amount_usd: float


class ExpenseReport(BaseModel):
    items: list[Expense]
    total_usd: float


def main():
    client = get_client()
    r = client.messages.parse(
        model=MODEL, max_tokens=800, thinking=NO_THINKING,
        messages=[{"role": "user", "content":
                   "Turn this into an expense report. Year is 2026. Category must be one of "
                   "travel, food, hotel, other.\n\n" + MESSY}],
        output_format=ExpenseReport,
    )
    report = r.parsed_output                 # already a checked ExpenseReport object
    out = HERE / "expenses.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "description", "category", "amount_usd"])
        for e in report.items:
            w.writerow([e.date, e.description, e.category, e.amount_usd])
    for e in report.items:
        print(f"{e.date}  {e.category:<7} {e.amount_usd:>9.2f}  {e.description}")
    check = round(sum(e.amount_usd for e in report.items), 2)
    print(f"model total: {report.total_usd:.2f}   our own sum: {check:.2f}   "
          f"{'MATCH' if abs(check - report.total_usd) < 0.01 else 'MISMATCH - check by hand'}")
    print("saved", out.name)
    print(client.summary())
    client.save_usage("p13_extract")


if __name__ == "__main__":
    main()
