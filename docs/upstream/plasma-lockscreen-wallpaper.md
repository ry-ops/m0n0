# Proposal: global themes set the lock screen wallpaper

A change m0n0 would like in KDE Plasma, so that a global theme can name the wallpaper the lock screen draws. Status: **submitted 2026-12-12**: bug [530231](https://bugs.kde.org/show_bug.cgi?id=530231), merge request [plasma-workspace!7571](https://invent.kde.org/plasma/plasma-workspace/-/merge_requests/7571) (commit `18e0abe`, on master `f968ce2a16`, author Ryan Dahlberg). The patch is [`plasma-lockscreen-wallpaper.patch`](plasma-lockscreen-wallpaper.patch).

## The problem

Apply m0n0 ink or m0n0 paper and lock the screen (Meta+L): the lock screen has m0n0's colours, Plasma style and fonts, but Kubuntu's wallpaper. Every other screen, from GRUB to the desktop, is m0n0.

Plasma 6 gives a global theme no way to change that:

- **The lock screen UI is not the theme's.** kscreenlocker loads it from the shell package (`org.kde.plasma.desktop`), not the look-and-feel package. KDE moved it on purpose in kscreenlocker commit `ddbe4153` (April 2024, Plasma 6.1): *"The screenlocker UI is very security-sensitive and can't be trusted to come from the store … In the long term we'll remove everything that is "code" from the lnf package, which will become a pure pool of settings."* m0n0 agrees with that and does not ask to undo it.
- **The lock screen wallpaper is a separate setting.** It lives in `kscreenlockerrc` under `[Greeter][Wallpaper][org.kde.image][General] Image`. A global theme's `defaults` file can name the desktop wallpaper (`[Wallpaper] Image=`) but nothing reads a lock screen one, so `KLookAndFeelManager` (plasma-workspace, `libklookandfeel/`) never writes it.

So the lock screen keeps whatever the distribution set. Themes that care, m0n0 included, write `kscreenlockerrc` from a login script. That works, but each theme reinvents it, and it ignores the Global Theme page's "Choose what to apply" options.

## What we propose

A wallpaper is a setting, not code, so it belongs in the "pool of settings" KDE describes. Let a theme name it in `contents/defaults`:

```ini
[kscreenlockerrc][Greeter][Wallpaper][org.kde.image][General]
Image=m0n0
```

- **The value** is a wallpaper package or file name, looked up in the `wallpapers` directories the same way as the desktop `[Wallpaper] Image` entry, or an absolute path or URL. A name that matches nothing is ignored.
- **Applying the theme** writes it to `kdedefaults/kscreenlockerrc`, with `[Greeter] WallpaperPlugin=org.kde.image`, through `writeNewDefaults()`, the same path the splash screen, icons and cursors take. In Apply mode the user's own value is reverted so the theme's takes effect; choosing another theme replaces it the same way.
- **The user decides.** A new content flag, `LockScreenWallpaper`, sits with the other appearance settings. The Global Theme page shows a "Lock Screen Wallpaper" checkbox under "Choose what to apply" for themes that provide one, ticked by default. `plasma-apply-lookandfeel` applies it too.
- **Nothing changes for existing themes.** A theme without the entry leaves the lock screen wallpaper alone.

## The patch

[`plasma-lockscreen-wallpaper.patch`](plasma-lockscreen-wallpaper.patch), made against plasma-workspace master at `afebb3a` (2026-12-11). It touches:

| File | Change |
|---|---|
| `libklookandfeel/klookandfeelmanager.h` | `LockScreenWallpaper = 1 << 9` content flag; `setLockScreenWallpaper()` |
| `libklookandfeel/klookandfeelmanager.cpp` | Detect the entry in `packageContents()`; resolve and write it in `save()` |
| `kcms/lookandfeel/ui/MoreOptions.qml` | "Lock Screen Wallpaper" checkbox |
| `libklookandfeel/autotests/` | `testLockScreenWallpaper`, a `testPackageContents` check, test theme entry |

Open questions before submitting:

- **Tested on master.** On 2026-12-12 the patch applied cleanly, unchanged, to master `f968ce2a16` in a KDE neon unstable container (Qt 6.12), built, and passed `lookandfeelmanagertest`, `Fonts` assertion included.
- **Tested on 6.6.7.** On 2026-12-11 it was backported to `v6.6.7` and built on Kubuntu 26.04. The backport needed two small conflict fixes: 6.6.7 still has `setLatteLayout()`, and has no `testPackageContents`, so that test came along whole. `lookandfeelmanagertest` passes 12/12, including `testLockScreenWallpaper` and the new `LockScreenWallpaper` check. The test's `Fonts` assertion is a master-only check that needs master commit `0bf662dea2` (font detection fix), so it was left out on 6.6.7. Hands-on, on the same VM: with the patched `libklookandfeel`, `kcm_lookandfeel` and `plasma-apply-lookandfeel` installed and `Image=m0n0` added to m0n0 ink's `defaults`, `plasma-apply-lookandfeel -a io.github.ryops.m0n0.ink` wrote `WallpaperPlugin=org.kde.image` and `Image=file:///usr/share/wallpapers/m0n0` to `kdedefaults/kscreenlockerrc`, left the user's `kscreenlockerrc` untouched, and Meta+L showed the m0n0 wallpaper instead of Kubuntu's. In System Settings > Global Theme > "Choose what to apply", "Lock Screen Wallpaper" is listed under the appearance settings and ticked by default. With it unticked, applying m0n0 paper left `kdedefaults/kscreenlockerrc` as it was (a marker value, unchanged); with it ticked, applying m0n0 ink set it to the m0n0 wallpaper.
- **Bit 9** of `ContentFlags` was `LockScreen` until Marco Martin's `3f30472bc` ("Move lockscreen in Shell package", April 2024) removed it. Reusing it for `LockScreenWallpaper` fits the meaning, but say so in the merge request so reviewers can ask for a fresh bit instead.
- **Commit author.** The patch names ry-ops with a GitHub no-reply address. KDE expects a real name and email; the email for the merge request is `ryan@ry-ops.dev`.

## Submitting it

KDE takes changes as merge requests on invent.kde.org (GitLab, not GitHub) and feature requests on bugs.kde.org. Both need a KDE Identity account.

1. **Build and test.** Build plasma-workspace with kde-builder or in a KDE neon unstable VM, apply the patch, run `ctest -R lookandfeelmanagertest`, then check by hand: add the entry to a theme's `defaults`, apply it, lock the screen; apply it again with the checkbox unticked and check nothing changes.
2. **File the bug** at bugs.kde.org: product *systemsettings*, component *kcm_lookandfeel*, severity *wishlist*, summary "Global themes cannot set the lock screen wallpaper". Use *The problem* above, with steps: apply a global theme that ships a wallpaper, press Meta+L, see the old lock screen wallpaper.
3. **Open the merge request.** Fork plasma/plasma-workspace on invent.kde.org, then:

   ```sh
   git clone https://invent.kde.org/<you>/plasma-workspace.git && cd plasma-workspace
   git switch -c work/lnf-lockscreen-wallpaper
   git am /path/to/m0n0/docs/upstream/plasma-lockscreen-wallpaper.patch
   git commit --amend --reset-author   # add "FEATURE: <bug number>" and "FIXED-IN: 6.9.0"
   git push -u origin work/lnf-lockscreen-wallpaper
   ```

   Title: *libklookandfeel: let global themes set the lock screen wallpaper*. Description: *What we propose* above, the bug number, and the test plan from step 1.

## When it lands

Add the entry to both m0n0 global themes' `contents/defaults`, with `Image=m0n0`. Keep the lock screen code in `m0n0-plasma-sync` for Plasma versions without the change, and skip it where Plasma applies the entry itself.
