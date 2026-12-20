#!/usr/bin/env bash
# Scene 4 — the policy is proved, and a one-line weakening is caught with a counterexample.
source "$(dirname "$0")/lib.sh"
scene "Is the policy what we think it is? Ask the prover." "openshell-prover checks it against the operator's boundary."
show "openshell-prover check policy/dsar-courier.yaml --boundary policy/boundary-courier.yaml 2>&1 | grep -E '^(result|coverage)'"
note "Now the shortcut someone takes on a Friday: widen the desk path to /**"
M=policy/friday-exception.yaml
sed 's#path: "/cases/\*/draft/\*"#path: "/**"#' policy/dsar-courier.yaml > "$M"
show "diff policy/dsar-courier.yaml $M"
show "openshell-prover check $M --boundary policy/boundary-courier.yaml 2>&1 | grep -E '^(result|counterexample)' | fold -s -w 120"
rm -f "$M"
note "make mutants tries 31 weakenings like this one, on both policies. None gets through."
show "tail -n 1 results/mutants.md | fold -s -w 120"
