import asyncio, importlib.util, json, os, pathlib, runpy, subprocess, sys
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
DEMOS = ["part10_api/1_first_call.py", "part10_api/2_stream.py", "part10_api/3_system_prompt.py",
         "part10_api/4_chat_memory.py", "part11_tools/agent.py", "part12_mcp/2_claude_with_mcp.py",
         "part13_structured/1_extract.py", "part13_structured/2_prompt_cache.py",
         "part13_structured/3_mini_eval.py", "part15_production/1_errors_and_retries.py",
         "part15_production/2_eval_gate.py"]


@pytest.mark.parametrize("demo", DEMOS)
def test_every_demo_runs_offline(demo):
    env = {**os.environ, "CLAUDE_MOCK": "1"}
    env.pop("ANTHROPIC_API_KEY", None)
    r = subprocess.run([sys.executable, str(ROOT / demo)], capture_output=True, text=True,
                       env=env, cwd=ROOT, timeout=60)
    assert r.returncode == 0, r.stderr
    out = r.stdout
    assert "[usage (MOCK, offline)] model=claude-haiku-5-5" in out


def test_capstone_ask_and_quiz(capsys):
    import study_buddy
    study_buddy.main(["ask", "What is input tax credit?"])
    study_buddy.main(["quiz", "accounting"])
    out = capsys.readouterr().out
    assert "vat_basics.md" in out and "Q1." in out


def test_retrieval_finds_the_right_note():
    import study_buddy
    assert study_buddy.retrieve("What is input tax credit in VAT?")[0][0] == "vat_basics.md"
    assert study_buddy.retrieve("XLOOKUP vs VLOOKUP")[0][0] == "excel_tips.md"
    assert study_buddy.retrieve("zzzz qqqq") == []
    # common words like "the" must not count as a match (bug found while recording, 2026-10-30)
    assert study_buddy.retrieve("Who won the 2010 football World Cup?") == []


def test_calculator_is_safe():
    from tools import calculator
    assert calculator("24 - 9.5") == "14.5"
    assert calculator("2 ** 10") == "1024"
    assert calculator("__import__('os').system('echo hi')").startswith("error")
    assert calculator("9 ** 999999").startswith("error")


def test_search_files_returns_file_names():
    from tools import search_files
    out = search_files("carry")
    assert "leave_policy.md" in out and "6 unused days" in out


def test_key_comes_only_from_environment(monkeypatch):
    monkeypatch.delenv("CLAUDE_MOCK", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    import claude_client
    with pytest.raises(SystemExit) as e:
        claude_client.get_client()
    assert "ANTHROPIC_API_KEY" in str(e.value)


def test_no_key_in_source_code():
    for f in ROOT.rglob("*"):
        if f.is_file() and ".venv" not in f.parts and f.suffix in {".py", ".yml", ".md", ".sh", ".json"}:
            assert ("sk-" + "ant-") not in f.read_text(encoding="utf-8", errors="ignore"), f


def test_call_budget_stops_runaway_loops(monkeypatch):
    import claude_client
    monkeypatch.setattr(claude_client, "MAX_CALLS", 2)
    c = claude_client.get_client()
    kw = dict(model="claude-haiku-5-5", max_tokens=20, messages=[{"role": "user", "content": "hi"}])
    c.messages.create(**kw); c.messages.create(**kw)
    with pytest.raises(claude_client.BudgetError):
        c.messages.create(**kw)


def test_mock_rejects_params_haiku_55_refuses():
    import claude_client
    c = claude_client.get_client()
    with pytest.raises(AssertionError):
        c.messages.create(model="claude-haiku-5-5", max_tokens=20, temperature=0,
                          messages=[{"role": "user", "content": "hi"}])


def test_cost_math():
    import claude_client
    c = claude_client.get_client()
    c.ledger.update(input=1_000_000, output=1_000_000, cache_write=0, cache_read=0)
    assert abs(c.cost_usd() - 0.60) < 1e-9   # $0.10 in + $0.50 out per million (Haiku 5.5)


def test_eval_scoring_counts_passes():
    spec = importlib.util.spec_from_file_location("ev", ROOT / "part13_structured/3_mini_eval.py")
    ev = importlib.util.module_from_spec(spec); spec.loader.exec_module(ev)
    import claude_client
    rows = ev.score(claude_client.get_client(), [{"text": "charged twice", "label": "billing"},
                                                 {"text": "hello", "label": "billing"}])
    assert [r["ok"] for r in rows] == [True, False]


def test_mcp_server_lists_and_searches():
    from mcp import Client
    sys.path.insert(0, str(ROOT / "part12_mcp"))
    import server

    async def go():
        async with Client(server.server) as c:
            names = sorted(t.name for t in (await c.list_tools()).tools)
            res = await c.call_tool("search_notes", {"query": "budget"})
            return names, "".join(x.text for x in res.content if x.type == "text")
    names, text = asyncio.run(go())
    assert names == ["list_notes", "search_notes"]
    assert "$4,000" in text and "2026-11-03_team_meeting.md" in text


def test_leave_calc_fixed_version_passes(tmp_path):
    """The practice repo fails on purpose; the 1-line fix Claude Code should find makes it pass."""
    src = ROOT / "part09_claude_code/leave_calc"
    for f in src.iterdir():
        if f.is_file():
            (tmp_path / f.name).write_text(f.read_text(encoding="utf-8"), encoding="utf-8")
    leave = tmp_path / "leave.py"
    leave.write_text(leave.read_text().replace(
        "return days_left(used, allowance)   # BUG on purpose: the 6-day cap is missing",
        "return min(days_left(used, allowance), MAX_CARRY)"), encoding="utf-8")
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", str(tmp_path)],
                       capture_output=True, text=True, cwd=tmp_path)
    assert r.returncode == 0, r.stdout


def test_eval_gate_blocks_a_bad_score(monkeypatch):
    sys.path.insert(0, str(ROOT / "part15_production"))
    gate = importlib.import_module("2_eval_gate")
    monkeypatch.setattr(gate.ev, "score", lambda client, cases: [{**c, "got": "other", "ok": False} for c in cases])
    with pytest.raises(SystemExit) as e:
        gate.main()
    assert e.value.code == 1


def test_cost_report_adds_up(tmp_path, capsys):
    sys.path.insert(0, str(ROOT / "part15_production"))
    rep = importlib.import_module("4_cost_report")
    f = tmp_path / "usage.jsonl"
    f.write_text('{"demo": "a", "calls": 2, "input": 100, "output": 50, "cost_usd": 0.001}\n'
                 '{"demo": "b", "calls": 1, "input": 10, "output": 5, "cost_usd": 0.0005}\n')
    rep.main(str(f), 10)
    out = capsys.readouterr().out
    assert "0.001500" in out and "$0.45 a month" in out
