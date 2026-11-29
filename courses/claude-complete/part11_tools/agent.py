"""Lesson 11: a small agent. Claude asks for tools, we run them, we send results back.
Run: python part11_tools/agent.py "your question"
"""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
sys.path.insert(0, str(HERE))
from claude_client import get_client, MODEL, NO_THINKING, text_of
from tools import TOOLS, RUN

SYSTEM = ("You answer questions about Greenleaf company policy. Always search the files first, "
          "use the calculator for any arithmetic, and name the file your answer came from.")
MAX_STEPS = 6  # a loop limit: an agent must always be able to stop


def ask(question: str, client=None, verbose=True):
    client = client or get_client()
    messages = [{"role": "user", "content": question}]
    for step in range(1, MAX_STEPS + 1):
        r = client.messages.create(model=MODEL, max_tokens=500, thinking=NO_THINKING,
                                   system=SYSTEM, tools=TOOLS, messages=messages)
        if r.stop_reason != "tool_use":
            return text_of(r), client
        messages.append({"role": "assistant", "content": r.content})
        results = []
        for block in r.content:
            if block.type == "tool_use":
                output = RUN[block.name](block.input) if block.name in RUN else "error: unknown tool"
                if verbose:
                    print(f"[step {step}] tool {block.name}({block.input}) -> {output[:150]!r}")
                results.append({"type": "tool_result", "tool_use_id": block.id, "content": output})
        messages.append({"role": "user", "content": results})
    return "Stopped: too many steps.", client


def main(argv=None):
    q = " ".join((argv if argv is not None else sys.argv[1:])) or \
        "I get the company leave allowance and I have used 9.5 days so far. How many days are left, and how many can I carry into next year?"
    print("question:", q)
    answer, client = ask(q)
    print("\nanswer:", answer)
    print(client.summary())
    client.save_usage("p11_agent")


if __name__ == "__main__":
    main()
