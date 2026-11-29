"""Lesson 10, step 1: your first Messages API call.
Run:  python part10_api/1_first_call.py
Needs ANTHROPIC_API_KEY in the environment (or CLAUDE_MOCK=1 to practise offline).
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "common"))
from claude_client import get_client, MODEL, MAX_TOKENS, NO_THINKING, text_of


def main():
    client = get_client()
    response = client.messages.create(
        model=MODEL,                      # claude-haiku-5-5: the cheapest current model
        max_tokens=MAX_TOKENS,            # a hard limit on the reply length (and the bill)
        thinking=NO_THINKING,             # short, direct answers for this demo
        messages=[{"role": "user",
                   "content": "In three short bullet points, what is an API? "
                              "Explain it for a first-year business student."}],
    )
    print(text_of(response))
    print("stop_reason:", response.stop_reason)
    print(client.summary())
    client.save_usage("p10_first_call")


if __name__ == "__main__":
    main()
