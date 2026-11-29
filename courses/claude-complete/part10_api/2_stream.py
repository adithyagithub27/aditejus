"""Lesson 10, step 2: streaming. Words appear as Claude writes them."""
import sys, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "common"))
from claude_client import get_client, MODEL, MAX_TOKENS, NO_THINKING


def main():
    client = get_client()
    start = time.time()
    first = None
    with client.messages.stream(
        model=MODEL, max_tokens=MAX_TOKENS, thinking=NO_THINKING,
        messages=[{"role": "user", "content":
                   "Write a 5-line polite email to my manager asking for leave "
                   "on Friday for my cousin's wedding."}],
    ) as stream:
        for piece in stream.text_stream:
            if first is None:
                first = time.time() - start
            print(piece, end="", flush=True)
    print(f"\n\nfirst words after {first or 0:.1f} s, full reply after {time.time() - start:.1f} s")
    print(client.summary())
    client.save_usage("p10_stream")


if __name__ == "__main__":
    main()
