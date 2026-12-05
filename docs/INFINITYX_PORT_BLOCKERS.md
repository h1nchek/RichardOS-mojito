# RichardOS → Project Infinity X Android 17 port

## Current blockers

- RichardOS currently contains a LineageOS 24.0 device manifest, LineageOS build scripts, and a Settings patch pinned to LineageOS Settings APIs.
- Infinity X Android 17 uses its own manifest (ProjectInfinity-X/manifest, branch `17`) and its own Settings source remote. The upstream manifest routes `packages/apps/Settings` through the `lfs` remote (`https://gitea.com/projectInfinity-x`); GitHub-only source inspection cannot verify its Java/XML implementation.
- No public `mojito` device-tree repository was found in the ProjectInfinity-X GitHub organization search. Device support and buildability are unverified.

## Confirmed upstream manifest projects

The Infinity X Android 17 manifest snippet includes `packages/apps/Settings`, `packages/apps/InfinitySuite`, `packages/apps/ThemePicker`, `packages/apps/Updater`, `packages/apps/GameSpace`, `packages/SystemUI`, `frameworks/base`, and `vendor/infinity`.

## Immediate port rules

1. Do not run `scripts/build.sh` or `scripts/build-baseline.sh` for Infinity X; both initialize/build LineageOS.
2. Do not apply `patches/lineage/Settings/0001-settings-add-richardos-dashboard.patch` to Infinity X.
3. Preserve InfinitySuite as the existing customization app. RichardOS Hub must be a RichardOS-branded entry/extension, not a competing duplicate.
4. Keep mojito device configuration separate until an Infinity X-compatible device tree, kernel, vendor tree, and dependencies are verified.
5. Port only after the exact Infinity X Settings and SystemUI source is available locally; map existing preference implementations before writing new controls.

## Validation

Run after syncing Infinity X Android 17:

```bash
bash scripts/check-infinityx-source.sh /path/to/infinityx-source
```

This checks required project presence and Settings remote identity only. It does not prove API compatibility or a successful build.

## Next required source material

A synced Infinity X Android 17 checkout (or an accessible mirror of its Gitea Settings project) is required to port the RichardOS Hub patch safely. Until then, Settings code changes would be guesses.
