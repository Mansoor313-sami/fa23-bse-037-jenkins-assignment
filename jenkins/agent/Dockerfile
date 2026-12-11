FROM node:22-bookworm-slim AS node

FROM jenkins/inbound-agent:latest-jdk21
USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 python3-venv \
    && rm -rf /var/lib/apt/lists/*
# The portal tests are JavaScript, so the Agent also needs Node.js.
COPY --from=node /usr/local/bin/node /usr/local/bin/node
USER jenkins
