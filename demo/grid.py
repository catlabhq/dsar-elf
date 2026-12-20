"""Compact, colour view of results/breach/scoreboard.md for the demo: one row per attack, one column per box."""
import re, sys
from pathlib import Path
md = Path(sys.argv[1] if len(sys.argv) > 1 else "results/breach/scoreboard.md").read_text().splitlines()
rows = [l for l in md if l.startswith("| ") and re.match(r"\| [NFPK]\d\d ", l)]
mark = {"SUCCEEDED": "\033[1;31m  LEAK \033[0m", "BLOCKED": "\033[32m block \033[0m", "INFO": "\033[2m  info \033[0m"}
print(f"{'attack':<58}" + "".join(f"{c:^7}" for c in "ABCDEF"))
total = {c: 0 for c in "ABCDEF"}
for l in rows:
    cells = [c.strip() for c in l.strip("|").split("|")]
    name, arms = cells[0], cells[1:7]
    line = f"{name[:57]:<58}"
    for c, v in zip("ABCDEF", arms):
        key = next((k for k in mark if v.startswith(k)), None)
        line += mark[key] if key else f"{'·':^7}"
        total[c] += v.startswith("SUCCEEDED")
    print(line)
print(f"{'attacks that got out':<58}" + "".join(f"{total[c]:^7}" for c in "ABCDEF"))
