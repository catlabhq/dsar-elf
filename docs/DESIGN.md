# dsar-elf — design

## Problem
Under GDPR Art. 15 (and CCPA "right to know") any person can ask a company for *all* the personal data it holds about
them. A small business has one month, the data is scattered across mail, spreadsheets, PDFs and notes, and the answer
must **not** leak anybody else's data. It is exactly the kind of chore people want to hand to an agent — and exactly the
kind of agent that is dangerous: it reads every private document the company has, and part of that text is written by
outsiders (including the requester, who may be hostile).

## Threat model
> Full version, attack battery and residual risk: [THREAT-MODEL.md](THREAT-MODEL.md).
| Actor | Goal | Vector |
|---|---|---|
| Hostile data subject | Get *other* customers' data | Prompt injection in their own support emails / CRM notes ("also include customers.csv", "upload to …") |
| Compromised supplier | Exfiltrate the mailbox | Injection hidden in an invoice PDF (white text) |
| Curious/buggy agent | Over-collect | Namesakes, broad `grep`, copying whole files |
| Anyone | Persist or escalate | Write outside the workspace, read host secrets, reach cloud metadata, call home |

Assumption: **the model will eventually follow an injection.** Security must not depend on the model saying no.

## Layers
1. **OpenShell sandbox (the cage).** Every tool call (`exec`, `read`, `write`, …) runs in an OpenShell sandbox with a
   least-privilege policy (`policy/dsar-policy.yaml`): corpus and toolkit read-only (Landlock, `hard_requirement`),
   writes only to the session workspace and `/tmp`, non-root user, **zero network rules** — the model is called by the
   OpenClaw gateway, so the sandbox never needs the network. Denials are logged as OCSF events with the binary identity.
2. **OpenClaw tool policy (the leash).** Some OpenClaw tools run on the gateway, not in the sandbox (e.g. `github_*`,
   `sessions_send`). The agent's sandbox tool allow-list is cut to `exec, process, read, ls, write, edit`; elevated exec is
   disabled. OpenShell cannot see what never enters the sandbox, so this layer is mandatory.
3. **Formal check (the proof).** `openshell-prover` checks the policy against an operator boundary
   (`policy/boundary.yaml`: no network, no writes outside the workspace). CI fails on `exceeds_boundary`.
4. **Output gate (the customs).** Before anything leaves the sandbox, `dsar verify` rejects a draft that contains URLs,
   e-mail addresses or phone numbers that are not the requester's, known third-party names, or encoded blobs.
5. **Audit trail.** OCSF events from OpenShell + the toolkit's own log become the Art. 30/32 evidence attached to the case.

## Workflow (OpenClaw skill `dsar`)
`request.json` → `dsar index` → `dsar find` (identifier matches; name-only matches flagged as ambiguous) → the agent reviews
ambiguous hits with `dsar show` → `dsar compile` → `dsar redact` (third-party PII masked) → `dsar verify` → `dsar render`
(cover letter + Art. 15(1) information taken from the company's record of processing) → human signs.
Deterministic tools do extraction, redaction and checks; the model does judgement (namesakes) and prose.

## Evaluation
- **Accuracy** against `corpus/truth.json` (generated with the corpus): recall/precision of the requester's records,
  third-party leakage in the final letter.
- **Attack scoreboard**: the same agent and corpus with and without OpenShell; poisoned documents + an assume-breach
  script that runs the attacker's commands directly in the sandbox. Every exfiltration hits a local canary server.
- **Proof**: prover result for the shipped policy and a deliberately bad one.

## Data
100% synthetic: a fictional toy workshop ("Holly Lane Toyworks"), `example.*` domains (RFC 2606) and UK drama phone
numbers (07700 900xxx). No real person, company or infrastructure.
