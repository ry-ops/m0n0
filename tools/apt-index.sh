#!/bin/bash
# Make dist/ an apt repository: write Packages, Packages.gz and Release next
# to the .deb files, sign Release with the m0n0 key (InRelease, Release.gpg),
# and write SHA256SUMS for every file. Upload all of dist/ as the GitHub
# release; m0n0-archive-keyring points apt at
#   https://github.com/ry-ops/m0n0/releases/latest/download/
# so users get it with "apt update && apt upgrade".
#
#   M0N0_SIGNING_KEY=<fingerprint> tools/apt-index.sh
#
# Run after tools/build-deb.sh. Needs Docker (for apt-ftparchive) and gpg
# with the private half of debian/extra/apt/m0n0-archive-keyring.asc. The
# signature is checked against that file before anything is written.
set -euo pipefail
cd "$(dirname "$0")/.."
key=${M0N0_SIGNING_KEY:?set M0N0_SIGNING_KEY to the fingerprint of the m0n0 signing key}
pub=$PWD/debian/extra/apt/m0n0-archive-keyring.asc
[ -s "$pub" ] || { echo "missing $pub" >&2; exit 1; }
cd dist
ls ./*.deb >/dev/null 2>&1 || { echo "no .deb files in dist/: run tools/build-deb.sh" >&2; exit 1; }
# only one version per package: the release is the whole repository
dupes=$(ls ./*.deb | sed 's|^\./||; s|_.*||' | sort | uniq -d)
[ -z "$dupes" ] || { echo "dist/ holds more than one version of: $dupes" >&2; exit 1; }

rm -f Packages Packages.gz Release InRelease Release.gpg SHA256SUMS
docker run --rm -v "$PWD":/repo -w /repo ubuntu:24.04 bash -c '
  set -e
  apt-get update -qq && apt-get install -y -qq --no-install-recommends apt-utils >/dev/null
  apt-ftparchive packages . > Packages
  gzip -9nk Packages
  apt-ftparchive \
    -o APT::FTPArchive::Release::Origin=m0n0 \
    -o APT::FTPArchive::Release::Label=m0n0 \
    -o APT::FTPArchive::Release::Description="m0n0, a monochrome skin for Kubuntu" \
    release . > /tmp/Release
  mv /tmp/Release Release
  chown '"$(id -u):$(id -g)"' Packages Packages.gz Release
'

gpg --batch --yes --local-user "$key" --clearsign -o InRelease Release
gpg --batch --yes --local-user "$key" --armor --detach-sign -o Release.gpg Release

# the signature must verify with the key users get, or apt would refuse it
tmpk=$(mktemp -d); trap 'rm -rf "$tmpk"' EXIT
gpg --batch --dearmor < "$pub" > "$tmpk/k.gpg"
gpgv --keyring "$tmpk/k.gpg" InRelease 2>/dev/null \
  || { echo "InRelease is not signed by the key in $pub" >&2; rm -f InRelease Release.gpg; exit 1; }

if command -v sha256sum >/dev/null; then sum=(sha256sum); else sum=(shasum -a 256); fi
"${sum[@]}" ./*.deb Packages Packages.gz Release Release.gpg InRelease | sed 's|  \./|  |' > SHA256SUMS
echo "signed: $(grep -c '^Package:' Packages) packages"
cat SHA256SUMS
