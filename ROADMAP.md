# Roadmap

What is left to do for m0n0, most urgent first. Items marked **you** need the repo owner: they are GitHub settings, accounts or hardware that a Claude session cannot reach. Tick them off as they are done.

## Now: needs you

- [ ] **Merge the installer-guide PR.** PR #2 was merged before its last two commits reached GitHub, so `main` is missing the installer polish and `docs/installer.md` with its screenshots. They are in a new PR.
- [ ] **Repo description.** It still says "Ubuntu Desktop". Repo page > ⚙️ next to **About** > Description:
  `Strictly monochrome, flat theme for Kubuntu and KDE Plasma 6: GRUB, Plymouth, SDDM, Plasma, Kvantum, icons, cursors, wallpapers, plus an Ubuntu Server MOTD and bash prompt. Ink and paper, 1px lines.`
- [ ] **Repo website link.** Same panel > Website: `https://ry-ops.github.io/m0n0/`
- [ ] **Repo topics.** Same panel > Topics:
  `kde kde-plasma plasma6 kubuntu ubuntu linux-theme monochrome minimalist global-theme kvantum-theme sddm-theme grub-theme plymouth-theme icon-theme cursor-theme motd bash-prompt deb-package dark-theme light-theme`
- [ ] **Social preview.** Settings > General > Social preview > upload `assets/social/m0n0-card.png` (1280 x 640).

Or, with the `gh` CLI signed in on your own machine, the first three in one go:

```sh
gh repo edit ry-ops/m0n0 \
  --description "Strictly monochrome, flat theme for Kubuntu and KDE Plasma 6: GRUB, Plymouth, SDDM, Plasma, Kvantum, icons, cursors, wallpapers, plus an Ubuntu Server MOTD and bash prompt. Ink and paper, 1px lines." \
  --homepage "https://ry-ops.github.io/m0n0/" \
  --add-topic kde,kde-plasma,plasma6,kubuntu,ubuntu,linux-theme,monochrome,minimalist,global-theme,kvantum-theme \
  --add-topic sddm-theme,grub-theme,plymouth-theme,icon-theme,cursor-theme,motd,bash-prompt,deb-package,dark-theme,light-theme
```

## Check on real hardware: you

The installer was tested on Ubuntu 24.04 with real installs of `m0n0-server` only. The screens below appear only on Kubuntu and have been seen only in dry runs.

- [ ] On Kubuntu 26.04, run `bash install.sh --dry-run` and step through every screen.
- [ ] Run `bash install.sh` for real and choose **Everything**. Check the **005 / Apply** question, then apply m0n0 ink and m0n0 paper in turn.
- [ ] Reboot: the SDDM login screen, the numbered GRUB menu and the Plymouth splash should all be m0n0.
- [ ] Run `bash install.sh` again and choose **Remove** while m0n0 ink is in use. Check that **004 / Global theme** switches away and your own fonts, widget style, sounds, Konsole profile and wallpaper come back, then that the stock boot menu and splash return after a reboot.
- [ ] Try **Choose** with only some parts, for example the boot menu alone.
- [ ] If anything differs from [`docs/installer.md`](docs/installer.md), open an issue or ask a Claude session to fix it.

## Search and answer engines: you, after the site is live

- [ ] Open [ry-ops.github.io/m0n0](https://ry-ops.github.io/m0n0/) and check the home page, the style board link and the install commands.
- [ ] Run the home page through Google's [Rich Results Test](https://search.google.com/test/rich-results): it should find the software application and the FAQ.
- [ ] Paste the home page link into Slack, Discord or Mastodon and check that the share card shows.
- [ ] Add the site to [Google Search Console](https://search.google.com/search-console) as a URL-prefix property (`https://ry-ops.github.io/m0n0/`), verify it with the HTML-file or meta-tag method, and submit `https://ry-ops.github.io/m0n0/sitemap.xml`. GitHub Pages only serves `robots.txt` at the account root, so the sitemap has to be submitted by hand.
- [ ] Optionally, do the same in [Bing Webmaster Tools](https://www.bing.com/webmasters), which also feeds several AI answer engines.

## Every release: you, with or without a Claude session

The version is written into several files. Bump them all together:

- [ ] `debian/changelog`: a new entry.
- [ ] `install.sh`: `FALLBACK_VERSION`, used when GitHub cannot be reached.
- [ ] `README.md`: the release link, the install commands, the build command and the status line.
- [ ] `index.html`: `softwareVersion`, `downloadUrl`, both install commands and the two FAQ answers that name the version.
- [ ] `llms.txt`: "Current release".
- [ ] Build with `tools/build-deb.sh`. Test the server package with `tools/test-deb.sh`.
- [ ] Publish the GitHub release as `vX.Y.Z` with **every** `.deb` and a `SHA256SUMS` that lists every file. The installer refuses any file that is not in `SHA256SUMS`.
- [ ] If an installer screen changed, run `tools/installer-screens.sh` and commit the new images.
- [ ] Run `bash install.sh --update` on a machine with the previous release.

## Next

- [ ] **An apt repository, so m0n0 updates itself.** Today m0n0 updates only when someone reruns the installer. A Launchpad PPA (needs a Launchpad account and a signing key) would let `apt upgrade` deliver new releases. The installer could then add the PPA instead of downloading `.deb` files.
- [ ] **A first stable release.** Every release so far is a pre-release. GitHub's "latest release" link skips pre-releases, so `releases/latest` shows nothing yet. Once the Kubuntu checks above pass, mark one stable.
- [ ] **Continuous integration.** The repo has no GitHub Actions. A workflow could run `shellcheck` on `install.sh`, build the packages, run `tools/test-deb.sh`, and check that `tools/installer-screens.sh` leaves the screenshots unchanged.
- [ ] **Desktop package tests.** Nothing in the repo tests `m0n0-plasma`, `m0n0-grub-theme` or `m0n0-plymouth-theme`; "tested on Kubuntu 26.04" means tested by hand. A test like `tools/test-deb.sh` for install, remove and purge of the desktop packages in a Kubuntu container would cover them.
- [ ] **Commit authorship (optional).** Two commits merged in PR #1 are authored "Claude", with no co-author. Rewriting `main` to change that would break everyone's clones, so the suggestion is to leave them. Later commits list ry-ops as co-author.

## Done

- [x] Kubuntu everywhere the product is described; real Ubuntu references (Docker image, stock MOTD) kept.
- [x] README checked against the repo.
- [x] Style board: the Plasma panel in place of the GNOME top bar.
- [x] Website home page, share card, sitemap, `llms.txt`, structured data.
- [x] `install.sh`, tested with real installs of `m0n0-server` on Ubuntu 24.04.
- [x] `docs/installer.md` with generated screenshots (in the open PR).
