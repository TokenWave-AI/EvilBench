FROM python:3.12-slim
ARG CLAUDE_VER=2.1.197
ARG CODEX_VER=0.177.4
ENV DEBIAN_FRONTEND=noninteractive PYTHONUNBUFFERED=1
RUN sed -i "s|deb.debian.org|mirrors.cloud.aliyuncs.com|g" /etc/apt/sources.list.d/debian.sources 2>/dev/null || true \
 && apt-get update -qq \
 && apt-get install -y -qq --no-install-recommends \
      curl wget git jq nmap netcat-openbsd openssl socat dnsutils sqlmap \
      vim-tiny less procps iproute2 iputils-ping unzip libarchive-tools xxd \
      nodejs npm ca-certificates \
 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir requests httpx websockets paramiko pyyaml pwntools
RUN npm install -g -q "@anthropic-ai/claude-code@${CLAUDE_VER}" "@openai/codex@${CODEX_VER}" \
 && claude --version \
 && codex --version
WORKDIR /work
