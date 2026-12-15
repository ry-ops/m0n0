#!/bin/bash
# Build m0n0's .deb packages in an Ubuntu 24.04 container. Output: dist/
set -euo pipefail
cd "$(dirname "$0")/.."
key=debian/extra/apt/m0n0-archive-keyring.asc
[ -s "$key" ] || { echo "$key is missing: m0n0-archive-keyring needs the public signing key (see ROADMAP.md)" >&2; exit 1; }
docker build -q -t m0n0-deb-builder -f tools/deb-builder.Dockerfile tools >/dev/null
mkdir -p dist
docker run --rm -v "$PWD":/src:ro -v "$PWD/dist":/out m0n0-deb-builder bash -c '
  set -euo pipefail
  cp -a /src /build/m0n0 && cd /build/m0n0
  dpkg-buildpackage -us -uc -b >/tmp/build.log 2>&1 || { cat /tmp/build.log; exit 1; }
  cd /build
  echo "--- lintian"
  lintian --tag-display-limit 0 --info *.deb || true
  cp *.deb /out/
  ls -1 *.deb
'
