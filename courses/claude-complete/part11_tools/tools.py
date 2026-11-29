"""The two tools our agent can use. Plain Python: Claude never runs code itself.
Claude only ASKS for a tool; your program decides whether to run it."""
import ast
import operator
import pathlib

DOCS = pathlib.Path(__file__).resolve().parent / "office_docs"

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Pow: operator.pow, ast.USub: operator.neg,
        ast.Mod: operator.mod}


def calculator(expression: str) -> str:
    """Safe arithmetic: numbers and + - * / % ** only. No eval()."""
    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            if isinstance(node.op, ast.Pow) and abs(ev(node.right)) > 100:
                raise ValueError("exponent too large")
            return _OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.operand))
        raise ValueError("only numbers and + - * / % ** are allowed")
    try:
        result = ev(ast.parse(expression, mode="eval"))
        return str(round(result, 4))
    except Exception as e:  # the error goes back to Claude as the tool result
        return f"error: {e}"


def search_files(query: str) -> str:
    """Return every line (with its file name) that contains any query word."""
    # match on the first 4 letters, so "carry" also finds "carried"
    words = [w.lower()[:4] for w in query.split() if len(w) > 2] or [query.lower()]
    hits = []
    for f in sorted(DOCS.glob("*.md")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if any(w in line.lower() for w in words):
                hits.append(f"{f.name}: {line.strip()}")
    return "\n".join(hits[:12]) or "no matching lines"


TOOLS = [
    {"name": "calculator",
     "description": "Evaluate an arithmetic expression exactly, e.g. '24 - 9.5'. "
                    "Use it for every calculation instead of doing maths in your head.",
     "input_schema": {"type": "object",
                      "properties": {"expression": {"type": "string"}},
                      "required": ["expression"]}},
    {"name": "search_files",
     "description": "Search the company policy files. Returns matching lines with file names. "
                    "Use short keyword queries like 'leave carry'.",
     "input_schema": {"type": "object",
                      "properties": {"query": {"type": "string"}},
                      "required": ["query"]}},
]

RUN = {"calculator": lambda a: calculator(a["expression"]),
       "search_files": lambda a: search_files(a["query"])}
