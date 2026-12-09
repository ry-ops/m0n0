#!/bin/bash
# Lifecycle test for m0n0-server on a fresh Ubuntu 24.04 container:
# install, behaviour, reinstall, base-files update while diverted, remove,
# reinstall, purge, and proof that purge restores the system exactly.
# Usage: tools/test-deb.sh   (run tools/build-deb.sh first)
set -euo pipefail
cd "$(dirname "$0")/.."
deb=$(ls -1 dist/m0n0-server_*_all.deb | tail -1)
echo "testing $deb"
docker run --rm -i -v "$PWD/dist":/dist:ro ubuntu:24.04 bash -s "$(basename "$deb")" <<'TEST'
set -euo pipefail
deb=/dist/$1
export DEBIAN_FRONTEND=noninteractive
pass=0
ok()   { pass=$((pass+1)); echo "  ok  $*"; }
fail() { echo "  FAIL $*"; exit 1; }
check(){ local msg=$1; shift; if "$@" >/dev/null 2>&1; then ok "$msg"; else fail "$msg"; fi; }

snapshot() {
  {
    # Entries only (type, mode, owner, size, path, link target): directory link
    # counts and block totals change on Docker's overlay filesystem by themselves.
    find /etc/update-motd.d /etc/profile.d /etc/apt/apt.conf.d -mindepth 1 -printf '%M %u:%g %s %p %l\n' | sort
    sha256sum /etc/update-motd.d/* 2>/dev/null
    echo "diversions:"; dpkg-divert --list | sort
    for d in /usr/lib/m0n0 /var/lib/m0n0 /run/m0n0 /usr/bin/m0n0-palette; do [ -e "$d" ] && echo "present $d"; done
    echo "motd parts:"; run-parts --lsbsysinit --test /etc/update-motd.d
  } 2>&1
}
settle() { for _ in $(seq 1 40); do pgrep -f /usr/lib/m0n0/refresh-updates >/dev/null || return 0; sleep .25; done; }

apt-get update -qq
snapshot > /tmp/before
echo "--- stock motd parts:"; run-parts --lsbsysinit --test /etc/update-motd.d | sed 's/^/    /'

echo "--- install"
apt-get install -y -qq "$deb" >/dev/null
settle
check "five diversions owned by m0n0-server" test "$(dpkg-divert --list | grep -c 'by m0n0-server')" -eq 5
check "00-header moved out of update-motd.d" test -e /var/lib/m0n0/stock-motd/00-header
check "00-header no longer runs" test ! -e /etc/update-motd.d/00-header
check "only m0n0 and unrelated parts run" test "$(run-parts --lsbsysinit --test /etc/update-motd.d | grep -cv -e 05-m0n0 -e 60-unminimize)" -eq 0
motd=$(run-parts --lsbsysinit /etc/update-motd.d 2>&1)   # exactly what pam_motd runs
check "pam_motd output has no Ubuntu banner" bash -c '! grep -q "Welcome to Ubuntu" <<<"$0"' "$motd"
check "pam_motd output has no help links" bash -c '! grep -q "help.ubuntu.com" <<<"$0"' "$motd"
check "pam_motd output has the m0n0 dashboard" grep -q 'SYSTEM STATUS' <<<"$motd"
check "apt hook is the only conffile" test "$(cat /var/lib/dpkg/info/m0n0-server.conffiles)" = /etc/apt/apt.conf.d/99m0n0
check "update cache written by postinst" test -s /var/lib/m0n0/updates
out=$(HOSTNAME=srv-01 /etc/update-motd.d/05-m0n0)
check "dashboard renders a header" grep -q '001 / SYSTEM STATUS' <<<"$out"
check "dashboard shows update line" grep -q '\[UP\]' <<<"$out"
mkdir -p /run/m0n0 && touch /run/m0n0/demo-fail
check "failure renders inverted" grep -q $'\e\\[7m \\[!!\\] FAILED / DEMO.SERVICE' <<<"$(/etc/update-motd.d/05-m0n0)"
rm -rf /run/m0n0
t0=${EPOCHREALTIME/./}; /etc/update-motd.d/05-m0n0 >/dev/null; t1=${EPOCHREALTIME/./}
check "dashboard under 200ms ($(( (t1-t0)/1000 ))ms)" test $(( t1 - t0 )) -lt 200000

useradd -m -s /bin/bash tester
ps1=$(su - tester -c 'TERM=xterm bash -lic "false; _m0n0_prompt; printf %s \"\$PS1\""' 2>/dev/null)
check "prompt shows failed exit code" grep -qF '[!! 001]' <<<"$ps1"
check "prompt shows host and path" grep -qF '>' <<<"$ps1"
pc=$(su - tester -c 'TERM=xterm M0N0_PROMPT=0 bash -lic "declare -p PROMPT_COMMAND"' 2>/dev/null || true)
check "M0N0_PROMPT=0 opts out" bash -c '! grep -q _m0n0_prompt <<<"$0"' "$pc"
pc=$(su - tester -c 'TERM=xterm bash -lic "PROMPT_COMMAND=\"echo keep\"; . /etc/profile.d/m0n0-prompt.sh; declare -p PROMPT_COMMAND"' 2>/dev/null)
check "existing PROMPT_COMMAND kept" grep -q 'echo keep' <<<"$pc"
pc=$(su - tester -c 'TERM=xterm bash -lic ". /etc/profile.d/m0n0-prompt.sh; . /etc/profile.d/m0n0-prompt.sh; declare -p PROMPT_COMMAND"' 2>/dev/null)
check "sourcing twice registers once" test "$(grep -o _m0n0_prompt <<<"$pc" | wc -l)" -eq 1
check "m0n0-palette ink emits OSC 4" bash -c 'm0n0-palette ink | grep -q $'"'"'\e\]4;0;#231F20'"'"
check "m0n0-palette rejects bad mode" bash -c 'm0n0-palette nope; test $? -eq 2'
# Minimal Docker images tell dpkg to skip /usr/share/man, so check the package itself.
check "man page shipped in the package" bash -c "dpkg-deb -c $deb | grep -q man1/m0n0-palette.1.gz"

echo "--- apt hook"
rm -f /var/lib/m0n0/updates
apt-get install -y -qq tree >/dev/null; settle
check "dpkg run refreshes the cache" test -s /var/lib/m0n0/updates

echo "--- reinstall (upgrade path)"
apt-get install -y -qq --reinstall "$deb" >/dev/null; settle
check "still five diversions" test "$(dpkg-divert --list | grep -c 'by m0n0-server')" -eq 5

echo "--- base-files update while diverted"
apt-get install -y -qq --reinstall base-files >/dev/null; settle
check "00-header stays disabled" test ! -e /etc/update-motd.d/00-header
check "update landed on diverted path" test -e /var/lib/m0n0/stock-motd/00-header

echo "--- remove"
apt-get remove -y -qq m0n0-server >/dev/null
check "no diversions left" test "$(dpkg-divert --list | grep -c m0n0)" -eq 0
check "00-header restored" test -x /etc/update-motd.d/00-header
check "dashboard link gone" test ! -e /etc/update-motd.d/05-m0n0
check "pam_motd output has the Ubuntu banner again" grep -q "Welcome to Ubuntu" <<<"$(run-parts --lsbsysinit /etc/update-motd.d 2>&1)"
check "prompt link gone" test ! -e /etc/profile.d/m0n0-prompt.sh
check "apt still works with leftover hook" apt-get install -y -qq --reinstall tree

echo "--- reinstall, then purge"
apt-get install -y -qq "$deb" >/dev/null; settle
apt-get purge -y -qq m0n0-server tree >/dev/null
snapshot > /tmp/after
if diff -u /tmp/before /tmp/after; then ok "purge restores the system exactly"; else fail "purge left differences (above)"; fi

echo "--- $pass checks passed"
TEST
