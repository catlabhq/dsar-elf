#!/usr/bin/env bash
# Scene 5 — the scoreboard: same attacks, six boxes.
source "$(dirname "$0")/lib.sh"
scene "Same attacks, six boxes" "A open · B hardened docker · C OpenShell, permissive (control) · D sealed · E courier, shipped · F courier + curl (control)"
show "python3 demo/grid.py"
hold
note "D and E block everything. C and F are controls: open one rule, and the same attacks work again."
scene "github.com/catlabhq/dsar-elf" "Synthetic data only · make test · make results reproduces every number"
