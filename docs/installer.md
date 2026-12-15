# The m0n0 installer

`install.sh` installs all of m0n0, or only the parts you want, on Kubuntu (KDE Plasma 6) or Ubuntu Server. It also updates m0n0 and removes it again.

It downloads the packages from the [GitHub release](https://github.com/ry-ops/m0n0/releases), checks every file against the release's `SHA256SUMS`, and installs them with `apt`. If a checksum does not match, nothing is installed.

With them it installs `m0n0-archive-keyring`: the m0n0 apt source and the key its index is signed with. From then on, later releases come with `sudo apt update && sudo apt upgrade`, like any other package. To stop that, remove `m0n0-archive-keyring`; the source and key go with it.

```sh
wget https://raw.githubusercontent.com/ry-ops/m0n0/main/install.sh
less install.sh    # read it first
bash install.sh
```

Run it as yourself, not with `sudo`. It asks for your password once, to install. Applying the desktop theme has to happen in your own Plasma session, which a root shell cannot reach.

The screenshots on this page come from `bash install.sh --dry-run`, which is why most of them say "Dry run". A real run shows the same screens without that line. They are drawn in m0n0's own Konsole colours; in another terminal the menus use that terminal's black and white.

In the menus: arrow keys move, Space ticks a box, Tab moves between the list and the buttons, Enter chooses, Esc quits.

---

## Install everything

### 001 / Welcome

The installer shows what it found: your system, your Plasma version, the m0n0 version installed (if any) and the latest release.

![001 / Welcome: Ubuntu 26.04 LTS, KDE Plasma 6.6.0, m0n0 not installed, the latest m0n0 available](installer/01-welcome.png)

### 002 / Mode

Choose what to do. **Everything** is the whole skin and comes first. **Choose** lets you pick parts; **Shell only** is the login dashboard and prompt.

![002 / Mode: Everything, Choose, Shell only](installer/02-mode.png)

### 004 / Confirm

The exact packages that will be installed, and what changes at the next boot. Nothing has been downloaded yet; **Quit** leaves your system as it was.

![004 / Confirm: seven packages, and a note that the login screen, boot menu and boot splash change on the next boot](installer/03-confirm.png)

### 005 / Apply

After installing, the installer asks every time whether to apply a m0n0 global theme now: **m0n0 ink** (dark), **m0n0 paper** (light), or **Not now**. You can switch at any time in System Settings > Colors & Themes > Global Theme.

![005 / Apply: m0n0 ink, m0n0 paper, Not now](installer/04-apply.png)

### 006 / Done

What changes at the next boot, how to turn the prompt off, and how to remove m0n0.

![006 / Done](installer/05-done.png)

### The log

The menus close and leave the log in your terminal: each download, the checksum check, `apt`'s own output and the theme being applied. (In a dry run each step is listed with `[DRY]` instead of run.)

![The log after a dry run: every download, the checksum check, apt and the theme](installer/06-log.png)

---

## Choose parts

### 003 / Choose parts

Choose **Choose** in 002 / Mode to pick parts. Every part is ticked on a new install; when m0n0 is already installed, the parts you have are ticked. Fonts come with the Plasma theme and the boot menu, so they are not listed.

| Part | Package | What it changes |
|---|---|---|
| Plasma theme | `m0n0-plasma` | Global themes m0n0 ink and m0n0 paper: colours, widget style, window frame, icons, cursors, sounds, Konsole, SDDM login screen |
| Boot menu | `m0n0-grub-theme` | GRUB, with numbered entries |
| Boot splash | `m0n0-plymouth-theme` | Plymouth splash and disk-passphrase prompt; rebuilds the initramfs |
| Wallpapers | `m0n0-wallpapers` | Five SVG wallpapers and the m0n0 motion animated wallpaper |
| Shell | `m0n0-server` | Login dashboard (MOTD), bash prompt, `m0n0-palette` |

![003 / Choose parts: Plasma theme, Boot menu, Boot splash, Wallpapers, Shell](installer/07-parts.png)

The installer then goes on to 004 / Confirm, as above.

---

## Update

With `m0n0-archive-keyring` installed, `sudo apt update && sudo apt upgrade` updates m0n0, and the installer is not needed for it.

When an older m0n0 is installed, the welcome screen says so, and **Update** comes first in 002 / Mode. It updates the m0n0 packages you have, and adds no others except `m0n0-archive-keyring`, so that later updates come through apt.

![001 / Welcome with an older m0n0 installed](installer/08-welcome-installed.png)

![002 / Mode: Update from the installed version to the latest first, Remove last](installer/09-mode-installed.png)

![004 / Confirm for the update](installer/10-update-confirm.png)

If m0n0 is up to date, **Update** is not offered.

---

## Remove

### 003 / Remove

**Remove** is the last item in 002 / Mode when m0n0 is installed. It lists every m0n0 package and what comes back. **Quit** is the default button, so pressing Enter by mistake removes nothing.

![003 / Remove: seven packages; the stock login messages, login screen, boot menu and boot splash come back](installer/11-remove.png)

### 004 / Global theme

If a m0n0 global theme is in use, the installer first offers the other global themes you have. Switching to one lets m0n0 put back your own fonts, widget style, sounds, Konsole profile and desktop and lock screen wallpapers before its packages are removed.

![004 / Global theme: Breeze, Breeze Dark, Kubuntu](installer/12-switch-theme.png)

Then it switches theme and purges the packages:

![The log: switch to Breeze, then apt-get purge](installer/13-remove-log.png)

---

## Ubuntu Server, or no Plasma

Without KDE Plasma 6 the welcome screen says so, and the installer offers the shell parts only: the login dashboard, the prompt and `m0n0-palette`. **Choose** lists the boot menu, boot splash and shell.

![001 / Welcome on Ubuntu Server 24.04: no Plasma 6, shell parts only](installer/14-server-welcome.png)

![002 / Mode: Choose, Shell only](installer/15-server-mode.png)

---

## Options

Options skip the menus, for scripts and for machines without `whiptail`.

| Option | What it does |
|---|---|
| `--all` | Install everything (needs Plasma 6) |
| `--parts LIST` | Install some parts, comma-separated: `plasma`, `grub`, `plymouth`, `wallpapers`, `server` |
| `--server` | Install the shell parts only |
| `--update` | Update the m0n0 packages already installed |
| `--remove` | Purge every m0n0 package |
| `--apply ink` / `--apply paper` | After installing the Plasma theme, apply that global theme |
| `--version X.Y.Z` | Install that release instead of the latest |
| `--yes` | Do not ask for confirmation (needed when there is no terminal) |
| `--dry-run` | Show what would happen; download and change nothing |
| `--help` | List the options |

```sh
bash install.sh --all --apply ink          # everything, then m0n0 ink
bash install.sh --parts grub,plymouth      # boot menu and boot splash only
bash install.sh --server --yes             # a server, no questions
bash install.sh --remove                   # take it all off
```

With `--remove`, choose another global theme in System Settings first if a m0n0 one is in use, so your own settings come back. The menus do that step for you.

## If something goes wrong

| Message | What to do |
|---|---|
| The menus need whiptail | `sudo apt install whiptail`, or use the options |
| The menus need a terminal | Run it in a terminal, or use the options with `--yes` |
| The terminal is too small | Make it at least 54 x 16, or use the options |
| Could not reach GitHub | It falls back to the release it was written for; or pass `--version` |
| Checksum mismatch | Nothing was installed. Run it again; if it keeps failing, open an issue |
| The Plasma theme and wallpapers need KDE Plasma 6 | Use `--server`, or `--parts grub,plymouth,server` |

---

## Regenerating these screenshots

The screenshots are generated, not taken by hand, so they match `install.sh` exactly. Run this after changing any installer screen:

```sh
tools/installer-screens.sh
```

It needs `tmux`, `whiptail`, `python3` and Google Chrome or Chromium (set `CHROME` if it is not found). It writes every image in `docs/installer/`.

What it does, step by step:

1. **Builds a sandbox** in a temporary folder that tells the installer what system it is on, so the Kubuntu screens can be drawn on any machine: a `dpkg-query` that reports Plasma 6.6 and, for the update and remove screens, an older m0n0 (0.2.3); a `kreadconfig6` that reports the global theme in use; a sample `os-release`; a home folder with the Breeze, Breeze Dark and Kubuntu global themes; and an empty stand-in for the system theme folder, so the machine's own themes stay out of the screenshots.
2. **Runs a copy of `install.sh` with `--dry-run --version` set to the released version** (from `install.sh`, which `tools/version.sh` keeps current), in an 84 x 26 `tmux` terminal, as a regular user (the theme screens only appear outside root). The copy differs only in where it reads `os-release`. Nothing is downloaded or installed.
3. **Presses keys** through five walk-throughs: install everything, choose parts, update, remove, and Ubuntu Server.
4. **Captures each screen** with `tmux capture-pane`, waiting until the screen's title is drawn.
5. **Renders the capture** with `tools/term_to_html.py` in the m0n0 ink Konsole colours and IBM Plex Mono, and **screenshots it** with headless Chrome at 2x.

To add a screen, add a `shot NAME "TEXT ON THAT SCREEN"` line to the script at the point in a walk-through where the screen appears, then add the image to this page.
