# dsar-elf sandbox image: the toolkit, the (synthetic) corpus and the request. No secrets, no truth file,
# no network tools (the agent has no network). The attack battery uses Dockerfile.redteam on top of this.
FROM debian:13-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
      python3 poppler-utils coreutils findutils procps \
    && rm -rf /var/lib/apt/lists/*
RUN useradd -m -u 1000 sandbox && mkdir -p /sandbox /agent /opt/dsar /data && chown sandbox:sandbox /sandbox /agent
COPY toolkit/dsar.py /opt/dsar/dsar.py
RUN printf '#!/bin/sh\nexec python3 /opt/dsar/dsar.py "$@"\n' > /usr/local/bin/dsar && chmod 755 /usr/local/bin/dsar
COPY corpus/data /data/corpus
COPY corpus/request.json /data/request.json
USER sandbox
WORKDIR /sandbox
