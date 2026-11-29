"""Lesson 13, step 3: a mini eval. Eight labelled tickets, one prompt, one score.
Change the prompt, run again, and compare the score instead of guessing."""
import json, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from claude_client import get_client, MODEL, NO_THINKING, text_of

LABELS = ["billing", "technical", "account", "other"]
SYSTEM = ("Classify the customer message into exactly one category: billing, technical, account, other. "
          "Reply with the category word only.")


def classify(client, text: str) -> str:
    r = client.messages.create(model=MODEL, max_tokens=10, thinking=NO_THINKING,
                               system=SYSTEM, messages=[{"role": "user", "content": text}])
    word = text_of(r).strip().lower().strip(".")
    return word if word in LABELS else f"INVALID({word[:20]})"


def score(client, cases):
    rows = []
    for c in cases:
        got = classify(client, c["text"])
        rows.append({**c, "got": got, "ok": got == c["label"]})
    return rows


def main():
    client = get_client()
    cases = json.loads((HERE / "eval_cases.json").read_text(encoding="utf-8"))
    rows = score(client, cases)
    for r in rows:
        print(f"{'PASS' if r['ok'] else 'FAIL'}  want={r['label']:<9} got={r['got']:<9} {r['text']}")
    passed = sum(r["ok"] for r in rows)
    print(f"\nscore: {passed}/{len(rows)}")
    (HERE / "eval_result.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print(client.summary())
    client.save_usage("p13_mini_eval")


if __name__ == "__main__":
    main()
