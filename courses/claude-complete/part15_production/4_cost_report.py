"""Lesson 15, step 4: a cost report from the usage ledger every demo writes (usage.jsonl).
No API call: it reads the file, prints cost per demo, and projects a month at a given number of runs per day."""
import json, sys, pathlib

def main(path="outputs/usage.jsonl", runs_per_day=100):
    rows = [json.loads(l) for l in pathlib.Path(path).read_text().splitlines() if l.strip()]
    total = 0.0
    print(f"{'demo':<20}{'calls':>6}{'in':>8}{'out':>7}{'cost $':>11}")
    for r in rows:
        total += r["cost_usd"]
        print(f"{r['demo']:<20}{r['calls']:>6}{r['input']:>8}{r['output']:>7}{r['cost_usd']:>11.6f}")
    print(f"{'all demos':<20}{sum(r['calls'] for r in rows):>6}{'':>15}{total:>11.6f}")
    print(f"if the whole set ran {runs_per_day}x a day for 30 days: ${total * runs_per_day * 30:.2f} a month")

if __name__ == "__main__":
    main(*(sys.argv[1:2] or []), *( [int(sys.argv[2])] if len(sys.argv) > 2 else []))
