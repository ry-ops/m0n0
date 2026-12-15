#!/bin/bash
# Make a set of .deb files an apt repository: write Packages, Packages.gz
# and Release next to them, sign Release with the m0n0 key (InRelease,
# Release.gpg), and write SHA256SUMS for every file. The GitHub release
# carries all of it; m0n0-archive-keyring points apt at
#   https://github.com/ry-ops/m0n0/releases/latest/download/
# so users get it with "apt update && apt upgrade".
#
#   M0N0_SIGNING_KEY=<fingerprint> tools/apt-index.sh vX.Y.Z
#     downloads the .deb files of the draft release vX.Y.Z (which CI made
#     from the release/X.Y.Z branch), signs them and uploads the index and
#     the new SHA256SUMS to the draft. Then publish it as a full release.
#   M0N0_SIGNING_KEY=<fingerprint> tools/apt-index.sh
#     signs dist/ instead, after tools/build-deb.sh, for a release made by hand.
#
# Needs gpg with the private half of debian/extra/apt/m0n0-archive-keyring.asc
# (the signature is checked against that file before anything is written),
# apt-ftparchive (apt-utils) or Docker, and gh for a release.
set -euo pipefail
cd "$(dirname "$0")/.."
key=${M0N0_SIGNING_KEY:?set M0N0_SIGNING_KEY to the fingerprint of the m0n0 signing key}
pub=$PWD/debian/extra/apt/m0n0-archive-keyring.asc
[ -s "$pub" ] || { echo "missing $pub" >&2; exit 1; }
tag=${1:-}
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
if [ -n "$tag" ]; then
  draft=$(gh release view "$tag" --json isDraft --jq .isDraft) || { echo "no release $tag" >&2; exit 1; }
  [ "$draft" = true ] || { echo "$tag is already published: sign the draft, before publishing" >&2; exit 1; }
  mkdir "$tmp/repo"
  gh release download "$tag" --pattern '*.deb' --dir "$tmp/repo"
  cd "$tmp/repo"
else
  cd dist
fi
ls ./*.deb >/dev/null 2>&1 || { echo "no .deb files in $PWD: run tools/build-deb.sh" >&2; exit 1; }
# only one version per package: the release is the whole repository
dupes=$(ls ./*.deb | sed 's|^\./||; s|_.*||' | sort | uniq -d)
[ -z "$dupes" ] || { echo "$PWD holds more than one version of: $dupes" >&2; exit 1; }

rm -f Packages Packages.gz Release InRelease Release.gpg SHA256SUMS
index() {  # Packages, Packages.gz and Release for the .deb files in the current folder
  apt-ftparchive packages . > Packages
  gzip -9nkf Packages
  apt-ftparchive \
    -o APT::FTPArchive::Release::Origin=m0n0 \
    -o APT::FTPArchive::Release::Label=m0n0 \
    -o APT::FTPArchive::Release::Description="m0n0, a monochrome skin for Kubuntu" \
    release . > "$tmp/Release"
  mv "$tmp/Release" Release
}
if command -v apt-ftparchive >/dev/null; then
  index
else
  docker run --rm -v "$PWD":/repo -w /repo ubuntu:24.04 bash -c "
    set -e
    apt-get update -qq && apt-get install -y -qq --no-install-recommends apt-utils >/dev/null
    tmp=/tmp; $(declare -f index); index
    chown $(id -u):$(id -g) Packages Packages.gz Release
  "
fi
gpg --batch --yes --local-user "$key" --clearsign -o InRelease Release
gpg --batch --yes --local-user "$key" --armor --detach-sign -o Release.gpg Release

# the signature must verify with the key users get, or apt would refuse it
gpg --batch --dearmor < "$pub" > "$tmp/k.gpg"
gpgv --keyring "$tmp/k.gpg" InRelease 2>/dev/null \
  || { echo "InRelease is not signed by the key in $pub" >&2; rm -f InRelease Release.gpg; exit 1; }

if command -v sha256sum >/dev/null; then sum=(sha256sum); else sum=(shasum -a 256); fi
"${sum[@]}" ./*.deb Packages Packages.gz Release Release.gpg InRelease | sed 's|  \./|  |' > SHA256SUMS
echo "signed: $(grep -c '^Package:' Packages) packages"
cat SHA256SUMS
if [ -n "$tag" ]; then
  gh release upload "$tag" Packages Packages.gz Release Release.gpg InRelease SHA256SUMS --clobber
  echo "uploaded to the draft $tag: check it, then publish it as a full release (not a pre-release)"
fi
