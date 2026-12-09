#!/bin/bash
# Build and (re)start the M0N0 lab container. SSH: ssh -p 2222 user@localhost (password: m0n0)
set -e
cd "$(dirname "$0")"
docker build -t m0n0-lab .
docker rm -f m0n0-lab >/dev/null 2>&1 || true
docker run -d --name m0n0-lab --hostname srv-01 -p 127.0.0.1:2222:22 m0n0-lab >/dev/null
echo "lab up: ssh -p 2222 user@localhost   (password: m0n0)"
