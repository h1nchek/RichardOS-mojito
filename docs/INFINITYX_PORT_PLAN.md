# RichardOS on Project Infinity X — port plan

## Status

Migration branch: `infinityx-port`

Target base: Project Infinity X Android 17 (manifest branch `17`).

This document records the first source audit. It is not a claim that a ROM build, Settings APK, or device image has been compiled or tested.

## Upstream source layout

The Infinity X manifest includes its own project snippet, `snippets/infinity.xml`, on top of a LineageOS 24.0 default manifest. The snippet overrides key platform repositories, including:

- `frameworks/base`
- `packages/apps/Settings`
- `packages/apps/InfinitySuite`
- `packages/apps/Launcher3`
- `packages/apps/ThemePicker`
- `packages/apps/Updater`
- `packages/SystemUI` (verify exact manifest path before patching)
- `vendor/infinity`

The upstream Settings source is provided through the manifest's `lfs` remote (Gitea), not the ordinary GitHub remote. Porting a Settings patch must therefore be checked against the exact Infinity X Android 17 Settings source, not assumed compatible with LineageOS Settings.

## Existing Infinity X functionality to reuse

Do not duplicate functionality already supplied by Infinity X. Initial upstream review identifies:

- InfinitySuite as the existing customization entry point.
- Existing ThemePicker / Monet customizations, including palette controls.
- Existing SystemUI and lock-screen customization work.
- Existing updater and ROM-specific applications.
- Existing GameSpace project integration in the manifest.

The precise preference keys, fragment locations, APIs, and build targets must be confirmed from the synced Android 17 source before implementing integrations.

## RichardOS functionality to port

| RichardOS feature | Porting decision |
|---|---|
| RichardOS branding and product identity | Keep; adapt product makefiles and overlays to Infinity X |
| RichardOS Hub inside Settings | Keep the Hub identity, but integrate with InfinitySuite/Settings rather than creating a competing customization app |
| Monet palette presets | Reuse Infinity X / platform palette engine; add only RichardOS palette identity if API supports it |
| Status bar & Quick Settings | Map each control to existing Infinity X controls first; add only missing, supported options |
| Root & System diagnostics | Keep as read-only diagnostics; no root hiding, integrity spoofing, or security bypass |
| Lock Screen | Reuse native Infinity X lock-screen controls; add only missing RichardOS-specific options |
| Wallpapers and boot branding | Keep as RichardOS product overlays/assets, subject to build integration |
| Treble/GSI work | Re-audit independently against Infinity X Android 17 manifest; do not inherit Lineage-only assumptions |
| Device-specific mojito support | Keep isolated from universal GSI configuration |

## Port sequence

1. Pin the Infinity X Android 17 manifest and audit all included projects and revisions.
2. Sync or otherwise inspect the exact Infinity X Android 17 Settings, SystemUI, framework, vendor, and product source.
3. Inventory Infinity X features and map RichardOS controls to existing implementations.
4. Port RichardOS branding and product configuration.
5. Port the Hub as a RichardOS-branded navigation layer without duplicating InfinitySuite.
6. Port read-only diagnostics and only those controls not already exposed upstream.
7. Rebase build/CI checks and remove LineageOS-specific assumptions.
8. Build Settings and the ROM, then validate on a supported target before claiming functionality.

## Important constraints

- Do not patch the upstream Project Infinity X repositories directly; keep RichardOS changes in this repository or in RichardOS-owned forks.
- Preserve upstream copyright notices and add attribution for reused code.
- Check the applicable license in each source repository before copying or redistributing code.
- Keep each port isolated and reversible.
- A successful static audit is not a successful Android build or device test.
