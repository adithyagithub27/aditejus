import os
import sys
from pathlib import Path

# No telemetry, no Confident AI login: set before deepeval is imported anywhere.
os.environ.setdefault("DEEPEVAL_TELEMETRY_OPT_OUT", "1")
os.environ.setdefault("ERROR_REPORTING", "0")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
