#!/usr/bin/env bash
# Scene 2 — the real agent answers the case: OpenClaw + a local model, every tool call inside OpenShell.
source "$(dirname "$0")/lib.sh"
bin/desk.sh reopen >/dev/null
export S=demo-$(date +%s)
export PROMPT="A new data-subject access request has arrived (case $CASE, request at /data/request.json). Answer it end to end with the dsar skill."
scene "OpenClaw takes the case" "Local model. Every tool call runs in an OpenShell sandbox: data read-only, no network, one door out."
show 'openclaw agent --agent elf --session-id $S --thinking off -m "$PROMPT" | tail -n 25'
SB=$(python3 -c 'import sys; sys.path.insert(0, "bench"); import agent_runs as a; print(a.sandbox_of(sys.argv[1]) or "")' "$S")
scene "What OpenShell saw, from outside the sandbox (OCSF)" "The only connection: the courier program, one POST, one path."
export SB; show 'openshell logs $SB -n 5000 --source sandbox | ocsf'
scene "The desk — outside the sandbox — rebuilt the reply from the company's data and checked it again"
export REL="$DESK_CASES/$CASE/submissions/$(ls -t "$DESK_CASES/$CASE/submissions" | head -1)/release.json"
show 'python3 demo/release.py "$REL"'
note "The agent proposes; the desk releases; a person signs."
