"""Lesson 10, step 4: the API has no memory. You send the whole chat every time."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "common"))
from claude_client import get_client, MODEL, NO_THINKING, text_of

TURNS = [
    "My name is Priya and I am preparing for a data analyst interview at a bank.",
    "Give me two SQL questions they might ask. Keep each to one line.",
    "What is my name, and what job am I preparing for?",
]


def main():
    client = get_client()
    history = []
    for turn in TURNS:
        history.append({"role": "user", "content": turn})
        r = client.messages.create(model=MODEL, max_tokens=200, thinking=NO_THINKING,
                                   system="You are a friendly interview coach. Be brief.",
                                   messages=history)
        answer = text_of(r)
        history.append({"role": "assistant", "content": answer})
        print(f"you:    {turn}\nclaude: {answer}\n")
    print("messages sent on the last call:", len(history) - 1)
    print(client.summary())
    client.save_usage("p10_chat_memory")


if __name__ == "__main__":
    main()
