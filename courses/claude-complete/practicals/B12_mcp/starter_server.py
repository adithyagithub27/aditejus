"""Practical B12 (starter): add an action_items tool to the Lesson 12 MCP server.
Fill in the TODOs, then test with check_client.py (change its import to starter_server).  (solution: solution_server.py)
"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "part12_mcp"))
from server import NOTES, server

# TODO 1: a regex for promise lines like "- Leo to fix the slow checkout page by Friday."
#         capture the name and the task
PROMISE = None


# TODO 2: register a tool with @server.tool(). The docstring is what clients (and Claude) read, so say
#         what it returns and that `person` is optional.
def action_items(person: str = "") -> str:
    """TODO"""
    # TODO 3: scan every NOTES/*.md line; return "Name: task  (file.md)" lines, filtered by person if given,
    #         or "no action items found"
    raise NotImplementedError


if __name__ == "__main__":
    server.run()
