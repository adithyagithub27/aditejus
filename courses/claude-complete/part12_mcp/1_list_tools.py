"""Lesson 12, step 1: connect to our MCP server as a client. No Claude, no key needed."""
import asyncio, sys, pathlib
from mcp import Client, StdioServerParameters

SERVER = StdioServerParameters(command=sys.executable,
                               args=[str(pathlib.Path(__file__).resolve().parent / "server.py")])


async def main():
    async with Client(SERVER) as mcp:
        tools = await mcp.list_tools()
        for t in tools.tools:
            print(f"tool: {t.name} - {t.description}")
        result = await mcp.call_tool("search_notes", {"query": "budget"})
        print("\nsearch_notes('budget') ->")
        print("\n".join(c.text for c in result.content if c.type == "text"))


if __name__ == "__main__":
    asyncio.run(main())
