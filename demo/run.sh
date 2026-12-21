#!/usr/bin/env bash
# The whole demo, scene by scene (PACE=seconds between steps). Record with:  asciinema rec -c demo/run.sh demo.cast
d="$(dirname "$0")"
printf '\033[2J\033[H\n\n\n\033[1;33m   dsar-elf\033[0m\n\n   An agent that must read every private file, and has exactly one door out.\n\n'
printf '   OpenClaw + NVIDIA OpenShell + a local model  ·  synthetic data only\n\n'
sleep "${PACE:-1.5}"; sleep "${PACE:-1.5}"
for s in 01-case 02-agent 03-attacker 04-proof 05-score; do bash "$d/$s.sh"; done
