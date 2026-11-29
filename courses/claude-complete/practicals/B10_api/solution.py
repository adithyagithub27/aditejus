"""Practical B10 (solution): a chat that remembers, but only the last few turns, and shows the cost of every turn.
Work task: an interview-practice chat you can leave running without the bill growing with every message.
  CLAUDE_MOCK=1 python solution.py        (offline)      python solution.py   (needs ANTHROPIC_API_KEY)
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "common"))
from claude_client import get_client, MODEL, NO_THINKING, PRICE, text_of

KEEP_MESSAGES = 4          # the last 2 user + 2 assistant messages are re-sent; older ones are dropped
BUDGET_USD = 0.01          # stop the session above this

TURNS = [
    "I am preparing for a junior accountant interview. Ask me one question about VAT.",
    "My answer: input tax credit lets a business reduce VAT payable by the VAT paid on purchases.",
    "Ask me one question about bank reconciliation.",
    "What was my first answer about?",
]


def turn_cost(before: dict, after: dict) -> float:
    return sum((after[k] - before[k]) * PRICE[k] for k in PRICE) / 1_000_000


def main():
    client = get_client()
    history = []
    for turn in TURNS:
        history.append({"role": "user", "content": turn})
        sent = history[-KEEP_MESSAGES:]
        if sent[0]["role"] != "user":                 # the API needs the first message to be from the user
            sent = sent[1:]
        before = dict(client.ledger)
        r = client.messages.create(model=MODEL, max_tokens=200, thinking=NO_THINKING,
                                   system="You are a friendly interview coach. Be brief.", messages=sent)
        answer = text_of(r)
        history.append({"role": "assistant", "content": answer})
        cost = turn_cost(before, client.ledger)
        print(f"you:    {turn}\nclaude: {answer}\n        [sent {len(sent)} messages, "
              f"in={client.ledger['input'] - before['input']} tokens, ${cost:.6f}]\n")
        if client.cost_usd() > BUDGET_USD:
            print("Budget reached: stopping the session.")
            break
    print(client.summary())


if __name__ == "__main__":
    main()
