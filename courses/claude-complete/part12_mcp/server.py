"""Lesson 12: a tiny MCP server that lets any MCP client (Claude Code, Claude Desktop,
or your own program) search your meeting notes.

Run by a client, not by hand. Claude Code example (verified on code.claude.com/docs/en/mcp, 2026-10-30):
    claude mcp add --transport stdio meeting-notes -- python /full/path/to/part12_mcp/server.py
Python MCP SDK: mcp 2.3.0 (FastMCP is called MCPServer in 2.x).
"""
import pathlib
from mcp.server.mcpserver import MCPServer

NOTES = pathlib.Path(__file__).resolve().parent / "notes"
server = MCPServer("meeting-notes")


@server.tool()
def search_notes(query: str) -> str:
    """Search the meeting notes. Returns matching lines with the note's file name."""
    # match on the first 4 letters, so "carry" also finds "carried"
    words = [w.lower()[:4] for w in query.split() if len(w) > 2] or [query.lower()]
    hits = []
    for f in sorted(NOTES.glob("*.md")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if any(w in line.lower() for w in words):
                hits.append(f"{f.name}: {line.strip()}")
    return "\n".join(hits) or "no matching lines"


@server.tool()
def list_notes() -> str:
    """List the meeting note files, newest last."""
    return "\n".join(f.name for f in sorted(NOTES.glob("*.md")))


if __name__ == "__main__":
    server.run()  # stdio: the client talks to us through stdin/stdout
