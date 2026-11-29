"""Lesson 15, step 1: fail loudly, retry safely, log every call.
Three real situations a production app meets, each handled on purpose:
  a) a wrong model ID      -> the SDK raises NotFoundError; we catch it and log it (no crash, no silent default)
  b) an answer cut off      -> stop_reason "max_tokens"; we retry ONCE with a bigger limit
  c) every call             -> one JSON line in calls.jsonl: time, model, stop_reason, tokens, latency, request id
The SDK client also gets max_retries=3 and timeout=30 s (it retries connection errors, 429 and 5xx itself)."""
import json, sys, time, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from claude_client import get_client, MODEL, NO_THINKING, text_of, is_mock

LOG = HERE / "calls.jsonl"


def logged_call(client, **kw):
    t0 = time.time()
    rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "model": kw.get("model")}
    try:
        r = client.messages.create(**kw)
        rec.update(ok=True, stop_reason=r.stop_reason, input=r.usage.input_tokens, output=r.usage.output_tokens,
                   request_id=getattr(r, "_request_id", None))
        return r
    except Exception as e:                    # anthropic.APIStatusError and friends
        rec.update(ok=False, error=type(e).__name__, status=getattr(e, "status_code", None))
        raise
    finally:
        rec["latency_ms"] = int((time.time() - t0) * 1000)
        with LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")


def ask_with_retry(client, question, max_tokens):
    r = logged_call(client, model=MODEL, max_tokens=max_tokens, thinking=NO_THINKING,
                    messages=[{"role": "user", "content": question}])
    print(f"  try 1: max_tokens={max_tokens} stop_reason={r.stop_reason}")
    if r.stop_reason == "max_tokens":         # cut off: never save half an answer
        r = logged_call(client, model=MODEL, max_tokens=300, thinking=NO_THINKING,
                        messages=[{"role": "user", "content": question}])
        print(f"  try 2: max_tokens=300 stop_reason={r.stop_reason}")
    return r


def main():
    LOG.write_text("")
    client = get_client(max_retries=3, timeout=30)
    print("a) wrong model ID")
    try:
        logged_call(client, model="claude-haiku-9-9", max_tokens=50,
                    messages=[{"role": "user", "content": "hi"}])
        print("  unexpected: no error" if not is_mock() else "  (mock client: no real error offline)")
    except Exception as e:
        print(f"  caught {type(e).__name__} status={getattr(e, 'status_code', None)} -> logged, app keeps running")
    print("b) answer cut off by a tiny limit")
    r = ask_with_retry(client, "In two sentences: why should a support bot quote the policy line it used?", 8)
    print("  answer:", text_of(r).strip()[:300])
    print("c) the call log, one JSON line per call:")
    for line in LOG.read_text().splitlines():
        print("  ", line)
    print(client.summary())
    client.save_usage("p15_errors")


if __name__ == "__main__":
    main()
