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
| `tools/build-readme-svg.py` | Regenerates the README image from the board: `./tools/build-readme-svg.py` (needs Google Chrome). |
| `lab/` | Docker test bed: Ubuntu 24.04 with the m0n0 login dashboard, prompt and `m0n0-palette`. Run `lab/run.sh`, then `ssh -p 2222 user@localhost` (password `m0n0`). |

Status: design and prototype. No `.deb` yet.

License: [MIT](LICENSE). Fonts: [Titillium Web](https://fonts.google.com/specimen/Titillium+Web) and [IBM Plex Mono](https://fonts.google.com/specimen/IBM+Plex+Mono), both under the SIL Open Font License (see `design/fonts/`).
Design language inspired by the [NODE](https://n-o-d-e.net) zine; m0n0 uses none of its names, marks or artwork.
