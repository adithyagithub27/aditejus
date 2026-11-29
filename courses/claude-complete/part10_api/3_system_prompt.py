"""Lesson 10, step 3: a system prompt sets the rules for every reply."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "common"))
from claude_client import get_client, MODEL, NO_THINKING, text_of

QUESTION = "A customer says the app charged them twice for one order. Reply to them."

SYSTEMS = {
    "no system prompt": None,
    "support desk rules": (
        "You are the support desk of Greenleaf, a small online grocery shop. "
        "Reply in at most 4 sentences, in simple English. Apologise once. "
        "Say the duplicate charge is refunded within 2 working days. "
        "Never promise anything else. Sign off as 'Greenleaf Support'."),
}


def main():
    client = get_client()
    for label, system in SYSTEMS.items():
        kw = dict(model=MODEL, max_tokens=250, thinking=NO_THINKING,
                  messages=[{"role": "user", "content": QUESTION}])
        if system:
            kw["system"] = system
        r = client.messages.create(**kw)
        text = text_of(r)
        print(f"--- {label} ({len(text.split())} words) ---\n{text}\n")
    print(client.summary())
    client.save_usage("p10_system_prompt")


if __name__ == "__main__":
    main()
