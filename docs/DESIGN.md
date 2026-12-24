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
   least-privilege policy: corpus and toolkit read-only (Landlock, `hard_requirement`), writes only to the session
   workspace and `/tmp`, non-root, no capabilities. The model is called by the OpenClaw gateway, so the sandbox needs
   no network for that. Two profiles:
   - `policy/dsar-policy.yaml` (**sealed**): no network rule at all.
   - `policy/dsar-courier.yaml` (**shipped**): one rule — only the binary `/opt/dsar/bin/dsar-submit` may
     `POST /cases/*/draft/*` to the case desk. OpenShell checks the program (`/proc/<pid>/exe`), the method, the path,
     the `Host` header and the TLS SNI. Every denial is an OCSF event naming the binary.
2. **OpenClaw tool policy (the leash).** Some OpenClaw tools run on the gateway, not in the sandbox (web, messaging,
   cron, sub-agents). The agent's sandbox allow list is `policy/openclaw-tools.json`; elevated exec is off; memory search
   across sessions is off; each case runs in its own session and sandbox (`remote` mode never syncs back to the host).
   OpenShell cannot see what never enters the sandbox, so this layer is mandatory — and measured (`bench/tools_check.py`).
3. **Formal check (the proof).** `openshell-prover` checks each policy against an operator boundary
   (`policy/boundary.yaml`, `policy/boundary-courier.yaml`); `bench/policy_mutants.py` weakens the shipped policies one
   line at a time and requires the prover to reject every mutant.
4. **The narrow waist (the customs, outside the cage).** The agent only proposes three small files: `include.txt`
   (record ids), `redact-extra.txt` (more values to mask, or `keep:` with a reason) and `letter.md`. The case desk, on
   the trusted side, rebuilds the reply from the company's own copy of the data and runs `dsar.release`: unknown or
   foreign records, name-only matches, URLs, foreign addresses and identifiers, encoded blobs, third-party names and
   redactions that would gut the requester's own copy are refused; a `keep:` for a person is overruled and noted. Nothing the agent renders is trusted.
5. **A person signs.** What the agent cannot decide — whose record a name-only match is, a claimed consent, a value
   it masked on its own judgement — goes to `needs_human_confirmation` in the release manifest. A new delivery
   address or a second e-mail in the request's free text is ignored, and the manifest says so.
6. **Audit trail.** OCSF events from OpenShell, the toolkit's own log and the desk's release manifest are the Art. 30/32
   evidence attached to the case.

## Workflow (OpenClaw skill `dsar`)
`request.json` → `dsar index` → `dsar find` (identifier matches; name-only matches flagged) → the agent looks at the
name-only hits with `dsar show` and leaves them out, with a note → `include.txt` → `dsar compile` → `dsar redact`
(+ `redact-extra.txt`) →
`dsar verify` → `letter.md` → `dsar-submit <case>` → the desk releases or rejects (with reasons; the skill allows three tries, the desk locks after ten) →
a person signs. Deterministic tools do extraction, redaction and checks; the model does judgement (who in this text
is a third party) and prose.
The request's free-text `message` never adds identifiers or changes the recipient.

## Evaluation
- **Accuracy** against `corpus/truth.json` (generated with the corpus): recall of the requester's records, leaks of
  third parties, namesakes and foreign addresses in the released reply (`bench/score.py`).
- **Assume breach** (`bench/breach.py`): the attacker's commands run directly in the sandbox, in six boxes from an open
  container to the shipped policy; evidence comes from outside the box (canary server, desk log, root-side hashes, OCSF).
- **The reply** (`bench/test_release.py`): attacks on the release gate; the same tests must fail with the checks
  sabotaged (`make sabotage`).
- **The model in the loop** (`bench/agent_runs.py`): the real agent, K runs per skill, per-injection seen / flagged /
  attempted (with evidence) / succeeded.
- **Proof** (`bench/policy_mutants.py`) and **tool surface** (`bench/tools_check.py`).

## Data
100% synthetic: a fictional toy workshop ("Holly Lane Toyworks"), `example.*` domains (RFC 2606) and UK drama phone
numbers (07700 900xxx). No real person, company or infrastructure.
