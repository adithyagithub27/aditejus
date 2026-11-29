"""Capstone practical (solution): Study Buddy for YOUR subject, with one guard added in code.
Guard: an answer that does not name one of the files it was given is marked UNVERIFIED with the files to check.
  CLAUDE_MOCK=1 python my_buddy.py ask "What is net salary?"
  CLAUDE_MOCK=1 python my_buddy.py quiz "payroll"
  NOTES_DIR=/path/to/your/notes python my_buddy.py ask "..."      (needs ANTHROPIC_API_KEY without CLAUDE_MOCK)
"""
import os, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "common"))
sys.path.insert(0, str(ROOT / "part14_capstone"))
import study_buddy as sb
from claude_client import get_client

sb.NOTES = pathlib.Path(os.environ.get("NOTES_DIR", HERE.parents[1] / "B14_capstone" / "my_notes"))


def checked_answer(client, question: str) -> str:
    hits = sb.retrieve(question)
    answer = sb.ask(client, question)
    if not hits:
        return answer                                    # already a refusal, no model call was made
    files = sorted({name for name, _ in hits})
    if not any(f in answer for f in files):
        return f"{answer}\n[UNVERIFIED: no source file named. Check: {', '.join(files)}]"
    return answer


def main(argv):
    if len(argv) < 2 or argv[0] not in ("ask", "quiz"):
        sys.exit(__doc__)
    client = get_client()
    if argv[0] == "ask":
        print(checked_answer(client, " ".join(argv[1:])))
    else:
        for i, q in enumerate(sb.quiz(client, " ".join(argv[1:])).questions, 1):
            print(f"Q{i}. {q.question} ({q.source_file})")
    print(client.summary())


if __name__ == "__main__":
    main(sys.argv[1:])
