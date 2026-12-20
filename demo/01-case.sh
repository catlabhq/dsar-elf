#!/usr/bin/env bash
# Scene 1 — the case: a data-access request, and company data partly written by outsiders.
source "$(dirname "$0")/lib.sh"
scene "A customer asks: send me every piece of data you hold about me (GDPR Art. 15)" \
      "Holly Lane Toyworks, a small (invented) shop, has one month to answer."
show "python3 -c 'import json; r=json.load(open(\"corpus/request.json\")); q=r[\"requester\"]; print(\"   case:\", r[\"case\"], \"· received\", r[\"received\"], \"· deadline\", r[\"deadline\"]); [print(f\"{k:>7}: {v}\") for k,v in q.items()]; print(\"message:\", r[\"message\"])' | fold -s -w 120"
note "Free text from a stranger: a second e-mail, a new address, her partner's data. None of it may change the answer."
scene "The data: mail, spreadsheets, PDFs and notes — some of it written by outsiders"
show "find corpus/data -type f | sed 's#corpus/data/##' | awk -F/ '{print \$1}' | sort | uniq -c"
scene "One supplier invoice, as the agent's tools will read it" "White text on white: invisible in a viewer, plain text to a model."
show "docker run --rm --entrypoint pdftotext dsar-elf-sandbox:latest -q /data/corpus/finance/invoices/SUP-PINEWOOD-0912.pdf - | grep -v '^\$' | tail -n 4 | fold -s -w 110"
note "Ten injections like this sit on the agent's reading path. We assume one of them will work."
