#!/bin/bash
# Lifecycle test for the desktop packages (m0n0-fonts, m0n0-plasma,
# m0n0-grub-theme, m0n0-plymouth-theme, m0n0-wallpapers) on a fresh Ubuntu
# 26.04 container, the base of Kubuntu 26.04 (Plasma 6): install, check that
# the parts point at each other, reinstall, remove, purge, and proof that
# purge restores the system exactly.
#
# A container has no display, no session and no bootloader, so this checks
# files, settings and maintainer scripts, not how anything looks: the boot
# menu, splash and login screen still need a real machine (ROADMAP.md).
# Usage: tools/test-deb-desktop.sh   (run tools/build-deb.sh first)
set -euo pipefail
cd "$(dirname "$0")/.."
IMAGE=${IMAGE:-ubuntu:26.04}
PKGS="m0n0-fonts m0n0-plasma m0n0-grub-theme m0n0-plymouth-theme m0n0-wallpapers"
debs=()
for p in $PKGS; do
  d=$(ls -1 dist/"$p"_*_all.deb 2>/dev/null | tail -1)
  [ -n "$d" ] || { echo "no dist/${p}_*_all.deb: run tools/build-deb.sh" >&2; exit 1; }
  debs+=("$(basename "$d")")
done
echo "testing ${debs[*]} on $IMAGE"
docker run --rm -i -v "$PWD/dist":/dist:ro "$IMAGE" bash -s "${debs[@]}" <<'TEST'
set -euo pipefail
debs=("${@/#//dist/}")
export DEBIAN_FRONTEND=noninteractive
pass=0
ok()   { pass=$((pass+1)); echo "  ok  $*"; }
fail() { echo "  FAIL $*"; exit 1; }
check(){ local msg=$1; shift; if "$@" >/dev/null 2>&1; then ok "$msg"; else fail "$msg"; fi; }
names() { for d in "${debs[@]}"; do dpkg-deb -f "$d" Package; done; }

snapshot() {
  {
    # Entries only (type, mode, owner, size, path, link target).
    find /etc /boot /usr/sbin /usr/lib/systemd/user /var/lib/systemd -mindepth 1 \
      \( -path /etc/ld.so.cache -o -name 'initrd.img*' \) -prune -o -printf '%M %u:%g %s %p %l\n' 2>/dev/null | sort
    find /etc/sddm.conf.d /etc/default/grub.d /etc/systemd/user -type f -exec sha256sum {} + 2>/dev/null | sort
    echo "diversions:"; dpkg-divert --list | sort
    echo "default.plymouth:"; update-alternatives --query default.plymouth 2>&1 || true
    echo "m0n0 paths:"
    find / -xdev \( -path /proc -o -path /sys -o -path /dist -o -path /tmp -o -path /var/lib/dpkg \
      -o -path /var/lib/apt -o -path /var/cache/apt -o -path /var/log \) -prune -o -iname '*m0n0*' -print | sort
  } 2>&1
}

key() {  # key FILE SECTION KEY: a value from an INI-style file ("[a][b]" sections allowed)
  awk -v s="[$2]" -v k="$3" '
    /^\[/ { in_s = ($0 == s); next }
    in_s && index($0, k "=") == 1 { print substr($0, length(k) + 2); exit }' "$1"
}

echo "--- dependencies (everything the packages need, before m0n0)"
apt-get update -qq
apt-get install -y -qq --no-install-recommends jq >/dev/null
deps=$(for d in "${debs[@]}"; do dpkg-deb -f "$d" Depends Recommends; done \
  | sed 's/^[A-Za-z-]*: //' | tr ',' '\n' | sed 's/^ *//; s/ *$//' \
  | grep -v -e '^m0n0' -e '^$' | sort -u | paste -sd, -)
echo "    $deps"
apt-get satisfy -y -qq "$deps" >/dev/null
# Kubuntu's own boot splash (it registers default.plymouth at priority 150),
# so removing m0n0 has a stock one to go back to
apt-get install -y -qq --no-install-recommends plymouth-theme-kubuntu-logo >/dev/null
mkdir -p /boot/grub   # as on a machine with GRUB; no grub.cfg, so update-grub is not run
snapshot > /tmp/before
old_splash=$(update-alternatives --query default.plymouth 2>/dev/null | awk '/^Value:/{print $2}' || true)
echo "    stock splash: ${old_splash:-none}"

echo "--- install"
apt-get install -y -qq "${debs[@]}" >/dev/null
for p in $(names); do check "$p installed" dpkg-query -W -f='${Status}' "$p"; done

echo "--- m0n0-fonts"
check "Titillium Web known to fontconfig" bash -c 'fc-list | grep -q "Titillium Web"'

echo "--- m0n0-plasma: global themes"
lnf=/usr/share/plasma/look-and-feel
for id in io.github.ryops.m0n0.ink io.github.ryops.m0n0.paper; do
  m=$lnf/$id/metadata.json; d=$lnf/$id/contents/defaults
  check "$id: metadata.json parses" jq -e . "$m"
  check "$id: KPlugin.Id matches its folder" test "$(jq -r .KPlugin.Id "$m")" = "$id"
  check "$id: KPlugin.Name set" test -n "$(jq -r '.KPlugin.Name // empty' "$m")"
  cs=$(key "$d" "kdeglobals][General" ColorScheme)
  check "$id: colour scheme $cs installed" test -f "/usr/share/color-schemes/$cs.colors"
  it=$(key "$d" "kdeglobals][Icons" Theme)
  check "$id: icon theme $it installed" test -f "/usr/share/icons/$it/index.theme"
  inh=$(key "/usr/share/icons/$it/index.theme" "Icon Theme" Inherits)
  for i in ${inh//,/ }; do check "$id: icon theme $it inherits $i, installed" test -f "/usr/share/icons/$i/index.theme"; done
  ct=$(key "$d" "kcminputrc][Mouse" cursorTheme)
  check "$id: cursor theme $ct installed" test -d "/usr/share/icons/$ct/cursors"
  pt=$(key "$d" "plasmarc][Theme" name)
  check "$id: Plasma style $pt installed" test -f "/usr/share/plasma/desktoptheme/$pt/metadata.json"
  wp=$(key "$d" Wallpaper Image)
  check "$id: wallpaper $wp installed" test -d "/usr/share/wallpapers/$wp/contents/images"
  st=$(key "$d" "kdeglobals][Sounds" Theme)
  check "$id: sound theme $st installed" test -f "/usr/share/sounds/$st/index.theme"
  au=$(key "$d" "kwinrc][org.kde.kdecoration2" theme); au=${au#__aurorae__svg__}
  check "$id: window frame $au installed" test -d "/usr/share/aurorae/themes/$au"
  ks=$(key "$d" KSplash Theme)
  check "$id: splash $ks is this theme's" test -f "$lnf/$ks/contents/splash/Splash.qml"
  check "$id: widget style is kvantum" test "$(key "$d" "kdeglobals][KDE" widgetStyle)" = kvantum
done
for k in M0n0Ink M0n0Paper; do
  check "Kvantum theme $k installed" test -f "/usr/share/Kvantum/$k/$k.kvconfig" -a -f "/usr/share/Kvantum/$k/$k.svg"
  check "Konsole colours $k installed" test -f "/usr/share/konsole/$k.colorscheme"
done
for f in /usr/share/konsole/m0n0-*.profile; do
  cs=$(key "$f" Appearance ColorScheme)
  check "$(basename "$f") uses installed colours $cs" test -f "/usr/share/konsole/$cs.colorscheme"
done

echo "--- m0n0-plasma: login screen and theme sync"
check "SDDM config installed" test -f /etc/sddm.conf.d/90-m0n0.conf
cur=$(key /etc/sddm.conf.d/90-m0n0.conf Theme Current)
check "SDDM theme $cur installed" test -f "/usr/share/sddm/themes/$cur/Main.qml" -a -f "/usr/share/sddm/themes/$cur/metadata.desktop"
cc=$(key /etc/sddm.conf.d/90-m0n0.conf Theme CursorTheme)
check "SDDM cursor theme $cc installed" test -d "/usr/share/icons/$cc/cursors"
check "theme sync is executable" test -x /usr/lib/m0n0/m0n0-plasma-sync
check "theme sync watcher enabled for every user" test -L /etc/systemd/user/plasma-workspace.target.wants/m0n0-plasma.path

echo "--- m0n0-wallpapers"
for m in /usr/share/wallpapers/m0n0-*/metadata.json /usr/share/plasma/wallpapers/*/metadata.json; do
  case $m in */plasma/wallpapers/*) dpkg -S "$m" 2>/dev/null | grep -q '^m0n0' || continue ;; esac
  check "$(basename "$(dirname "$m")"): metadata.json parses" jq -e . "$m"
done
for w in /usr/share/wallpapers/m0n0-*/; do
  check "$(basename "$w"): has images" bash -c 'ls "$0"contents/images/* >/dev/null' "$w"
done

echo "--- m0n0-grub-theme"
check "update-grub diverted by m0n0-grub-theme" test "$(dpkg-divert --listpackage /usr/sbin/update-grub)" = m0n0-grub-theme
check "Debian's update-grub kept as update-grub.distrib" test -x /usr/sbin/update-grub.distrib
check "update-grub is the m0n0 wrapper" grep -q grub-number /usr/sbin/update-grub
theme=/boot/grub/themes/m0n0
check "theme copied to /boot" test -f $theme/theme.txt
check "GRUB_THEME set" test "$(cat /etc/default/grub.d/m0n0.cfg | sed -n 's/^GRUB_THEME=//p')" = $theme/theme.txt
grep -o '"m0n0 [A-Za-z]* [0-9]*"' $theme/theme.txt | tr -d '"' | sort -u > /tmp/wanted
for f in $theme/*.pf2; do head -c 200 "$f" | grep -ao 'm0n0 [A-Za-z]* [0-9]*' | head -1; done | sort -u > /tmp/made
check "every font theme.txt names was generated ($(paste -sd, /tmp/wanted))" bash -c '! comm -23 /tmp/wanted /tmp/made | grep -q .'
for f in $(grep -o 'file *= *"[^"]*"' $theme/theme.txt | sed 's/.*"\(.*\)"/\1/' | sort -u); do
  check "theme image $f present" test -f "$theme/$f"
done
cat > /tmp/grub.cfg <<'CFG'
### BEGIN /etc/grub.d/00_header ###
set default="0"
### END /etc/grub.d/00_header ###
### BEGIN /etc/grub.d/10_linux ###
menuentry 'Ubuntu' --class ubuntu {
	linux /boot/vmlinuz root=/dev/sda1
}
submenu 'Advanced options for Ubuntu' {
	menuentry 'Ubuntu, with Linux 6.17' {
		linux /boot/vmlinuz-6.17 root=/dev/sda1
	}
}
### END /etc/grub.d/10_linux ###
### BEGIN /etc/grub.d/30_uefi-firmware ###
if [ "$grub_platform" = "efi" ]; then
	menuentry 'UEFI Firmware Settings' {
		fwsetup
	}
fi
### END /etc/grub.d/30_uefi-firmware ###
CFG
/usr/lib/m0n0/grub-number /tmp/grub.cfg
check "grub-number adds the counter" grep -q '^function m0n0_next' /tmp/grub.cfg
check "grub-number numbers all three top-level entries" test "$(grep -c '^[[:space:]]*m0n0_next$' /tmp/grub.cfg)" -eq 3
check "entries inside a submenu keep their titles" grep -q "^	menuentry 'Ubuntu, with Linux 6.17'" /tmp/grub.cfg
check "numbered grub.cfg passes grub-script-check" grub-script-check /tmp/grub.cfg
cp /tmp/grub.cfg /tmp/grub.once; /usr/lib/m0n0/grub-number /tmp/grub.cfg
check "grub-number twice changes nothing" cmp /tmp/grub.cfg /tmp/grub.once

echo "--- m0n0-plymouth-theme"
check "m0n0 is the boot splash" test "$(readlink -f /usr/share/plymouth/themes/default.plymouth)" = /usr/share/plymouth/themes/m0n0/m0n0.plymouth
check "registered at priority 200" bash -c 'update-alternatives --query default.plymouth | grep -A1 "^Alternative: /usr/share/plymouth/themes/m0n0/m0n0.plymouth" | grep -q "Priority: 200"'
sc=$(key /usr/share/plymouth/themes/m0n0/m0n0.plymouth script ScriptFile)
check "splash script $sc present" test -f "$sc"

echo "--- reinstall (upgrade path)"
apt-get install -y -qq --reinstall "${debs[@]}" >/dev/null
check "still one update-grub diversion" test "$(dpkg-divert --list | grep -c 'by m0n0-grub-theme')" -eq 1
check "update-grub is still the wrapper" grep -q grub-number /usr/sbin/update-grub
check "m0n0 is still the boot splash" test "$(readlink -f /usr/share/plymouth/themes/default.plymouth)" = /usr/share/plymouth/themes/m0n0/m0n0.plymouth

echo "--- remove"
apt-get remove -y -qq $(names) >/dev/null
check "no diversions left" test "$(dpkg-divert --list | grep -c m0n0)" -eq 0
check "update-grub is Debian's again" bash -c '! grep -q grub-number /usr/sbin/update-grub && test ! -e /usr/sbin/update-grub.distrib'
check "GRUB theme gone from /boot" test ! -e /boot/grub/themes/m0n0
check "GRUB_THEME setting gone" test ! -e /etc/default/grub.d/m0n0.cfg
check "SDDM config gone" test ! -e /etc/sddm.conf.d/90-m0n0.conf
check "boot splash is no longer m0n0" bash -c '! readlink -f /usr/share/plymouth/themes/default.plymouth | grep -q m0n0'
check "boot splash back to ${old_splash:-(none found before install)}" test -n "$old_splash" -a "$(readlink -f /usr/share/plymouth/themes/default.plymouth)" = "$(readlink -f "${old_splash:-/nonexistent}")"
check "global themes gone" test ! -e $lnf/io.github.ryops.m0n0.ink

echo "--- reinstall, then purge"
apt-get install -y -qq "${debs[@]}" >/dev/null
apt-get purge -y -qq $(names) >/dev/null
snapshot > /tmp/after
if diff -u /tmp/before /tmp/after; then ok "purge restores the system exactly"; else fail "purge left differences (above)"; fi

echo "--- $pass checks passed"
TEST
