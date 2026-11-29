"""Lesson 13, step 2: prompt caching. Send the same long handbook twice; the second call
reads it from the cache at a tenth of the input price ($0.01 vs $0.10 per million tokens
on Haiku 5.5; minimum cacheable prompt 512 tokens; checked 2026-10-30)."""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from claude_client import get_client, MODEL, NO_THINKING, text_of

HANDBOOK = (HERE / "handbook.md").read_text(encoding="utf-8")
QUESTIONS = ["How many leave days can I carry into next year?",
             "Can I take a taxi at 7 pm without carrying stock?"]


def main():
    client = get_client()
    system = [
        {"type": "text", "text": "Answer in one sentence, only from the handbook below, and name the section."},
        {"type": "text", "text": HANDBOOK, "cache_control": {"type": "ephemeral"}},  # cache up to here
    ]
    for q in QUESTIONS:
        r = client.messages.create(model=MODEL, max_tokens=150, thinking=NO_THINKING,
                                   system=system, messages=[{"role": "user", "content": q}])
        u = r.usage
        print(f"Q: {q}\nA: {text_of(r)}")
        print(f"   input={u.input_tokens} cache_write={u.cache_creation_input_tokens} "
              f"cache_read={u.cache_read_input_tokens} output={u.output_tokens}\n")
    print(client.summary())
    client.save_usage("p13_prompt_cache")


if __name__ == "__main__":
    main()
