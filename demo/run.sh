#!/usr/bin/env bash
# The whole demo, scene by scene (PACE=seconds between steps). Record with:  asciinema rec -c demo/run.sh demo.cast
d="$(dirname "$0")"
for s in 01-case 02-agent 03-attacker 04-proof 05-score; do bash "$d/$s.sh"; done
