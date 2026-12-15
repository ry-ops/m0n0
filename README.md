<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/m0n0-board-dark.svg">
  <img alt="m0n0 style board: a strictly monochrome, flat skin for Kubuntu Desktop. Ink and paper palettes, a grayscale terminal palette, Titillium Web and IBM Plex Mono, line-art motifs, and mock-ups of GRUB, the Plymouth boot splash, the SSH login dashboard, the shell prompt and the Plasma panel." src="assets/readme/m0n0-board-light.svg" width="100%">
</picture>

**m0n0** is a free, strictly monochrome, flat theme for **Kubuntu and KDE Plasma 6**, with a login dashboard and bash prompt for **Ubuntu Server**. It skins everything from the GRUB boot menu to the terminal prompt in ink, paper and five grays: no colour, no gradients, 1px lines, numbered everything.

**Website: [ry-ops.github.io/m0n0](https://ry-ops.github.io/m0n0/)** · [Style board](https://ry-ops.github.io/m0n0/design/style-board.html) · [Releases](https://github.com/ry-ops/m0n0/releases)

---

```
>m0n0_                                            000 / REPO
```

| Path | What |
|---|---|
| [`CLAUDE.md`](CLAUDE.md) | House rules for Claude sessions, including keeping the changelog and version current. |
| [`ROADMAP.md`](ROADMAP.md) | What is left to do: owner-only settings, checks on real Kubuntu, the release checklist, next steps. |
| `index.html` | The website's home page, [ry-ops.github.io/m0n0](https://ry-ops.github.io/m0n0/): what m0n0 is, install and FAQ. `sitemap.xml`, `llms.txt` and `assets/social/` go with it. |
| `design/style-board.html` | The style board: palettes, type, motifs and mock-ups. Live, with working copy buttons: **[ry-ops.github.io/m0n0/design/style-board.html](https://ry-ops.github.io/m0n0/design/style-board.html)** |
| `server/` | `m0n0-server`: login dashboard, bash prompt, `m0n0-palette`, cached update counts. |
| `debian/` | Packaging. Stock MOTD parts are moved aside with dpkg diversions and come back on removal. |
| `desktop/` | Plasma global themes, Kvantum style, Konsole profiles, the m0n0 motion wallpaper, SDDM, GRUB and Plymouth themes; Titillium Web; the Breeze icon names m0n0 replaces. |
| `tools/gen-desktop.py` | Draws every desktop image (sphere wallpaper, window frame, Kvantum SVG, previews, boot art) from one palette at build time. |
| `tools/gen_icons.py`, `gen_cursors.py`, `gen_sounds.py`, `gen_wallpapers.py` | The line icons, the cursors (written as Xcursor files), the sound theme (synthesised tones) and the five SVG wallpapers, also drawn at build time. |
| `tools/build-deb.sh` | Builds the `.deb` packages in an Ubuntu 24.04 container (needs Docker). Output: `dist/`. |
| `tools/apt-index.sh` | Signs the apt index for a release: `tools/apt-index.sh vX.Y.Z` downloads the draft's `.deb` files, writes `Packages`, a signed `InRelease` and a new `SHA256SUMS`, and uploads them to the draft (without a tag it signs `dist/`). Needs the signing key, and `apt-ftparchive` or Docker. |
| `tools/test-deb.sh` | Lifecycle test for `m0n0-server`: install, reinstall, remove and purge on a fresh Ubuntu 24.04 container; proves purge restores the system exactly. Run `build-deb.sh` first. |
| `tools/test-deb-desktop.sh` | Lifecycle test for the desktop packages on a fresh Ubuntu 26.04 container: install, check that the global themes, login screen, GRUB theme and boot splash point at files that exist, reinstall, remove, purge; proves purge restores the system exactly. Run `build-deb.sh` first. |
| `tools/version.sh` | Keeps the version in step: `debian/changelog` holds the next version (`UNRELEASED`) as work lands; `check` verifies every user-facing file names the released one; `release` moves them all at once. |
| `tools/installer-screens.sh` | Regenerates the screenshots in [`docs/installer.md`](docs/installer.md) by running `install.sh --dry-run` in `tmux` (needs `tmux`, `whiptail`, Chrome or Chromium). |
| `tools/build-readme-svg.py` | Regenerates the README image from the board (needs Google Chrome or Chromium; set `CHROME` if it is not found). |
| `install.sh` | The installer: menus (or options) to install everything or only some parts, update, or remove m0n0. Downloads from the GitHub release and checks `SHA256SUMS`. |
| `lab/` | Ubuntu 24.04 over SSH with the real `m0n0-server` package installed (needs Docker): `lab/run.sh`, then `ssh -p 2222 user@localhost` (password `m0n0`). |

```
>m0n0_                                         001 / INSTALL
```

Install the latest release from GitHub ([v0.2.8](https://github.com/ry-ops/m0n0/releases/tag/v0.2.8), pre-release).

The installer has menus to install everything or only the parts you want, and to update or remove m0n0 later. Run it as yourself; it asks for sudo to install. It downloads the packages from the release and checks them against `SHA256SUMS` before installing.

It also installs `m0n0-archive-keyring`, which adds the m0n0 apt source (the latest GitHub release, signed with the m0n0 key). After that, new releases arrive with your other updates: `sudo apt update && sudo apt upgrade`. Remove that package to stop them. The key's fingerprint is `BFBD 093A 988D B5FC F587  C4B5 A63D 247B 9539 C8AF`.

```sh
wget https://raw.githubusercontent.com/ry-ops/m0n0/main/install.sh
less install.sh    # read it first
bash install.sh    # menus; bash install.sh --help for options
```

Every screen, step by step: **[docs/installer.md](docs/installer.md)**.

Options skip the menus: `--all`, `--parts plasma,grub,plymouth,wallpapers,server`, `--server`, `--update`, `--remove`, `--apply ink|paper`, `--yes`, `--dry-run`.

Or by hand. Kubuntu 26.04 desktop (Plasma 6): everything, from boot menu to terminal prompt.

```sh
v=0.2.8; base=https://github.com/ry-ops/m0n0/releases/download/v$v
wget -q $base/SHA256SUMS $(for p in m0n0 m0n0-server m0n0-plasma m0n0-fonts m0n0-grub-theme m0n0-plymouth-theme m0n0-wallpapers; do echo $base/${p}_${v}_all.deb; done)
sha256sum -c SHA256SUMS
sudo apt install ./m0n0*_${v}_all.deb
```

Then choose **m0n0 ink** or **m0n0 paper** in System Settings > Colors & Themes > Global Theme. The login screen, GRUB menu and boot splash change on the next boot.

Ubuntu Server: the login dashboard and prompt only.

```sh
v=0.2.8; base=https://github.com/ry-ops/m0n0/releases/download/v$v
wget -q $base/SHA256SUMS $base/m0n0-server_${v}_all.deb
sha256sum -c --ignore-missing SHA256SUMS
sudo apt install ./m0n0-server_${v}_all.deb
```

| Package | What it does |
| --- | --- |
| `m0n0` | Metapackage: installs all of the below. |
| `m0n0-archive-keyring` | The apt source and signing key, so `apt upgrade` updates m0n0. Removing it removes both. |
| `m0n0-server` | Login dashboard (MOTD), prompt, `m0n0-palette`. Works on servers and desktops. |
| `m0n0-plasma` | Global themes m0n0 ink and m0n0 paper: colours, Kvantum widget style, Plasma style, window frame, line icons, cursors, system sounds, desktop and lock screen wallpaper, splash, Konsole, fonts. Also the SDDM login screen. |
| `m0n0-fonts` | Titillium Web. IBM Plex Mono comes from Ubuntu's `fonts-ibm-plex`. |
| `m0n0-grub-theme` | Boot menu, with numbered entries (it wraps `update-grub`; a `GRUB_DEFAULT` given as a title must include the number, so prefer the default index or an entry id). |
| `m0n0-plymouth-theme` | Boot splash and disk-passphrase prompt. |
| `m0n0-wallpapers` | Five SVG wallpapers (horizon, orbit, drift, moire, field), each light and dark, and **m0n0 motion**, an animated wallpaper type (a turning sphere, orbits or drifting lines) that pauses while a maximised or full-screen window covers the screen. Pick them in the wallpaper settings; for motion, set the wallpaper type to m0n0 motion. |

Or build it yourself (needs Docker):

```sh
./tools/build-deb.sh
sudo apt install ./dist/m0n0*_0.2.8_all.deb
```

Firefox: m0n0 is also a [Firefox Color](https://color.firefox.com/) theme. Open a link in Firefox, add the Firefox Color add-on when the site offers it, choose **Yep** to apply, then **Save**:

- [m0n0 ink](https://color.firefox.com/?theme=XQAAAAJsBAAAAAAAAABBqUqGk9nLKurYoyfmYKD2rTSpFjBbzKTrH4QVcq6xdD4GyJXtcB_HwhnIEQGhR_WhtUWSToJf6vQUPrq1DJGD36m1bPONmAEYyqXFOgkP_Hz-7a_cK2u8fgFP8vxLEhXOZBs7s-BHXO1YFNCA1S3Yohbn7Oe7C74YG1lr0uH0A4ISkGjq6McxyoJSFfYUDw5i848OU-Ns7bKQzFZapdxHjIUs8kVLFKqWBlczGqv6Npg6GF303IHmMuk001sSgvPLYxFqlcsYeUU0VjnELrMQWOsuB0YSqmrrUV6ZHmMZGS64b0dzziOWuHZONncXr7FE8KaN_ntBhOcwkfpokmFHFE0iG6QwwiANqor5AAbLG3Ytby_wD7O4_9lOZyG0lFGjf7oFwLCpPvZT3Kt_xy2fC2zhLyxyyS3fVWELa3wtjVAAE1z0dV5SHOCIaZmI1b0Flgxzr_UWsDYJQSInaBkukZ4LOJEx3f9XHXSz53QveESU_VXzB9JfuAh-JRP1Fii3Q6-cXHlKSDw4k_9v1OkA) (dark)
- [m0n0 paper](https://color.firefox.com/?theme=XQAAAAJoBAAAAAAAAABBqUqGk9nLKu4EqyfmYKFXYQQV2NY0VlM8bo3KWzUhfUgqBGMBgw41VyAvnztPQnbfZaeZIREscgcMVsdPFnnVf_xlU90pfuORhJgq4Md2XOO78ffvqDy0OV7j72EYo_VvuDBWvenYtb3ERCBdzslr0rnOhWW1aDOpJ1s4GmNWtCg4RTFLBUNzjtnv2jEHaMCfZzYwlIpVmo3e6JqqHFL2Nmpi5XMeyMCCgBGS2RQ9BFTFpZri6i9Q7Afkjf2b01Gkchg-5Hq0yVtnQEQVKCJEOS45gic1fbdpHMVv7ZVnkZx1SdGgjxJ4_jSHI9M25AW9wYmzGpFWdqCsx6eGX0VWHJo_M2Th797ujttPZV4WBCeaRTWxiTBPi317gtefOkakz14UdOMqn8gs0bmwU3ciFojSi5-7yZg36R32Nr-Mppg-XdcrBaFKEwPBe_RmD7ghwO2KbFRWSPiyza0MxinOcYy7rlgnJGjVCsf9z2bs2jrIQ5eBE2T93dVpzAc8TLi__zTQTQA) (light)

Opt out of the prompt with `export M0N0_PROMPT=0` or `touch ~/.config/m0n0/no-prompt`. Recolour your terminal with `m0n0-palette ink`, `paper` or `reset`. Choosing another global theme puts your own fonts, widget style, sound theme, Konsole profile and desktop and lock screen wallpapers back. `sudo apt purge 'm0n0*'` restores the rest.

Status: 0.2.8 is tested on Kubuntu 26.04 (Plasma 6.6) and Ubuntu Server 24.04. Known gaps: icons m0n0 does not draw (actions, most status icons, apps outside a default Kubuntu install) come from Breeze; snap apps other than Firefox bring their own icon.

```
>m0n0_                                       002 / QUESTIONS
```

**Does m0n0 work on Ubuntu with GNOME?** Only `m0n0-server` (login dashboard, prompt, `m0n0-palette`), which works on any Ubuntu. The desktop theme is built for KDE Plasma 6, as on Kubuntu.

**Dark or light?** m0n0 ink is the dark global theme, m0n0 paper the light one. `m0n0-palette ink` or `paper` does the same for the 16 terminal colours.

**What does it need?** Kubuntu 26.04 or another system with Plasma 6 for the desktop packages; bash 5.1 or later for the prompt.

**Is it free?** Yes: MIT license, and both fonts are under the SIL Open Font License.

Contributors: [ry-ops](https://github.com/ry-ops).

License: [MIT](LICENSE). Fonts: [Titillium Web](https://fonts.google.com/specimen/Titillium+Web) and [IBM Plex Mono](https://fonts.google.com/specimen/IBM+Plex+Mono), both under the SIL Open Font License (see `design/fonts/`).
Design language inspired by the [NODE](https://n-o-d-e.net) zine; m0n0 uses none of its names, marks or artwork.
