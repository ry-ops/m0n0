#!/bin/bash
# m0n0 installer: all of m0n0, or only the parts you want, on Kubuntu
# (KDE Plasma 6) or Ubuntu Server. Packages come from the GitHub release
# and are checked against its SHA256SUMS before anything is installed.
#
# Run it as yourself, not with sudo: it asks for sudo only to install, and
# applying the desktop theme has to happen in your own Plasma session.
#
#   bash install.sh                 menus
#   bash install.sh --all           everything, no menus
#   bash install.sh --help          every option
set -euo pipefail

REPO=ry-ops/m0n0
FALLBACK_VERSION=0.2.8
LNF_INK=io.github.ryops.m0n0.ink
LNF_PAPER=io.github.ryops.m0n0.paper
SYNC=/usr/lib/m0n0/m0n0-plasma-sync

PARTS=(plasma grub plymouth wallpapers server)
declare -A PKG=([plasma]=m0n0-plasma [grub]=m0n0-grub-theme [plymouth]=m0n0-plymouth-theme
                [wallpapers]=m0n0-wallpapers [server]=m0n0-server)
declare -A NAME=([plasma]="Plasma theme" [grub]="Boot menu" [plymouth]="Boot splash"
                 [wallpapers]="Wallpapers" [server]="Shell")
declare -A WHAT=([plasma]="ink + paper, icons, cursors, sounds, SDDM login"
                 [grub]="GRUB, numbered entries"
                 [plymouth]="Plymouth, rebuilds the initramfs"
                 [wallpapers]="five SVGs and m0n0 motion"
                 [server]="login dashboard, bash prompt, m0n0-palette")
ALL_PKGS=(m0n0 m0n0-server m0n0-plasma m0n0-fonts m0n0-grub-theme m0n0-plymouth-theme m0n0-wallpapers m0n0-archive-keyring)
# the apt source and key that let "apt upgrade" update m0n0; first released in
KEYRING=m0n0-archive-keyring KEYRING_SINCE=0.3.0

usage() {
  cat <<'EOF'
m0n0 installer

Usage: bash install.sh [options]

With no options it shows menus. Options skip the menus:
  --all              install everything (Kubuntu / Plasma 6)
  --parts LIST       install some parts, comma-separated:
                     plasma, grub, plymouth, wallpapers, server
  --server           install the shell parts only (login dashboard, prompt)
  --update           update the m0n0 packages already installed
  --remove           remove m0n0 (purge every m0n0 package)
  --apply ink|paper  after installing, apply the m0n0 ink or paper global theme
  --version X.Y.Z    install this release instead of the latest
  --yes              do not ask for confirmation
  --dry-run          show what would happen; download and change nothing
  -h, --help         this text

Fonts (m0n0-fonts) come with the Plasma theme and the boot menu.
EOF
}

# ------------------------------------------------------------ output
if [ -t 1 ]; then B=$'\e[1m' INV=$'\e[7m' R=$'\e[0m'; else B='' INV='' R=''; fi
head_line() { printf '\n%s>m0n0_%s%*s\n\n' "$B" "$R" $((54 - 6)) "$1"; }
say()  { printf '%s\n' "$*"; }
ok()   { printf '[OK] %s\n' "$*"; }
step() { printf '[..] %s\n' "$*"; }
die()  { printf '%s[!!] %s%s\n' "$INV" "$*" "$R" >&2; exit 1; }

# ------------------------------------------------------------ whiptail
# Ink and paper only: the selected row and the focused button are
# inverted, as on m0n0's boot menu. No shadow. (whiptail's buttons are
# newt compact buttons: the focused one is drawn with "button".)
export NEWT_COLORS='
root=white,black
roottext=white,black
helpline=white,black
window=white,black
border=white,black
shadow=black,black
title=white,black
textbox=white,black
acttextbox=black,white
label=white,black
listbox=white,black
actlistbox=black,white
sellistbox=white,black
actsellistbox=black,white
checkbox=white,black
actcheckbox=black,white
button=black,white
actbutton=black,white
compactbutton=white,black
entry=white,black
disentry=gray,black
emptyscale=,gray
fullscale=,white
'
W=72 H=20
size() {
  local c l
  c=$(tput cols 2>/dev/null || echo 80); l=$(tput lines 2>/dev/null || echo 24)
  W=$(( c < 78 ? c - 4 : 72 )); H=$(( l < 24 ? l - 2 : 20 ))
  (( W >= 50 && H >= 14 )) || die "The terminal is too small for the menus (need 54x16). Make it larger or use options: bash install.sh --help"
}
wt() { whiptail --backtitle ">m0n0_   INSTALLER / $VERSION" "$@" 3>&1 1>&2 2>&3; }
fit() {  # fit TEXT EXTRA: a box height for TEXT plus EXTRA rows, at most H
  local t; t=$(printf '%b' "$1" | fold -s -w $((W - 4)) | wc -l)
  t=$((t + $2)); (( t > H )) && t=$H; echo $t
}
title() { printf ' %s ' "$1"; }

# ------------------------------------------------------------ system
installed_version() { { dpkg-query -W -f='${db:Status-Abbrev}${Version}' "$1" 2>/dev/null || true; } | sed -n 's/^ii *//p'; }

detect() {
  # in a subshell: os-release sets NAME and VERSION, which this script uses
  # shellcheck source=/dev/null
  OS=$( [ -r /etc/os-release ] && . /etc/os-release && echo "${PRETTY_NAME:-${NAME:-}}" ) || true
  OS=${OS:-unknown system}
  PLASMA=$(installed_version plasma-workspace)
  if [ -n "$PLASMA" ] && dpkg --compare-versions "$PLASMA" ge 4:6; then HAS_PLASMA=1; else HAS_PLASMA=; fi
  INSTALLED=()
  for p in "${ALL_PKGS[@]}"; do [ -n "$(installed_version "$p")" ] && INSTALLED+=("$p"); done
  CUR=; [ ${#INSTALLED[@]} -gt 0 ] && CUR=$(installed_version "${INSTALLED[0]}")
  IN_SESSION=; [[ ${XDG_CURRENT_DESKTOP:-} == *KDE* && $EUID -ne 0 ]] && IN_SESSION=1
  return 0
}

fetch() {  # fetch URL FILE
  if command -v wget >/dev/null; then wget -q -O "$2" "$1"
  elif command -v curl >/dev/null; then curl -fsSL -o "$2" "$1"
  else die "Neither wget nor curl is installed."; fi
}

latest_version() {
  # every m0n0 release so far is a pre-release, which /releases/latest skips
  local json v
  json=$(mktemp)
  if fetch "https://api.github.com/repos/$REPO/releases?per_page=1" "$json" 2>/dev/null; then
    v=$(sed -n 's/.*"tag_name": *"v\([^"]*\)".*/\1/p' "$json" | head -1)
  fi
  rm -f "$json"
  echo "${v:-}"
}

has_part() { local x; for x in $1; do [ "$x" = "$2" ] && return 0; done; return 1; }

packages_for() {  # packages_for "plasma grub ..." -> package names
  local parts=$1 out=() p n=0
  for p in "${PARTS[@]}"; do has_part "$parts" "$p" && { out+=("${PKG[$p]}"); n=$((n + 1)); }; done
  if has_part "$parts" plasma || has_part "$parts" grub; then out+=(m0n0-fonts); fi
  [ $n -eq ${#PARTS[@]} ] && out=(m0n0 "${out[@]}")
  with_keyring "${out[@]}"
}

with_keyring() {  # the packages given, plus the apt source when this release has it
  local p out=("$@")
  if dpkg --compare-versions "$VERSION" ge "$KEYRING_SINCE"; then
    for p in "${out[@]}"; do [ "$p" = "$KEYRING" ] && { echo "${out[@]}"; return; }; done
    out+=("$KEYRING")
  fi
  echo "${out[@]}"
}

as_root() { if [ $EUID -eq 0 ]; then "$@"; else sudo "$@"; fi; }

# ------------------------------------------------------------ actions
install_pkgs() {  # install_pkgs pkg...
  local p f files=()
  head_line "INSTALL / $VERSION"
  local base="https://github.com/$REPO/releases/download/v$VERSION"
  if [ -n "$DRY" ]; then
    for p in "$@"; do say "[DRY] download $base/${p}_${VERSION}_all.deb"; done
    say "[DRY] check them against $base/SHA256SUMS"
    say "[DRY] sudo apt-get update && sudo apt-get install ./<those files>"
    return 0
  fi
  if [ $EUID -ne 0 ]; then step "sudo, to install"; sudo -v || die "sudo is needed to install packages."; fi
  TMPD=$(mktemp -d); chmod 755 "$TMPD"
  trap 'rm -rf "$TMPD"' EXIT
  local tmp=$TMPD
  step "SHA256SUMS"
  fetch "$base/SHA256SUMS" "$tmp/SHA256SUMS" || die "Could not download $base/SHA256SUMS. Is $VERSION a release of m0n0?"
  for p in "$@"; do
    f="${p}_${VERSION}_all.deb"
    step "$f"
    fetch "$base/$f" "$tmp/$f" || die "Could not download $f."
    chmod 644 "$tmp/$f"
    awk -v f="$f" '$2 == f' "$tmp/SHA256SUMS" >> "$tmp/selected" || true
    grep -q "  $f\$" "$tmp/selected" || die "$f is not listed in SHA256SUMS."
    files+=("$tmp/$f")
  done
  (cd "$tmp" && sha256sum --quiet -c selected) || die "Checksum mismatch: nothing was installed."
  if [ ${#files[@]} -eq 1 ]; then ok "checksum verified (1 file)"; else ok "checksums verified (${#files[@]} files)"; fi
  step "apt-get update"
  as_root apt-get update -qq || die "apt-get update failed."
  step "apt-get install"
  as_root apt-get install -y "${files[@]}" || die "apt-get install failed."
  ok "installed: $*"
  if [[ " $* " == *" $KEYRING "* ]]; then ok "apt source added: sudo apt update && sudo apt upgrade keeps m0n0 current"; fi
}

lnf_current() { kreadconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage 2>/dev/null || true; }

apply_theme() {  # apply_theme ink|paper
  local id=$LNF_INK; [ "$1" = paper ] && id=$LNF_PAPER
  if [ -n "$DRY" ]; then say "[DRY] plasma-apply-lookandfeel -a $id"; return 0; fi
  step "global theme: m0n0 $1"
  plasma-apply-lookandfeel -a "$id" >/dev/null || { say "[!!] Could not apply it: choose m0n0 $1 in System Settings > Colors & Themes > Global Theme."; return 0; }
  if [ -x "$SYNC" ]; then "$SYNC" || true; fi
  ok "m0n0 $1 applied"
}

leave_m0n0_theme() {  # switch to another global theme so m0n0 puts the user's settings back
  local id=$1
  if [ -n "$DRY" ]; then say "[DRY] plasma-apply-lookandfeel -a $id"; return 0; fi
  step "global theme: $id"
  plasma-apply-lookandfeel -a "$id" >/dev/null || true
  if [ -x "$SYNC" ]; then "$SYNC" || true; fi
  ok "your fonts, widget style, sounds, Konsole profile and wallpaper are back"
}

other_themes() {  # id<TAB>name for each global theme that is not m0n0
  local d id name
  for d in /usr/share/plasma/look-and-feel/* "$HOME"/.local/share/plasma/look-and-feel/*; do
    [ -f "$d/metadata.json" ] || continue
    id=${d##*/}; case $id in io.github.ryops.m0n0.*) continue ;; esac
    # The theme's own KPlugin "Name": skip the Authors list, whose "Name"s come first.
    name=$(awk '
      /"Authors"[[:space:]]*:[[:space:]]*\[/ { if ($0 !~ /\][[:space:]]*,?[[:space:]]*$/) a = 1; next }
      a { if ($0 ~ /^[[:space:]]*\][[:space:]]*,?[[:space:]]*$/) a = 0; next }
      /^[[:space:]]*"Name"[[:space:]]*:/ { sub(/^[^:]*:[[:space:]]*"/, ""); sub(/".*/, ""); print; exit }
    ' "$d/metadata.json")
    printf '%s\t%s\n' "$id" "${name:-$id}"
  done | sort -u -t$'\t' -k1,1
}

remove_all() {
  head_line "REMOVE"
  if [ -n "$DRY" ]; then say "[DRY] sudo apt-get purge ${INSTALLED[*]}"; return 0; fi
  step "apt-get purge"
  as_root apt-get purge -y "${INSTALLED[@]}" || die "apt-get purge failed."
  ok "m0n0 removed"
}

confirm_plain() {  # for option mode
  [ -n "$YES" ] && return 0
  [ -t 0 ] || die "Not a terminal: add --yes to go ahead without asking."
  local a; read -r -p "Go ahead? [y/N] " a; [[ $a == [yY]* ]]
}

next_boot_note() {  # which boot-time surfaces change, if any
  local pk=" $* " w=()
  [[ $pk == *" m0n0-plasma "* ]] && w+=("login screen")
  [[ $pk == *" m0n0-grub-theme "* ]] && w+=("boot menu")
  [[ $pk == *" m0n0-plymouth-theme "* ]] && w+=("boot splash")
  case ${#w[@]} in
    0) ;;
    1) echo "The ${w[0]} changes on the next boot." ;;
    2) echo "The ${w[0]} and ${w[1]} change on the next boot." ;;
    *) echo "The ${w[0]}, ${w[1]} and ${w[2]} change on the next boot." ;;
  esac
}

# ------------------------------------------------------------ options
MODE='' SEL='' APPLY='' YES='' DRY='' VERSION='' TMPD='' NOTE=''
while [ $# -gt 0 ]; do
  case $1 in
    --all) MODE=install SEL="${PARTS[*]}" ;;
    --server) MODE=install SEL=server ;;
    --parts) [ $# -ge 2 ] || die "--parts needs a list"; MODE=install SEL=${2//,/ }; shift ;;
    --parts=*) MODE=install SEL=${1#*=}; SEL=${SEL//,/ } ;;
    --update) MODE=update ;;
    --remove) MODE=remove ;;
    --apply) [ $# -ge 2 ] || die "--apply needs ink or paper"; APPLY=$2; shift ;;
    --apply=*) APPLY=${1#*=} ;;
    --version) [ $# -ge 2 ] || die "--version needs a version"; VERSION=${2#v}; shift ;;
    --version=*) VERSION=${1#*=}; VERSION=${VERSION#v} ;;
    --yes|-y) YES=1 ;;
    --dry-run) DRY=1 ;;
    -h|--help) usage; exit 0 ;;
    *) die "Unknown option: $1 (see --help)" ;;
  esac
  shift
done
case ${APPLY:-x} in ink|paper|x) ;; *) die "--apply takes ink or paper" ;; esac
for p in $SEL; do [ -n "${PKG[$p]:-}" ] || die "Unknown part: $p (parts: ${PARTS[*]})"; done

{ command -v dpkg && command -v apt-get; } >/dev/null || die "m0n0 installs .deb packages: this needs Kubuntu, Ubuntu or another Debian-based system."
[ $EUID -eq 0 ] || command -v sudo >/dev/null || die "sudo is not installed: run this as root instead."
detect

if [ -z "$VERSION" ]; then
  VERSION=$(latest_version)
  if [ -z "$VERSION" ]; then VERSION=$FALLBACK_VERSION; NOTE="Could not reach GitHub to find the latest release; using $VERSION."; fi
fi

# ============================================================ option mode
if [ -n "$MODE" ]; then
  [ -n "$NOTE" ] && say "[--] $NOTE"
  case $MODE in
    install)
      if [ -z "$HAS_PLASMA" ] && { has_part "$SEL" plasma || has_part "$SEL" wallpapers; }; then
        die "The Plasma theme and wallpapers need KDE Plasma 6, which is not installed. Try --server or --parts grub,plymouth,server."
      fi
      read -r -a PK <<<"$(packages_for "$SEL")"
      say "m0n0 $VERSION: ${PK[*]}"
      confirm_plain || exit 1
      install_pkgs "${PK[@]}"
      if [ -n "$APPLY" ]; then
        if has_part "$SEL" plasma && [ -n "$IN_SESSION" ]; then apply_theme "$APPLY"
        else say "[--] --apply skipped: it needs the Plasma theme and must run in your Plasma session, not as root."; fi
      fi
      n=$(next_boot_note "${PK[@]}"); [ -n "$n" ] && say "$n"
      ;;
    update)
      [ ${#INSTALLED[@]} -gt 0 ] || die "m0n0 is not installed."
      if dpkg --compare-versions "$CUR" ge "$VERSION"; then ok "m0n0 $CUR is up to date."; exit 0; fi
      say "m0n0 $CUR -> $VERSION: $(with_keyring "${INSTALLED[@]}")"
      confirm_plain || exit 1
      read -r -a PK <<<"$(with_keyring "${INSTALLED[@]}")"
      install_pkgs "${PK[@]}"
      ;;
    remove)
      [ ${#INSTALLED[@]} -gt 0 ] || { ok "m0n0 is not installed."; exit 0; }
      say "remove: ${INSTALLED[*]}"
      if [ -n "$IN_SESSION" ]; then
        case $(lnf_current) in io.github.ryops.m0n0.*)
          say "[--] A m0n0 global theme is in use. Choose another one in System Settings first so m0n0 can put your own fonts, widget style and wallpaper back, or run this without options to pick one here." ;;
        esac
      fi
      confirm_plain || exit 1
      remove_all
      ;;
  esac
  exit 0
fi

# ============================================================ menus
command -v whiptail >/dev/null || die "The menus need whiptail (sudo apt install whiptail), or use options: bash install.sh --help"
{ [ -t 0 ] && [ -t 1 ]; } || die "The menus need a terminal. Use options instead: bash install.sh --help"
size

# 001 / welcome
sys="[SY]  ${OS^^}"
pv=${PLASMA#*:}; pv=${pv%%-*}
if [ -n "$HAS_PLASMA" ]; then sys+=$'\n'"[DE]  KDE PLASMA $pv"; else sys+=$'\n'"[DE]  NO PLASMA 6: SHELL PARTS ONLY"; fi
if [ ${#INSTALLED[@]} -gt 0 ]; then sys+=$'\n'"[IN]  m0n0 $CUR INSTALLED"; else sys+=$'\n'"[IN]  NOT INSTALLED"; fi
sys+=$'\n'"[UP]  m0n0 $VERSION AVAILABLE"
[ -n "$NOTE" ] && sys+=$'\n\n'"$NOTE"
[ -n "$DRY" ] && sys+=$'\n\n'"Dry run: nothing will be downloaded or changed."
welcome="A strictly monochrome, flat skin for Kubuntu: ink, paper and five grays, from the boot menu to the prompt.

$sys"
wt --title "$(title "001 / WELCOME")" --ok-button "Next" --msgbox "$welcome" "$(fit "$welcome" 7)" $W || exit 0

# 002 / mode
items=()
if [ ${#INSTALLED[@]} -gt 0 ] && dpkg --compare-versions "$CUR" lt "$VERSION"; then
  items+=(update "Update      m0n0 $CUR -> $VERSION")
fi
[ -n "$HAS_PLASMA" ] && items+=(all "Everything  the whole skin (recommended)")
items+=(parts "Choose      pick the parts you want")
items+=(server "Shell only  login dashboard and prompt")
[ ${#INSTALLED[@]} -gt 0 ] && items+=(remove "Remove      take m0n0 off this system")
# number the rows 001, 002, ...
tags=() i=0
for ((k = 0; k < ${#items[@]}; k += 2)); do i=$((i + 1)); tags+=("$(printf '%03d' $i)" "${items[k+1]}"); done
pick=$(wt --title "$(title "002 / MODE")" --ok-button "Select" --cancel-button "Quit" \
  --menu "What should the installer do?" $(( ${#items[@]} / 2 + 9 )) $W $(( ${#items[@]} / 2 )) "${tags[@]}") || exit 0
MODE=${items[$(( (10#$pick - 1) * 2 ))]}

case $MODE in
  all) SEL="${PARTS[*]}" ;;
  server) SEL=server ;;
  parts)
    list=() n=0; declare -a map=()
    for p in "${PARTS[@]}"; do
      if [ -z "$HAS_PLASMA" ] && { [ "$p" = plasma ] || [ "$p" = wallpapers ]; }; then continue; fi
      n=$((n + 1))
      on=ON
      if [ ${#INSTALLED[@]} -gt 0 ]; then on=OFF; [ -n "$(installed_version "${PKG[$p]}")" ] && on=ON; fi
      list+=("$(printf '%03d' $n)" "$(printf '%-13s %s' "${NAME[$p]}" "${WHAT[$p]}")" "$on")
      map[n]=$p
    done
    sel=$(wt --title "$(title "003 / CHOOSE PARTS")" --ok-button "Next" --cancel-button "Quit" --separate-output \
      --checklist "Space toggles a part. Fonts come with the Plasma theme and the boot menu." $(( n + 10 )) $W $n "${list[@]}") || exit 0
    SEL=
    for t in $sel; do SEL+="${map[10#$t]} "; done
    [ -n "$SEL" ] || { wt --title "$(title "003 / CHOOSE PARTS")" --msgbox "Nothing chosen: nothing to do." 8 $W; exit 0; }
    ;;
  update) ;;
  remove)
    msg="Purge these packages?\n"
    for p in "${INSTALLED[@]}"; do msg+="\n  $p"; done
    back=()
    [[ " ${INSTALLED[*]} " == *" m0n0-server "* ]] && back+=("login messages")
    [[ " ${INSTALLED[*]} " == *" m0n0-plasma "* ]] && back+=("login screen")
    [[ " ${INSTALLED[*]} " == *" m0n0-grub-theme "* ]] && back+=("boot menu")
    [[ " ${INSTALLED[*]} " == *" m0n0-plymouth-theme "* ]] && back+=("boot splash")
    case ${#back[@]} in
      0) ;;
      1) msg+="\n\nThe stock ${back[0]} come back." ;;
      *) last=${back[-1]}; unset 'back[-1]'; printf -v stock '%s, ' "${back[@]}"; msg+="\n\nThe stock ${stock%, } and $last come back." ;;
    esac
    wt --title "$(title "003 / REMOVE")" --yes-button "Remove" --no-button "Quit" --defaultno --yesno "$msg" "$(fit "$msg" 7)" $W || exit 0
    if [ -n "$IN_SESSION" ]; then
      case $(lnf_current) in io.github.ryops.m0n0.*)
        opts=(); while IFS=$'\t' read -r id nm; do opts+=("$id" "$nm"); done < <(other_themes)
        if [ ${#opts[@]} -gt 0 ]; then
          to=$(wt --title "$(title "004 / GLOBAL THEME")" --ok-button "Switch" --cancel-button "Quit" --notags --menu \
            "A m0n0 global theme is in use. Switch to another first, so m0n0 puts your own fonts, widget style, sounds and wallpaper back:" \
            $H $W $(( ${#opts[@]} / 2 > 8 ? 8 : ${#opts[@]} / 2 )) "${opts[@]}") || exit 0
          clear; switched=1; leave_m0n0_theme "$to"
        fi ;;
      esac
    fi
    [ -n "${switched:-}" ] || clear
    remove_all
    printf '\n'; exit 0
    ;;
esac

if [ "$MODE" = update ]; then read -r -a PK <<<"$(with_keyring "${INSTALLED[@]}")"; else read -r -a PK <<<"$(packages_for "$SEL")"; fi

# 004 / confirm
msg="m0n0 $VERSION will be downloaded from GitHub, checked against SHA256SUMS and installed with apt:\n"
for p in "${PK[@]}"; do msg+="\n  $p"; done
n=$(next_boot_note "${PK[@]}"); [ -n "$n" ] && msg+="\n\n$n"
has_part "$SEL" plymouth && msg+=" The boot splash rebuilds the initramfs, which takes a minute."
[ -n "$DRY" ] && msg+="\n\nDry run: nothing will be downloaded or changed."
wt --title "$(title "004 / CONFIRM")" --yes-button "Install" --no-button "Quit" --yesno "$msg" "$(fit "$msg" 7)" $W || exit 0

clear
install_pkgs "${PK[@]}"

# 005 / apply, asked each time
if [ -n "$IN_SESSION" ] && { has_part "$SEL" plasma || [[ " ${PK[*]} " == *" m0n0-plasma "* ]]; }; then
  a=$(wt --title "$(title "005 / APPLY")" --ok-button "Select" --cancel-button "Not now" --menu \
    "Apply a m0n0 global theme now? You can switch any time in System Settings > Colors & Themes > Global Theme." \
    14 $W 3 001 "m0n0 ink     dark: ink background, paper text" 002 "m0n0 paper   light: paper background, ink text" 003 "Not now") || a=003
  case $a in 001) apply_theme ink ;; 002) apply_theme paper ;; esac
fi

done_msg="m0n0 $VERSION is installed."
[ -n "$DRY" ] && done_msg="Dry run finished: nothing was downloaded or changed."
n=$(next_boot_note "${PK[@]}"); [ -n "$n" ] && done_msg+="\n\n$n"
[[ " ${PK[*]} " == *" m0n0-server "* ]] && done_msg+="\n\nThe prompt starts in new terminals. To turn it off:\n\n  export M0N0_PROMPT=0"
[[ " ${PK[*]} " == *" $KEYRING "* ]] && done_msg+="\n\nLater releases come with your other updates:\n\n  sudo apt update && sudo apt upgrade"
done_msg+="\n\nRemove it any time: bash install.sh --remove"
wt --title "$(title "006 / DONE")" --msgbox "$done_msg" "$(fit "$done_msg" 7)" $W || true
# no clear: the install log above stays readable
printf '\n'
if [ -n "$DRY" ]; then ok "dry run finished: nothing changed"; else ok "m0n0 $VERSION installed"; fi
