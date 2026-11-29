"""Capstone: Study Buddy. Answers from YOUR notes with the file name, and makes quizzes.
  python part14_capstone/study_buddy.py ask "What is input tax credit?"
  python part14_capstone/study_buddy.py quiz "accounting"
"""
import sys, pathlib, re
from pydantic import BaseModel
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from claude_client import get_client, MODEL, NO_THINKING, text_of

NOTES = HERE / "notes"


def load_lines():
    return [(f.name, line.strip()) for f in sorted(NOTES.glob("*.md"))
            for line in f.read_text(encoding="utf-8").splitlines() if line.strip() and not line.startswith("#")]


STOP = {"the", "and", "for", "what", "who", "how", "why", "when", "which", "with", "are", "was",
        "is", "does", "did", "can", "you", "your", "this", "that", "from", "into", "about", "won"}


def retrieve(question: str, k: int = 4):
    """Keyword search: score each line by shared words (common words ignored). Simple and testable."""
    q = set(re.findall(r"[a-z0-9]{3,}", question.lower())) - STOP
    scored = [(len(q & set(re.findall(r"[a-z0-9]{3,}", line.lower()))), name, line)
              for name, line in load_lines()]
    return [(n, l) for s, n, l in sorted(scored, key=lambda x: -x[0]) if s > 0][:k]


def ask(client, question: str) -> str:
    hits = retrieve(question)
    if not hits:
        return "I could not find this in your notes. Add a note on it first."
    context = "\n".join(f"[{n}] {l}" for n, l in hits)
    r = client.messages.create(
        model=MODEL, max_tokens=300, thinking=NO_THINKING,
        system="You are a study buddy for a first-year business student. Answer in 2-3 simple sentences "
               "using ONLY the notes given. End with 'Source:' and the file name(s). "
               "If the notes do not answer it, say so.",
        messages=[{"role": "user", "content": f"Notes:\n{context}\n\nQuestion: {question}"}])
    return text_of(r)


class Question(BaseModel):
    question: str
    options: list[str]
    answer_index: int
    source_file: str


class Quiz(BaseModel):
    questions: list[Question]


def quiz(client, topic: str) -> Quiz:
    hits = retrieve(topic, k=8) or [(n, l) for n, l in load_lines()][:8]
    context = "\n".join(f"[{n}] {l}" for n, l in hits)
    r = client.messages.parse(
        model=MODEL, max_tokens=900, thinking=NO_THINKING, output_format=Quiz,
        messages=[{"role": "user", "content": f"Write 3 multiple-choice questions with 4 options each, "
                   f"only from these notes. answer_index is 0-3.\n\n{context}"}])
    q = r.parsed_output
    for item in q.questions:  # our own check: never trust, always verify
        if len(item.options) != 4 or not 0 <= item.answer_index < 4:
            raise ValueError(f"bad question from the model: {item.question!r}")
    return q


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    if len(argv) < 2 or argv[0] not in ("ask", "quiz"):
        sys.exit(__doc__)
    client = get_client()
    if argv[0] == "ask":
        print(ask(client, " ".join(argv[1:])))
    else:
        for i, item in enumerate(quiz(client, " ".join(argv[1:])).questions, 1):
            print(f"Q{i}. {item.question}  ({item.source_file})")
            for j, opt in enumerate(item.options):
                print(f"   {'*' if j == item.answer_index else ' '} {'ABCD'[j]}. {opt}")
    print(client.summary())
    client.save_usage(f"p14_{argv[0]}")


if __name__ == "__main__":
    main()
