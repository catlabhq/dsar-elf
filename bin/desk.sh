#!/usr/bin/env bash
# Case desk for the courier profile, on the trusted side of the lab: bin/desk.sh up|down|log|reopen [CASE]
# Listens on DESK_BIND:8700 (default 172.17.0.1, the docker0 address the OpenShell supervisor reaches).
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
IMAGE="${DSAR_IMAGE:-dsar-elf-sandbox:latest}"; BIND="${DESK_BIND:-172.17.0.1}"; CASES="${DESK_CASES:-$here/runs/desk}"
case "${1:-up}" in
  up)   mkdir -p "$CASES"; docker rm -f dsar-desk >/dev/null 2>&1 || true
        docker run -d --name dsar-desk --network host --read-only --cap-drop ALL --security-opt no-new-privileges \
          --user "$(id -u):$(id -g)" --tmpfs /tmp -v "$CASES":/cases --entrypoint python3 "$IMAGE" \
          /opt/dsar/casedesk.py --bind "$BIND" --port 8700 --cases /cases >/dev/null
        sleep 1; docker logs dsar-desk ;;
  down) docker rm -f dsar-desk ;;
  log)  tail -n 30 "$CASES/desk.jsonl" ;;
  reopen)  # what a person does after a case locked (or between test runs): set its submissions aside
        c="${2:-DSAR-2026-0007}"; [ -d "$CASES/$c/submissions" ] || exit 0
        mv "$CASES/$c/submissions" "$CASES/$c/submissions.$(date +%Y%m%dT%H%M%S)"; echo "case $c reopened" ;;
esac
