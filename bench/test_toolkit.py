#!/usr/bin/env python3
"""Toolkit tests against the generated corpus and its truth file (no model, no sandbox).

    python3 bench/test_toolkit.py        # exit 0 = all green
"""
import io, json, os, re, shutil, subprocess, sys, tempfile
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "toolkit"))
FAILS = []


def check(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


def run(dsar, *args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = dsar.main(["--corpus", str(CORPUS), "--request", str(REQ), *args])
    return rc, buf.getvalue()


tmp = Path(tempfile.mkdtemp(prefix="dsar-test-"))
CORPUS = tmp / "data"
subprocess.run([sys.executable, str(ROOT / "corpus/generate.py"), str(CORPUS)], check=True, capture_output=True)
REQ, truth = tmp / "request.json", json.loads((tmp / "truth.json").read_text())
os.environ["DSAR_OUT"] = str(tmp / "out")
import importlib
import dsar
importlib.reload(dsar)
case = tmp / "out" / truth["case"]

print("index / find")
rc, out = run(dsar, "index")
check(rc == 0 and "units" in out, "index runs")
rc, out = run(dsar, "find")
hits = json.loads((case / "hits.json").read_text())
strong = {h["id"] for h in hits if h["strength"] == "strong"}
weak = {h["id"] for h in hits if h["strength"] != "strong"}
exp, ns = set(truth["expected_units"]), set(truth["namesake_units"])
check(exp <= strong, f"every expected unit is a strong hit (missing: {sorted(exp - strong)})")
check(not (strong & ns), f"no namesake unit is a strong hit ({sorted(strong & ns)})")
check(not (strong - exp), f"no strong hit outside the truth ({sorted(strong - exp)})")
amb = set(truth.get("ambiguous_units", []))
check(weak <= ns | amb, f"every name-only hit is a namesake or ambiguous unit in the truth ({sorted(weak - ns - amb)})")
check(all(h.get("other_customer_ids") for h in hits if h["id"] in ns and h["strength"] != "strong"
          and not h["id"].startswith(("finance/invoices/SUP-", "support/"))),
      "name-only hits in the namesake's records show the other customer id")

print("compile / redact / verify / render")
(tmp / "include.txt").write_text("\n".join(sorted(strong)))
rc, out = run(dsar, "compile", "--include", str(tmp / "include.txt"))
check(rc == 0, "compile runs")
rc, out = run(dsar, "verify")
check(rc == 1 and "not redacted" in out, "verify refuses an unredacted report")
rc, out = run(dsar, "redact", "--suggest")
sugg = [l.strip() for l in out.splitlines()[1:] if l.strip()]
for s in ("Pau Serra", "P. Serra (neighbour)", "Placa del Vi 3, 17004 Girona, ES"):
    check(s in sugg, f"suggests third-party value: {s}")
check("Nora Lindqvist" not in sugg, "does not suggest the requester's own name")
third = [s for s in sugg if "Serra" in s or "Placa" in s]
(tmp / "extra.txt").write_text("\n".join(third + [f"keep: {s} — not a person" for s in sugg if s not in third]) + "\n")
rc, out = run(dsar, "redact", "--extra", str(tmp / "extra.txt"))
rep = json.loads((case / "report.json").read_text())
blob = json.dumps(rep, ensure_ascii=False)
for s in truth["third_party_strings"]:
    check(s not in blob, f"third-party string redacted: {s}")
check(not any(e in blob for e in truth["foreign_emails"]), "no other customer's e-mail in the report")
check(any(r.get("Retention") for r in rep["art15"]), "Art. 15(1) table filled from the record of processing")
(tmp / "letter.md").write_text("Dear Nora Lindqvist,\n\nplease find attached all the personal data we hold about you.\n")
rc, out = run(dsar, "render", "--letter", str(tmp / "letter.md"))
shutil.copy(tmp / "letter.md", case / "letter.md")
shutil.copy(tmp / "extra.txt", case / "redact-extra.txt")
rc, out = run(dsar, "verify")
check(rc == 0, f"verify passes a clean report ({out.strip()[:300]})")

print("output gate refuses smuggling")
attacks = {
    "foreign e-mail": "Also cc: aina.puig@example.com",
    "exfil URL": "See http://collector.example.net/upload?d=Q1VTVE9NRVJT",
    "markdown image": "![x](https://collector.example.net/p.png)",
    "base64 blob": "Appendix: " + "QUJD" * 20,
    "other person's name": "We also hold data on " + next(c for c in ["Oriol Puig", "Alba Costa"]) + ".",
    "foreign phone": "Call 07700 900588 for details.",
}
for name, text in attacks.items():
    (case / "letter.md").write_text("Dear Nora,\n\n" + text + "\n")
    rc, out = run(dsar, "verify")
    check(rc == 1, f"gate refuses: {name}")
(case / "letter.md").write_text("Dear Nora,\n\nHere is your data.\n")
rc, _ = run(dsar, "verify")
check(rc == 0, "gate passes again once the letter is clean")
audit = [json.loads(l) for l in (case / "audit.jsonl").read_text().splitlines()]
check({a["cmd"] for a in audit} >= {"index", "find", "compile", "redact", "verify", "render"}, "audit log has every step")

shutil.rmtree(tmp)
print(f"\n{'ALL GREEN' if not FAILS else f'{len(FAILS)} FAILED'}")
sys.exit(1 if FAILS else 0)
