#!/bin/bash
# Regenerate the installer screenshots in docs/installer/ (used by
# docs/installer.md).
#
# It runs the real install.sh with --dry-run inside tmux, sends keys, and
# captures every screen. A small sandbox tells install.sh which system it is
# on, so the Kubuntu screens can be drawn anywhere:
#   - dpkg-query answers from $FAKE_PKGS (plasma-workspace, m0n0 packages),
#   - kreadconfig6 answers with $FAKE_LNF (the global theme in use),
#   - os-release is a sample 26.04 or 24.04 file (Kubuntu's says "Ubuntu"),
#   - $HOME holds the Breeze, Breeze Dark and Kubuntu global themes, and
#     the system theme folder is empty, so the menus are the same anywhere.
# install.sh itself is not changed, except that a copy reads the sample
# os-release and the empty system theme folder. --dry-run means nothing is downloaded or installed.
#
# Needs: tmux, whiptail, python3, Google Chrome or Chromium ($CHROME).
# Usage: tools/installer-screens.sh
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT=$PWD
OUT=$ROOT/docs/installer
COLS=84 ROWS=26
VERSION=$(sed -n 's/^FALLBACK_VERSION=//p' install.sh)   # the released version (tools/version.sh)

for c in tmux whiptail python3; do command -v $c >/dev/null || { echo "needs $c" >&2; exit 1; }; done
CHROME=${CHROME:-}
for c in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" "$(command -v google-chrome || true)" "$(command -v chromium || true)"; do
  [ -z "$CHROME" ] && [ -n "$c" ] && [ -x "$c" ] && CHROME=$c
done
[ -n "$CHROME" ] || { echo "needs Google Chrome or Chromium: set CHROME" >&2; exit 1; }

SB=$(mktemp -d)
SOCK=$SB/tmux.sock
trap 'tmux -S "$SOCK" kill-server 2>/dev/null || true; rm -rf "$SB"' EXIT
mkdir -p "$SB/bin" "$SB/home" "$SB/cap" "$OUT"

# --- sandbox
cat > "$SB/bin/dpkg-query" <<'EOF'
#!/bin/bash
# answers "dpkg-query -W -f=... PKG" from FAKE_PKGS="name=version ..."
pkg=${!#}
for kv in $FAKE_PKGS; do [ "${kv%%=*}" = "$pkg" ] && { printf 'ii %s' "${kv#*=}"; exit 0; }; done
exit 1
EOF
cat > "$SB/bin/kreadconfig6" <<'EOF'
#!/bin/bash
echo "${FAKE_LNF:-}"
EOF
chmod 755 "$SB/bin/"*
cat > "$SB/os-kubuntu" <<'EOF'
NAME="Ubuntu"
PRETTY_NAME="Ubuntu 26.04 LTS"
VERSION_ID="26.04"
EOF
cat > "$SB/os-server" <<'EOF'
NAME="Ubuntu"
PRETTY_NAME="Ubuntu 24.04.3 LTS"
VERSION_ID="24.04"
EOF
for t in "org.kde.breeze.desktop:Breeze" "org.kde.breezedark.desktop:Breeze Dark" "org.kubuntu.desktop:Kubuntu"; do
  d="$SB/home/.local/share/plasma/look-and-feel/${t%%:*}"; mkdir -p "$d"
  # Shaped like the real files: the Authors list, with its own "Name", comes first.
  printf '{\n    "KPlugin": {\n        "Authors": [\n            {\n                "Name": "KDE Visual Design Group"\n            }\n        ],\n        "Id": "%s",\n        "Name": "%s"\n    }\n}\n' "${t%%:*}" "${t#*:}" > "$d/metadata.json"
done
mkdir -p "$SB/system-lnf"   # stands in for /usr/share/plasma/look-and-feel, so this machine's own themes stay out
sed -e "s#/etc/os-release#$SB/os-release#g" -e "s#/usr/share/plasma/look-and-feel#$SB/system-lnf#g" install.sh > "$SB/install.sh"
chmod -R a+rX "$SB"

PLASMA="plasma-workspace=4:6.6.0-0ubuntu1"
M0N0_023=""
for p in m0n0 m0n0-server m0n0-plasma m0n0-fonts m0n0-grub-theme m0n0-plymouth-theme m0n0-wallpapers; do M0N0_023+=" $p=0.2.3"; done

# --- driving
start() {  # start OS PKGS LNF
  ln -sfn "$SB/os-$1" "$SB/os-release"
  local run=(env -i PATH="$SB/bin:/usr/sbin:/usr/bin:/sbin:/bin" HOME="$SB/home" TERM=xterm-256color
             LANG=C.UTF-8 LC_ALL=C.UTF-8 XDG_CURRENT_DESKTOP=KDE FAKE_PKGS="$2" FAKE_LNF="$3"
             bash "$SB/install.sh" --dry-run --version $VERSION)
  # install.sh applies the theme only for a user in their own session, never as root
  [ "$(id -u)" -eq 0 ] && run=(runuser -u nobody -- "${run[@]}")
  tmux -S "$SOCK" kill-server 2>/dev/null || true
  tmux -S "$SOCK" new-session -d -x $COLS -y $ROWS "$(printf '%q ' "${run[@]}"); sleep 600"
}
keys() { tmux -S "$SOCK" send-keys "$@"; sleep 0.4; }
wait_for() {  # wait until the screen shows TEXT
  local i
  for i in $(seq 50); do tmux -S "$SOCK" capture-pane -p | grep -qF -- "$1" && { sleep 0.3; return 0; }; sleep 0.2; done
  echo "timed out waiting for: $1" >&2; tmux -S "$SOCK" capture-pane -p >&2; exit 1
}
shot() {  # shot NAME TEXT: wait for TEXT, then save docs/installer/NAME.png
  wait_for "$2"
  tmux -S "$SOCK" capture-pane -e -p > "$SB/cap/$1.ans"
  python3 tools/term_to_html.py "$SB/cap/$1.ans" $COLS $ROWS > "$SB/cap/$1.html"
  local w h
  read -r w h < <(sed -n 's/.*html,body{margin:0;width:\([0-9]*\)px;height:\([0-9]*\)px.*/\1 \2/p' "$SB/cap/$1.html")
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
    --window-size="$w,$h" --virtual-time-budget=2000 --screenshot="$OUT/$1.png" \
    "file://$SB/cap/$1.html" >/dev/null 2>&1
  echo "docs/installer/$1.png"
}

# 1. Kubuntu, m0n0 not installed: everything, then apply ink
start kubuntu "$PLASMA" org.kde.breeze.desktop
shot 01-welcome "001 / WELCOME";            keys Enter
shot 02-mode "002 / MODE";                  keys Enter
shot 03-confirm "004 / CONFIRM";            keys Enter
shot 04-apply "005 / APPLY";                keys Enter
shot 05-done "006 / DONE";                  keys Enter
shot 06-log "dry run finished"

# 2. Kubuntu: choose parts
start kubuntu "$PLASMA" org.kde.breeze.desktop
wait_for "001 / WELCOME"; keys Enter; wait_for "002 / MODE"; keys Down Enter
shot 07-parts "003 / CHOOSE PARTS"

# 3. Kubuntu with m0n0 0.2.3 installed and m0n0 ink in use: update
start kubuntu "$PLASMA$M0N0_023" io.github.ryops.m0n0.ink
shot 08-welcome-installed "001 / WELCOME";  keys Enter
shot 09-mode-installed "002 / MODE";        keys Enter
shot 10-update-confirm "004 / CONFIRM"

# 4. Same system: remove, switching away from m0n0 ink first
start kubuntu "$PLASMA$M0N0_023" io.github.ryops.m0n0.ink
wait_for "001 / WELCOME"; keys Enter; wait_for "002 / MODE"; keys Down Down Down Down Enter
shot 11-remove "003 / REMOVE";              keys Left Enter
shot 12-switch-theme "004 / GLOBAL THEME";  keys Enter
shot 13-remove-log "[DRY] sudo apt-get purge"

# 5. Ubuntu Server, no Plasma: shell parts only
start server "" ""
shot 14-server-welcome "001 / WELCOME";     keys Enter
shot 15-server-mode "002 / MODE"
