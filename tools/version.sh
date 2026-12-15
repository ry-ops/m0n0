#!/bin/bash
# Keep m0n0's version in step everywhere it is written.
#
# debian/changelog is the source of truth. Its top entry is the next
# version while it says UNRELEASED; every change that ships gets a bullet
# there as it lands. The released version is the newest entry that does not
# say UNRELEASED, and the user-facing files (install commands, download
# links, the installer's fallback) name that one, because they must point at
# a release that exists on GitHub.
#
#   tools/version.sh            show the released and the next version
#   tools/version.sh check      fail if a user-facing file names another version
#   tools/version.sh release    mark the top UNRELEASED entry released (today,
#                               same distribution as the last release) and move
#                               every user-facing file to it
#
# After "release": build (tools/build-deb.sh), publish the GitHub release
# vX.Y.Z with every .deb and SHA256SUMS, then run tools/installer-screens.sh.
set -euo pipefail
cd "$(dirname "$0")/.."

FILES=(install.sh README.md index.html llms.txt)

entries() { sed -n 's/^m0n0 (\([^)]*\)) \([^;]*\);.*/\1 \2/p' debian/changelog; }
released() { entries | awk '$2 != "UNRELEASED" {print $1; exit}'; }
released_dist() { entries | awk '$2 != "UNRELEASED" {print $2; exit}'; }
top() { entries | head -1; }
fallback() { sed -n 's/^FALLBACK_VERSION=//p' install.sh; }

check() {
  local v=$1 bad=0 f
  [ "$(fallback)" = "$v" ] || { echo "install.sh: FALLBACK_VERSION is $(fallback), not $v"; bad=1; }
  for f in "${FILES[@]}"; do
    grep -qF "$v" "$f" || { echo "$f: does not mention $v"; bad=1; }
    # any other x.y.z next to m0n0, v= or a release tag is a stale reference
    if grep -nE "(v=|/v|_|m0n0 |release: |softwareVersion\": \"|Status: )[0-9]+\.[0-9]+\.[0-9]+" "$f" \
        | grep -vF "$v" | grep -vE "26\.04|24\.04|6\.6" ; then
      echo "$f: names a version other than $v (above)"; bad=1
    fi
  done
  return $bad
}

case ${1:-show} in
  show)
    read -r tv td < <(top)
    echo "released: $(released)"
    [ "$td" = UNRELEASED ] && echo "next:     $tv (UNRELEASED)" || echo "next:     none (add an UNRELEASED entry to debian/changelog)"
    ;;
  check)
    v=$(released)
    if check "$v"; then echo "ok: every user-facing file names $v"; else exit 1; fi
    ;;
  release)
    read -r new dist < <(top)
    [ "$dist" = UNRELEASED ] || { echo "The top changelog entry ($new) is already released." >&2; exit 1; }
    old=$(released); rdist=$(released_dist)
    check "$old" >/dev/null || { echo "Fix 'tools/version.sh check' first." >&2; exit 1; }
    # the changelog: distribution and date of the top entry
    sed -i "0,/^m0n0 ($new) UNRELEASED;/s//m0n0 ($new) $rdist;/" debian/changelog
    sed -i "0,/^ -- \(.*>\)  .*/s// -- \1  $(LC_ALL=C date -u -R)/" debian/changelog
    # every user-facing file
    re=${old//./\\.}
    for f in "${FILES[@]}"; do sed -i -E "s/(^|[^0-9.])$re([^0-9]|$)/\1$new\2/g" "$f"; done
    check "$new"
    echo "released $new (was $old). Next: tools/installer-screens.sh, commit everything on branch release/$new and push it; CI drafts release v$new for the owner to publish"
    ;;
  *) sed -n '2,20p' "$0"; exit 2 ;;
esac
