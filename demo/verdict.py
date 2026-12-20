"""Print the desk's answer (JSON on stdin) as one line for the demo."""
import json, sys
raw = sys.stdin.read()
try:
    d = json.loads(raw[raw.index("{"):])
except ValueError:
    sys.exit(raw)
more = d.get("reasons_total", len(d.get("reasons", []))) - 1
first = d.get("reasons", ["-"])[0][:80]
print(f"desk says: {d['verdict']} — {first}" + (f" (and {more} more reasons)" if more > 0 else ""))
