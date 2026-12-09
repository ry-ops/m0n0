#!/bin/bash
# Build the m0n0-server .deb, then (re)start the lab container with it installed.
# SSH: ssh -p 2222 user@localhost (password: m0n0)
# Failure demo: docker exec m0n0-lab sh -c 'mkdir -p /run/m0n0 && touch /run/m0n0/demo-fail'
set -euo pipefail
cd "$(dirname "$0")/.."
./tools/build-deb.sh >/dev/null
cp "$(ls -1 dist/m0n0-server_*_all.deb | tail -1)" lab/m0n0-server.deb
docker build -q -t m0n0-lab lab >/dev/null
docker rm -f m0n0-lab >/dev/null 2>&1 || true
docker run -d --name m0n0-lab --hostname srv-01 -p 127.0.0.1:2222:22 m0n0-lab >/dev/null
echo "lab up: ssh -p 2222 user@localhost   (password: m0n0)"
