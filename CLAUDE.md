# m0n0: notes for Claude

m0n0 is a strictly monochrome, flat theme for Kubuntu (KDE Plasma 6) and Ubuntu Server, shipped as .deb packages. See README.md for the layout and ROADMAP.md for what is left.

## Versions: keep them current as work lands

`debian/changelog` is the source of truth. `tools/version.sh` shows the released and the next version.

- **Every change that reaches users gets a changelog bullet in the same commit.** That covers anything in a package and `install.sh`; site or docs changes worth announcing get one line too. Add it to the top entry when that entry says `UNRELEASED`.
- **If the top entry is already released**, open a new one above it first: the next patch version (or minor, for a new package or a big feature), distribution `UNRELEASED`, the same maintainer line and today's date. Copy the format of the entries below.
- **Do not bump the user-facing files by hand.** `install.sh` (`FALLBACK_VERSION`), `README.md`, `index.html` and `llms.txt` name the *released* version, because their download links must point at a GitHub release that exists. `tools/version.sh release` moves them all at once, at release time.
- **Run `tools/version.sh check` before committing** anything that touches those files. It fails if one names another version.

## Releasing

1. `tools/version.sh release`: dates the top changelog entry and moves every user-facing file to it.
2. `tools/build-deb.sh`, then `tools/test-deb.sh` (both need Docker).
3. `M0N0_SIGNING_KEY=<fingerprint> tools/apt-index.sh`: makes `dist/` an apt repository (`Packages`, `Release`, signed `InRelease`) and writes `SHA256SUMS` for every file. It needs the owner's private signing key, so the owner runs it.
4. Publish the GitHub release `vX.Y.Z` with **everything in `dist/`**, as a full release, not a pre-release: `m0n0-archive-keyring` points apt at `releases/latest/download/`, which skips pre-releases. The installer refuses files missing from `SHA256SUMS`. A Claude session cannot publish releases: the owner does this.
5. `tools/installer-screens.sh` so the screenshots in `docs/installer/` show the new version, then commit.

## Conventions

- Prose is plain and specific: say what changed and why, no hype.
- Keep the brand lowercase, `m0n0`, even in uppercase headings (`<span class="nm">` on the site).
- Real Ubuntu artifacts keep the name Ubuntu: the `ubuntu:24.04` Docker image, the stock "Welcome to Ubuntu" MOTD, Ubuntu's own packages. Kubuntu's `/etc/os-release` says "Ubuntu" too.
- If an installer screen changes, run `tools/installer-screens.sh` and update `docs/installer.md`.
