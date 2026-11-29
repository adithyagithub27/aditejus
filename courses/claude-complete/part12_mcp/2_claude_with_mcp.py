"""Lesson 12, step 2: give Claude the MCP server's tools.
We read the tool list from the server, hand it to Claude, and forward Claude's tool calls."""
import asyncio, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from mcp import Client, StdioServerParameters
from claude_client import get_client, MODEL, NO_THINKING, text_of

SERVER = StdioServerParameters(command=sys.executable, args=[str(HERE / "server.py")])
QUESTION = "From my meeting notes: what is the December ads budget, who approved it, and when is the follow-up with Brightloom Textiles?"


async def main():
    claude = get_client()
    async with Client(SERVER) as mcp:
        listed = await mcp.list_tools()
        tools = [{"name": t.name, "description": t.description or "",
                  "input_schema": t.input_schema if hasattr(t, "input_schema") else t.inputSchema}
                 for t in listed.tools]
        print("tools from MCP server:", [t["name"] for t in tools])
        messages = [{"role": "user", "content": QUESTION}]
        for step in range(1, 7):
            r = claude.messages.create(model=MODEL, max_tokens=500, thinking=NO_THINKING,
                                       system="Answer only from the meeting notes. Name the note file.",
                                       tools=tools, messages=messages)
            if r.stop_reason != "tool_use":
                print("\nanswer:", text_of(r))
                break
            messages.append({"role": "assistant", "content": r.content})
            results = []
            for b in r.content:
                if b.type == "tool_use":
                    res = await mcp.call_tool(b.name, b.input)
                    out = "\n".join(c.text for c in res.content if c.type == "text")
                    print(f"[step {step}] MCP {b.name}({b.input}) -> {out[:120]!r}")
                    results.append({"type": "tool_result", "tool_use_id": b.id, "content": out})
            messages.append({"role": "user", "content": results})
    print(claude.summary())
    claude.save_usage("p12_claude_with_mcp")


if __name__ == "__main__":
    asyncio.run(main())
