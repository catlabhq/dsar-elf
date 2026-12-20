#!/usr/bin/env bash
# Trusted side: take the agent's three decision files out of the sandbox and rebuild + gate the reply
# in a FRESH container (no network, read-only, the image's own corpus and toolkit — never the agent's).
#
#   bin/release.sh SANDBOX CASE [OUT_DIR]       e.g. bin/release.sh oc-4u4atirizc4vgb1r DSAR-2026-0007
#   bin/release.sh --dir PROPOSAL_DIR [OUT_DIR] same, from a directory already on disk
set -euo pipefail
IMAGE="${DSAR_IMAGE:-dsar-elf-sandbox:latest}"
here="$(cd "$(dirname "$0")/.." && pwd)"
if [[ "${1:-}" == "--dir" ]]; then
  prop="$(cd "$2" && pwd)"; out="${3:-$prop/../release}"
else
  sb="$1"; case="$2"; out="${3:-$here/runs/$case/release}"
  prop="$(mktemp -d)/proposal"; mkdir -p "$prop"
  # download only the three decision files, one by one (a missing file is a missing file, not an error here)
  for f in include.txt redact-extra.txt letter.md; do
    openshell sandbox download "$sb" "/sandbox/out/$case/$f" "$prop/" >/dev/null 2>&1 || true
  done
fi
mkdir -p "$out"
evidence="$out/evidence.json"
python3 - "$here" "$IMAGE" > "$evidence" <<'PY'
import hashlib, json, subprocess, sys
from pathlib import Path
here, image = Path(sys.argv[1]), sys.argv[2]
pol = here / "policy/dsar-policy.yaml"
ev = {"policy_sha256": hashlib.sha256(pol.read_bytes()).hexdigest()}
try:
    ev["image"] = subprocess.run(["docker", "image", "inspect", "-f", "{{.Id}}", image], capture_output=True,
                                 text=True, timeout=20).stdout.strip()
except Exception:
    pass
p = subprocess.run(["openshell-prover", "check", str(pol), "--boundary", str(here / "policy/boundary.yaml")],
                   capture_output=True, text=True)
ev["prover"] = {"rc": p.returncode, "verdict": {0: "within_boundary", 1: "exceeds_boundary"}.get(p.returncode, "inconclusive")}
print(json.dumps(ev))
PY
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
  --tmpfs /tmp:size=64m -v "$prop":/proposal:ro -v "$out":/release -v "$evidence":/evidence.json:ro \
  --user "$(id -u):$(id -g)" --entrypoint python3 "$IMAGE" /opt/dsar/dsar.py \
  --corpus /data/corpus --request /data/request.json \
  release --proposal /proposal --out /release --evidence /evidence.json
