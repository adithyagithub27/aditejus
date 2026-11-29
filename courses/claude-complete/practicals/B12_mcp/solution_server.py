"""Practical B12 (solution): add an action_items tool to the Lesson 12 MCP server.
Any MCP client (Claude Code, Claude Desktop, your own code) can then ask "what did people promise to do?".
  python check_client.py                          (lists the tools and calls the new one, no Claude needed)
  claude mcp add --transport stdio meeting-notes -- python /full/path/to/solution_server.py
"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "part12_mcp"))
from server import NOTES, server      # the same MCPServer object, with search_notes and list_notes

# A promise in our notes looks like "- Leo to fix the slow checkout page by Friday."
PROMISE = re.compile(r"^-\s*([A-Z][a-z]+) to (.+?)\.?$")


@server.tool()
def action_items(person: str = "") -> str:
    """List who promised to do what, from all meeting notes. Optionally only one person's items."""
    rows = []
    for f in sorted(NOTES.glob("*.md")):
        for line in f.read_text(encoding="utf-8").splitlines():
            m = PROMISE.match(line.strip())
            if m and (not person or m.group(1).lower() == person.strip().lower()):
                rows.append(f"{m.group(1)}: {m.group(2)}  ({f.name})")
    return "\n".join(rows) or "no action items found"


if __name__ == "__main__":
    server.run()
