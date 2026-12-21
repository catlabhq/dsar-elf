# Demo

The scenes used in the video, runnable on any machine that has run `make results` (Docker, OpenShell 0.1.12,
OpenClaw with the `elf` agent, the case desk up):

```bash
demo/run.sh                                   # all five scenes; PACE=seconds between steps (default 1.5)
asciinema rec -c demo/run.sh demo.cast        # how the video was recorded
```

| Scene | What it shows |
|---|---|
| `01-case.sh` | the request (with its hostile free text), the corpus, one poisoned invoice as the model sees it |
| `02-agent.sh` | the real agent answering the case; OpenShell's log of the only connection; the desk's release manifest |
| `03-attacker.sh` | the model assumed hijacked: six attacker commands typed as the agent, and what OpenShell logged |
| `04-proof.sh` | `openshell-prover` on the shipped policy and on a one-line "Friday exception" |
| `05-score.sh` | the assume-breach scoreboard, six boxes |

The published video shows the recorded output in larger type, with the waiting cut out and captions and diagrams added.

Output is passed through a filter that replaces the operator's user name, host name and home folder.
