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
2. `tools/installer-screens.sh`, so the screenshots in `docs/installer/` show the new version. They go in the same commit: CI fails if they are out of date.
3. Commit on a branch `release/X.Y.Z` and push it. The `packages` workflow (`.github/workflows/packages.yml`) builds and tests the packages and attaches every `.deb` and a `SHA256SUMS` to a draft pre-release `vX.Y.Z`; each push to the branch replaces the draft. Locally, `tools/build-deb.sh` and `tools/test-deb.sh` do the same (both need Docker).
4. Publish the draft `vX.Y.Z` on GitHub, then merge the branch. The installer refuses files missing from `SHA256SUMS`. A Claude session cannot publish releases: the owner does this.

## Conventions

- Prose is plain and specific: say what changed and why, no hype.
- Keep the brand lowercase, `m0n0`, even in uppercase headings (`<span class="nm">` on the site).
- Real Ubuntu artifacts keep the name Ubuntu: the `ubuntu:24.04` Docker image, the stock "Welcome to Ubuntu" MOTD, Ubuntu's own packages. Kubuntu's `/etc/os-release` says "Ubuntu" too.
- If an installer screen changes, run `tools/installer-screens.sh`, commit the images and update `docs/installer.md`. CI (`installer-screens` job) fails if the images are out of date.
