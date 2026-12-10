<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/m0n0-board-dark.svg">
  <img alt="m0n0 style board: a strictly monochrome, flat skin for Ubuntu Desktop and Server. Ink and paper palettes, a grayscale terminal palette, Titillium Web and IBM Plex Mono, line-art motifs, and mock-ups of GRUB, the Plymouth boot splash, the SSH login dashboard, the shell prompt and the GNOME top bar." src="assets/readme/m0n0-board-light.svg" width="100%">
</picture>

---

```
>m0n0_                                            000 / REPO
```

| Path | What |
|---|---|
| `design/style-board.html` | The style board, the source of truth. Live, with working copy buttons: **[ry-ops.github.io/m0n0](https://ry-ops.github.io/m0n0/)** |
| `server/` | `m0n0-server`: login dashboard, bash prompt, `m0n0-palette`, cached update counts. |
| `debian/` | Packaging. Stock MOTD parts are moved aside with dpkg diversions and come back on removal. |
| `tools/build-deb.sh` | Builds the `.deb` in an Ubuntu 24.04 container. Output: `dist/`. |
| `tools/test-deb.sh` | Install, remove and purge on a fresh Ubuntu 24.04; proves purge restores the system exactly. |
| `tools/build-readme-svg.py` | Regenerates the README image from the board (needs Google Chrome). |
| `lab/` | Ubuntu 24.04 over SSH with the real package installed: `lab/run.sh`, then `ssh -p 2222 user@localhost` (password `m0n0`). |

```
>m0n0_                                         001 / INSTALL
```

Install the latest release from GitHub ([v0.1.0](https://github.com/ry-ops/m0n0/releases/tag/v0.1.0), pre-release):

```sh
wget -q https://github.com/ry-ops/m0n0/releases/download/v0.1.0/m0n0-server_0.1.0_all.deb \
        https://github.com/ry-ops/m0n0/releases/download/v0.1.0/SHA256SUMS
sha256sum -c SHA256SUMS
sudo apt install ./m0n0-server_0.1.0_all.deb
```

Or build it yourself:

```sh
./tools/build-deb.sh
sudo apt install ./dist/m0n0-server_0.1.0_all.deb
```

Opt out of the prompt with `export M0N0_PROMPT=0` or `touch ~/.config/m0n0/no-prompt`. Recolour your terminal with `m0n0-palette ink`, `paper` or `reset`. `sudo apt purge m0n0-server` puts everything back.

Status: `m0n0-server` 0.1.0 works and is tested on Ubuntu 24.04. Desktop is next.

License: [MIT](LICENSE). Fonts: [Titillium Web](https://fonts.google.com/specimen/Titillium+Web) and [IBM Plex Mono](https://fonts.google.com/specimen/IBM+Plex+Mono), both under the SIL Open Font License (see `design/fonts/`).
Design language inspired by the [NODE](https://n-o-d-e.net) zine; m0n0 uses none of its names, marks or artwork.
