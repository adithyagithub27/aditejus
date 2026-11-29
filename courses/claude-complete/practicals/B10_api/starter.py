"""Practical B10 (starter): a chat that remembers, but only the last few turns, and shows the cost of every turn.
Start from part10_api/4_chat_memory.py. Fill in the TODOs, then:  CLAUDE_MOCK=1 python starter.py
(solution: solution.py)
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "common"))
from claude_client import get_client, MODEL, NO_THINKING, PRICE, text_of

KEEP_MESSAGES = 4
BUDGET_USD = 0.01

TURNS = [
    "I am preparing for a junior accountant interview. Ask me one question about VAT.",
    "My answer: input tax credit lets a business reduce VAT payable by the VAT paid on purchases.",
    "Ask me one question about bank reconciliation.",
    "What was my first answer about?",
]


def turn_cost(before: dict, after: dict) -> float:
    """TODO 1: dollars for one turn = sum over PRICE keys of (after - before) tokens * price / 1,000,000"""
    raise NotImplementedError


def main():
    client = get_client()
    history = []
    for turn in TURNS:
        history.append({"role": "user", "content": turn})
        # TODO 2: sent = the last KEEP_MESSAGES messages; if it starts with an assistant message, drop that one
        # TODO 3: copy client.ledger, call client.messages.create(... messages=sent), append the answer to history
        # TODO 4: print the answer, how many messages were sent, input tokens and the turn cost
        # TODO 5: stop when client.cost_usd() > BUDGET_USD
        pass
    print(client.summary())


if __name__ == "__main__":
    main()
