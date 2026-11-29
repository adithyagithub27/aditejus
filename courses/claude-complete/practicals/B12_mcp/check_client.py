"""Practical B12: test the server like a client would. Runs the server in-process (same as the course test)."""
import asyncio
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mcp import Client
import solution_server


async def main():
    async with Client(solution_server.server) as c:
        print("tools:", sorted(t.name for t in (await c.list_tools()).tools))
        for args in ({}, {"person": "leo"}, {"person": "Nobody"}):
            res = await c.call_tool("action_items", args)
            print(f"\naction_items({args}) ->")
            print("".join(x.text for x in res.content if x.type == "text"))


asyncio.run(main())
