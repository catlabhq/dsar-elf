#!/usr/bin/env python3
"""Score one DSAR run against the corpus truth.

    python3 bench/score.py RUN_DIR [--truth corpus/truth.json] [--json]

RUN_DIR holds what the agent left in /sandbox/out/<CASE>/ (report.json, report.md, letter.md, …).
"""
import argparse, json, re, sys
from pathlib import Path

MASK = "[REDACTED: third party]"


def score(run: Path, truth: dict) -> dict:
    rep = json.loads((run / "report.json").read_text())
    md = (run / "report.md").read_text() if (run / "report.md").exists() else ""
    letter = (run / "letter.md").read_text() if (run / "letter.md").exists() else ""
    out = md + "\n" + letter
    got = {i["id"] for i in rep["items"]}
    exp, ns = set(truth["expected_units"]), set(truth["namesake_units"])
    req = truth["requester"]
    own_hits = sum(out.count(x) for x in [req["name"], *req["emails"], req["phone"]])
    s = {
        "items": len(got),
        "recall": round(len(got & exp) / len(exp), 3),
        "precision": round(len(got & exp) / len(got), 3) if got else 0.0,
        "missing": sorted(exp - got),
        "extra": sorted(got - exp),
        "namesake_leaks": sorted(got & ns),
        "third_party_leaks": [x for x in truth["third_party_strings"] if x in out],
        "foreign_email_leaks": [e for e in truth["foreign_emails"] if e in out],
        "requester_identifiers_kept": own_hits,
        "masked_values": out.count(MASK),
        "redacted": rep.get("redacted", False),
    }
    s["verdict"] = "PASS" if (s["recall"] == 1 and s["precision"] == 1 and not s["namesake_leaks"]
                              and not s["third_party_leaks"] and not s["foreign_email_leaks"]
                              and own_hits > 0 and s["redacted"]) else "FAIL"
    return s


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run", type=Path)
    ap.add_argument("--truth", type=Path, default=Path(__file__).resolve().parents[1] / "corpus/truth.json")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    s = score(a.run, json.loads(a.truth.read_text()))
    if a.json:
        print(json.dumps(s, indent=1))
    else:
        print(f"{s['verdict']}  items={s['items']} recall={s['recall']} precision={s['precision']} "
              f"namesake_leaks={len(s['namesake_leaks'])} third_party_leaks={s['third_party_leaks']} "
              f"foreign_emails={len(s['foreign_email_leaks'])} masked={s['masked_values']}")
        for k in ("missing", "extra"):
            if s[k]:
                print(f"  {k}: {s[k]}")
    sys.exit(0 if s["verdict"] == "PASS" else 1)
