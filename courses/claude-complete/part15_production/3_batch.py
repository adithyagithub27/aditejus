"""Lesson 15, step 3: the Message Batches API. Same 8 tickets, sent as ONE batch, results collected later.
Batch requests cost 50% of the normal token price (platform.claude.com/docs/en/about-claude/pricing,
checked 2026-11-15). Good for big jobs that can wait: old tickets, nightly reports."""
import json, sys, time, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from claude_client import MODEL, PRICE, NO_THINKING, is_mock

SYSTEM = ("Classify the customer message into exactly one category: billing, technical, account, other. "
          "Reply with the category word only.")
WAIT_SEC = 12 * 60


def main():
    if is_mock():
        print("MOCK mode: the batch API is not simulated offline. Run with a real key in CI.")
        return
    import anthropic
    client = anthropic.Anthropic()
    cases = json.loads((HERE.parent / "part13_structured" / "eval_cases.json").read_text(encoding="utf-8"))
    batch = client.messages.batches.create(requests=[
        {"custom_id": f"ticket-{i}", "params": {"model": MODEL, "max_tokens": 10, "thinking": NO_THINKING,
                                                "system": SYSTEM, "messages": [{"role": "user", "content": c["text"]}]}}
        for i, c in enumerate(cases)])
    print("batch", batch.id[:12] + "...", "status", batch.processing_status)
    t0 = time.time()
    while batch.processing_status != "ended" and time.time() - t0 < WAIT_SEC:
        time.sleep(10)
        batch = client.messages.batches.retrieve(batch.id)
    print(f"status {batch.processing_status} after {time.time() - t0:.0f} s, counts {batch.request_counts}")
    if batch.processing_status != "ended":
        print("not finished in time: results stay available for later collection")
        return
    tin = tout = ok = 0
    for res in client.messages.batches.results(batch.id):
        i = int(res.custom_id.split("-")[1])
        if res.result.type != "succeeded":
            print(f"{res.custom_id}: {res.result.type}")
            continue
        m = res.result.message
        got = "".join(b.text for b in m.content if b.type == "text").strip().lower().strip(".")
        ok += got == cases[i]["label"]
        tin += m.usage.input_tokens; tout += m.usage.output_tokens
        print(f"{res.custom_id}: want={cases[i]['label']:<9} got={got:<9} {cases[i]['text']}")
    full = (tin * PRICE["input"] + tout * PRICE["output"]) / 1e6
    print(f"score {ok}/{len(cases)}  tokens in={tin} out={tout}  normal price ${full:.6f}  batch price ${full / 2:.6f}")


if __name__ == "__main__":
    main()
