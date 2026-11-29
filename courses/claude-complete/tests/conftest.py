import os, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
os.environ["CLAUDE_MOCK"] = "1"          # tests never call the real API
os.environ.pop("CLAUDE_USAGE_FILE", None)
for p in ("common", "part11_tools", "part14_capstone", "part13_structured"):
    sys.path.insert(0, str(ROOT / p))
