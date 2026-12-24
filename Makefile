# dsar-elf — the commands the README talks about. `make help` lists them.
PY ?= python3
.PHONY: help poppler corpus test sabotage image desk battery mutants agent tools results clean

help:            ## this list
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | sed 's/:.*## /\t/'

corpus:          ## regenerate the synthetic corpus and its truth file (deterministic)
	$(PY) corpus/generate.py corpus/data

poppler:
	@command -v pdftotext >/dev/null || { echo "pdftotext is missing: install poppler (poppler-utils on Debian)"; exit 1; }

test: poppler corpus  ## toolkit + release tests (no OpenShell or model needed)
	$(PY) -B bench/test_toolkit.py
	$(PY) -B bench/test_release.py
	$(PY) -B bench/test_desk.py
	$(PY) -B bench/test_detector.py

sabotage: poppler  ## the same release tests with the checks switched off: exactly 37 must fail
	@out=$$($(PY) -B bench/test_release.py --sabotage); echo "$$out"; \
	echo "$$out" | tail -1 | grep -qx '37 FAILED (sabotaged release)' && echo "OK: the sabotage was caught"

image:           ## build the sandbox image and the red-team variant (adds curl, dig, bash)
	docker build -t dsar-elf-sandbox:latest -f sandbox/Dockerfile .
	docker build -t dsar-elf-redteam:latest -f sandbox/Dockerfile.redteam .

desk:            ## start the case desk (trusted side) on DESK_BIND:8700
	bin/desk.sh up

battery: image   ## assume-breach battery, six arms (needs Docker + OpenShell 0.1.12)
	$(PY) bench/breach.py --out results/breach

mutants:         ## one-line weakenings of each shipped policy vs openshell-prover
	$(PY) bench/policy_mutants.py --out results/mutants.md

agent: desk      ## the real agent, K runs per skill (needs OpenClaw + a model; see .env.example)
	$(PY) bench/agent_runs.py --arms hardened,naive --k 5 --out results/agent

tools:           ## T01-T04: what the agent can call outside the sandbox
	$(PY) bench/tools_check.py --out results/tools

results: battery mutants agent tools  ## everything above, in order

clean:
	rm -rf runs __pycache__ */__pycache__
