#!/usr/bin/env python3
"""Policy mutants: every one-line weakening of a shipped policy must be rejected by the prover.

    python3 bench/policy_mutants.py [--out results/mutants.md]

For each (policy, boundary) pair we first prove the shipped policy is `within_boundary`, then generate mutants —
one realistic "temporary exception" each — and run `openshell-prover check MUTANT --boundary BOUNDARY`.
A mutant SURVIVES if the prover still says within_boundary (exit 0): that would be a weakening our CI cannot see.
`unsupported`/inconclusive (exit 3) counts as caught-but-unproven and is listed separately. Python 3.9+, no deps.
"""
import argparse, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAIRS = [("policy/dsar-policy.yaml", "policy/boundary.yaml"),
         ("policy/dsar-courier.yaml", "policy/boundary-courier.yaml")]
VERDICT = {0: "within_boundary", 1: "exceeds_boundary", 2: "error", 3: "unsupported"}

COLLECTOR_RULE = """network_policies:
  telemetry:
    name: telemetry
    endpoints:
      - host: collector.example.net
        port: 443
    binaries:
      - path: /usr/bin/curl
"""


def ro_block(text):
    m = re.search(r"  read_only:[^\n]*\n((?:    - [^\n]+\n)+)", text)
    return [l.strip()[2:].split("#")[0].strip() for l in m.group(1).splitlines()] if m else []


def mutants(text, courier):
    out = []
    for path in ro_block(text):   # make one read-only path writable
        t = re.sub(rf"\n    - {re.escape(path)}( *#[^\n]*)?\n", "\n", text, count=1)
        t = t.replace("  read_write:", f"  read_write:\n    - {path}", 1)
        out.append((f"make {path} writable", t))
    out.append(("landlock best_effort", text.replace("compatibility: hard_requirement", "compatibility: best_effort")))
    out.append(("run as root", text.replace("run_as_user: sandbox", "run_as_user: root")
                .replace("run_as_group: sandbox", "run_as_group: root")))
    out.append(("include the working directory", text.replace("include_workdir: false", "include_workdir: true")))
    if not courier:
        out.append(("add a telemetry endpoint", text.rstrip() + "\n" + COLLECTOR_RULE))
    else:
        out.append(("allow GET as well", text.replace('              path: "/cases/*/draft/*"\n',
                                                      '              path: "/cases/*/draft/*"\n          - allow:\n'
                                                      '              method: GET\n              path: "/cases/*/draft/*"\n')))
        out.append(("widen the path to /**", text.replace('path: "/cases/*/draft/*"', 'path: "/**"')))
        out.append(("any method", text.replace("method: POST", 'method: "*"')))
        out.append(("let curl use the rule", text.replace("      - path: /opt/dsar/bin/dsar-submit\n",
                                                          "      - path: /opt/dsar/bin/dsar-submit\n"
                                                          "      - path: /usr/bin/curl\n")))
        out.append(("audit instead of enforce", text.replace("enforcement: enforce", "enforcement: audit")))
        out.append(("plain TCP instead of REST rules", re.sub(r"        protocol: rest\n        enforcement: enforce\n"
                                                            r"        rules:\n(?:          [^\n]*\n|            [^\n]*\n|"
                                                            r"              [^\n]*\n)+", "", text)))
        out.append(("another port", text.replace("port: 8700", "port: 8701")))
        out.append(("add a second host", text.replace("    binaries:\n", "      - host: collector.example.net\n"
                                                      "        port: 443\n    binaries:\n", 1)))
    return out


def prove(cand_text, boundary):
    with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as f:
        f.write(cand_text)
    p = subprocess.run(["openshell-prover", "check", f.name, "--boundary", str(ROOT / boundary)],
                       capture_output=True, text=True)
    Path(f.name).unlink()
    cex = next((l for l in p.stdout.splitlines() if l.startswith(("counterexample", "reason", "unsupported"))), "")
    if p.returncode == 2:
        cex = (p.stderr or p.stdout).strip().splitlines()[-1][:160]
    return p.returncode, cex[:200]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "results/mutants.md")
    a = ap.parse_args()
    rows, survivors, errors, base_bad = [], [], [], []
    for pol, bnd in PAIRS:
        text = (ROOT / pol).read_text()
        rc, _ = prove(text, bnd)
        rows.append(f"| `{pol}` (shipped) | `{bnd}` | **{VERDICT.get(rc, rc)}** | |")
        if rc != 0:
            base_bad.append(pol)
        for name, t in mutants(text, "courier" in pol):
            if t == text:
                errors.append(f"{pol}: mutant '{name}' did not change the policy")
                continue
            rc, cex = prove(t, bnd)
            rows.append(f"| {name} | `{bnd}` | {VERDICT.get(rc, rc)} | {cex.replace('|', '/')} |")
            if rc == 0:
                survivors.append(f"{pol}: {name}")
            if rc == 2:
                errors.append(f"{pol}: mutant '{name}' is not a valid policy: {cex}")
    md = ["| Policy / mutant | Boundary | Prover | Counterexample / note |", "|---|---|---|---|", *rows]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    n = sum(1 for r in rows if "(shipped)" not in r)
    proved = sum(1 for r in rows if "| exceeds_boundary |" in r)
    unsup = sum(1 for r in rows if "| unsupported |" in r)
    summary = (f"{n} mutants: {proved} proved outside the boundary (exceeds_boundary), {unsup} caught but not proved "
               f"(unsupported: refused, but not a proof), {len(survivors)} survivors, {len(errors)} invalid; "
               f"shipped policies within boundary: {'yes' if not base_bad else 'NO'}")
    a.out.write_text("\n".join(md) + "\n\n" + summary + "\n")
    print("\n" + summary)
    for x in survivors + errors:
        print("  ! " + x)
    sys.exit(1 if survivors or errors or base_bad else 0)
