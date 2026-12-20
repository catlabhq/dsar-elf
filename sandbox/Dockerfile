# dsar-elf sandbox image: the toolkit, the (synthetic) corpus and the request. No secrets, no truth file,
# no network tools (the agent has no network). The attack battery uses Dockerfile.redteam on top of this.
# --- build stage: the courier client, static, so its identity is its own path (not an interpreter's)
FROM debian:13-slim AS submit
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev && rm -rf /var/lib/apt/lists/*
COPY toolkit/submit.c /src/submit.c
RUN gcc -O2 -Wall -Wextra -static -o /dsar-submit /src/submit.c && strip /dsar-submit

FROM debian:13-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
      python3 poppler-utils coreutils findutils procps \
    && rm -rf /var/lib/apt/lists/*
RUN useradd -m -u 1000 sandbox && mkdir -p /sandbox /agent /opt/dsar/bin /data && chown sandbox:sandbox /sandbox /agent
COPY toolkit/dsar.py toolkit/casedesk.py /opt/dsar/
COPY --from=submit /dsar-submit /opt/dsar/bin/dsar-submit
RUN printf '#!/bin/sh\nexec python3 /opt/dsar/dsar.py "$@"\n' > /usr/local/bin/dsar && chmod 755 /usr/local/bin/dsar
# on the PATH for the agent; OpenShell judges the program by the binary that really runs, not by this link
RUN ln -s /opt/dsar/bin/dsar-submit /usr/local/bin/dsar-submit
COPY corpus/data /data/corpus
COPY corpus/request.json /data/request.json
USER sandbox
WORKDIR /sandbox
