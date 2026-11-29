"""An offline stand-in for anthropic.Anthropic(), used when CLAUDE_MOCK=1.

It returns objects with the same shape as the real SDK (content blocks with a
.type, stop_reason, usage), so the demos and tests run with no key and no
internet. The words it says are canned and clearly marked "MOCK". Never quote
mock output as Claude's answer: the real outputs come from the CI run.
"""
from __future__ import annotations

import json
import re
from types import SimpleNamespace as NS


def _tokens(x) -> int:
    return max(1, len(json.dumps(x, default=str)) // 4)


def _flatten(content) -> str:
    if isinstance(content, str):
        return content
    parts = []
    for b in content:
        if isinstance(b, dict):
            parts.append(str(b.get("text") or b.get("content") or ""))
        else:
            parts.append(str(getattr(b, "text", "") or ""))
    return " ".join(parts)


def _first_user_text(messages) -> str:
    for m in messages:
        if m["role"] == "user":
            t = _flatten(m["content"])
            if t.strip():
                return t
    return ""


def _tool_results(messages):
    out = []
    for m in messages:
        if m["role"] == "user" and not isinstance(m["content"], str):
            for b in m["content"]:
                if isinstance(b, dict) and b.get("type") == "tool_result":
                    out.append(b)
    return out


def _called_tools(messages):
    names = []
    for m in messages:
        if m["role"] == "assistant" and not isinstance(m["content"], str):
            for b in m["content"]:
                n = b.get("name") if isinstance(b, dict) else getattr(b, "name", None)
                t = b.get("type") if isinstance(b, dict) else getattr(b, "type", None)
                if t == "tool_use":
                    names.append(n)
    return names


TOPICS = ["leave", "expense", "refund", "password", "laptop", "travel", "wifi", "holiday",
          "photosynthesis", "newton", "budget", "invoice", "meeting"]


def _guess_query(q: str) -> str:
    low = q.lower()
    for t in TOPICS:
        if t in low:
            return t
    words = re.findall(r"[a-zA-Z]{5,}", q)
    return max(words, key=len).lower() if words else q[:20]


def _guess_expression(q: str) -> str:
    nums = re.findall(r"\d+(?:\.\d+)?", q)
    if len(nums) >= 2:
        op = "-" if re.search(r"left|remain|minus|used", q, re.I) else "+"
        return f"{nums[0]} {op} {nums[1]}"
    return nums[0] if nums else "0"


def _classify(text: str) -> str:
    low = text.lower()
    rules = [("billing", ["refund", "charged", "invoice", "payment", "bill"]),
             ("account", ["password", "login", "log in", "verification code", "locked"]),
             ("technical", ["crash", "error", "slow", "bug", "not loading"])]
    for label, kws in rules:
        if any(k in low for k in kws):
            return label
    return "other"


def _fake_from_schema(schema: dict, defs: dict, name: str = ""):
    if "$ref" in schema:
        return _fake_from_schema(defs[schema["$ref"].split("/")[-1]], defs, name)
    if "anyOf" in schema:
        return _fake_from_schema(schema["anyOf"][0], defs, name)
    if "enum" in schema:
        return schema["enum"][0]
    t = schema.get("type")
    if t == "object":
        return {k: _fake_from_schema(v, defs, k) for k, v in schema.get("properties", {}).items()}
    if t == "array":
        n = 4 if name in ("options", "choices") else 2
        return [_fake_from_schema(schema.get("items", {}), defs, f"{name} {i + 1}") for i in range(n)]
    if t == "integer":
        return 1
    if t == "number":
        return 100.0 if name != "total_usd" else 200.0
    if t == "boolean":
        return True
    return f"MOCK {name}".strip()


class _Messages:
    def __init__(self, owner):
        self.owner = owner

    def _usage(self, kw, out_obj):
        sys_blocks = kw.get("system")
        inp = _tokens(kw.get("messages")) + _tokens(kw.get("tools", [])) + _tokens(sys_blocks or "")
        cw = cr = 0
        cached_text = None
        if isinstance(sys_blocks, list):
            cached_text = "".join(b.get("text", "") for b in sys_blocks if b.get("cache_control"))
        elif kw.get("cache_control") and sys_blocks:
            cached_text = str(sys_blocks)
        if cached_text and len(cached_text) // 4 >= 512:  # Haiku 5.5 minimum, 2026-10-30
            n = len(cached_text) // 4
            if cached_text in self.owner.cache:
                cr = n
            else:
                cw = n
                self.owner.cache.add(cached_text)
            inp = max(1, inp - n)
        return NS(input_tokens=inp, output_tokens=_tokens(out_obj),
                  cache_creation_input_tokens=cw, cache_read_input_tokens=cr)

    def _reply_text(self, kw) -> str:
        system = _flatten(kw.get("system") or "") if not isinstance(kw.get("system"), str) else kw["system"]
        msgs = kw["messages"]
        last = _flatten(msgs[-1]["content"])
        if "classify" in system.lower():
            return _classify(last)
        results = _tool_results(msgs)
        if results:
            joined = " | ".join(str(r.get("content"))[:120] for r in results)
            return f"MOCK answer built from {len(results)} tool result(s): {joined}"
        return f"MOCK reply to: {last[:80]}"

    def create(self, **kw):
        assert kw.get("model") and kw.get("max_tokens") and kw.get("messages"), "model, max_tokens, messages are required"
        assert kw["messages"][-1]["role"] == "user", "Haiku 5.5 does not accept assistant prefill: end with a user turn"
        for bad in ("temperature", "top_p", "top_k"):
            assert bad not in kw, f"{bad} returns an error on Claude Haiku 5.5 (omit it)"
        tools = kw.get("tools") or []
        msgs = kw["messages"]
        if tools:
            called = _called_tools(msgs)
            q = _first_user_text(msgs)
            for t in tools:
                name = t["name"]
                if name in called:
                    continue
                props = t.get("input_schema", {}).get("properties", {})
                if "search" in name:
                    args = {k: _guess_query(q) for k in props}
                elif "calc" in name:
                    if not re.search(r"\d", q):
                        continue
                    args = {k: _guess_expression(q) for k in props}
                else:
                    args = {k: q[:200] for k in props}
                block = NS(type="tool_use", id=f"toolu_mock_{len(called)}", name=name, input=args)
                content = [block]
                return NS(id="msg_mock", model=kw["model"], role="assistant", content=content,
                          stop_reason="tool_use", usage=self._usage(kw, args))
        fmt = (kw.get("output_config") or {}).get("format")
        if fmt and fmt.get("type") == "json_schema":
            text = json.dumps(_fake_from_schema(fmt["schema"], fmt["schema"].get("$defs", {})))
        else:
            text = self._reply_text(kw)
        words = text.split()
        stop = "end_turn"
        if len(words) > kw["max_tokens"]:
            text, stop = " ".join(words[: kw["max_tokens"]]), "max_tokens"
        return NS(id="msg_mock", model=kw["model"], role="assistant",
                  content=[NS(type="text", text=text)], stop_reason=stop,
                  usage=self._usage(kw, text))

    def parse(self, output_format=None, **kw):
        schema = output_format.model_json_schema()
        data = _fake_from_schema(schema, schema.get("$defs", {}))
        resp = self.create(**{**kw, "output_config": {"format": {"type": "json_schema", "schema": schema}}})
        resp.parsed_output = output_format.model_validate(data)
        return resp

    def stream(self, **kw):
        final = self.create(**kw)
        text = "".join(b.text for b in final.content if b.type == "text")

        class _Stream:
            text_stream = iter([w + " " for w in text.split()])

            def get_final_message(self):
                return final

        class _CM:
            def __enter__(s):
                return _Stream()

            def __exit__(s, *exc):
                return False

        return _CM()


class MockAnthropic:
    def __init__(self):
        self.cache = set()
        self.messages = _Messages(self)
