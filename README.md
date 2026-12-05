<div align="center">

<img src="vendor/richardos/branding/richardos-lion.svg" alt="RichardOS lion emblem" width="180" />

# RichardOS

**An Android 17 ROM project based on Project Infinity X**

`mojito` · Redmi Note 10 · Snapdragon 678 · ARM64

*Your Android. Your rules.*

</div>

> **Build status — bring-up preparation.** The repository has been switched to an Infinity X Android 17 development track on the `infinityx-port` branch. The local device manifest, static source audit, overlay validator, and GitHub Actions workflow are prepared. **No successful Android build, flashable ZIP, or device boot has been produced or verified.**

## Current status

| Area | Status |
|---|---|
| Project base | Project Infinity X, Android 17 (`17`) |
| Target | `infinity_mojito-userdebug` |
| Local device manifest | Prepared: `manifests/infinityx-mojito.xml` |
| Device trees | Upstream mojito and SM6150-common branch `17` confirmed |
| Static CI | Configured for manifest, source-layout, overlay, Python and shell checks |
| Kernel | **Blocker:** no verified Android 17-compatible mojito kernel source/branch |
| Vendor blobs | **Blocker:** device and common vendor sources are not yet verified for this base |
| Settings customization | Not rebased; existing patch targets LineageOS 24.0 and must not be applied to Infinity X as-is |
| Full ROM build | Not run |
| Redmi Note 10 boot test | Not run |

Static CI checks repository structure and selected source metadata. It cannot establish that kernel, vendor blobs, device trees, and the Android 17 platform compile together.

## Project direction

RichardOS aims for a coherent **Material You** experience with a graphite-and-gold visual identity, system-level branding, curated wallpapers, and an integrated Settings hub.

The current engineering target is the Redmi Note 10 (`mojito`) on Project Infinity X Android 17. The immediate milestone is to establish a clean, unmodified Infinity X device baseline before applying RichardOS customizations.

## Device

| Property | Target |
|---|---|
| Device | Xiaomi Redmi Note 10 4G |
| Codename | `mojito` |
| SoC | Qualcomm Snapdragon 678 (SM6150 family) |
| Architecture | ARM64 |
| ROM base | Project Infinity X |
| Android version | 17 |
| Build target | `infinity_mojito-userdebug` |

## Repository layout

- `manifests/infinityx-mojito.xml` — local manifest for the verified mojito and SM6150-common device trees.
- `scripts/` — source audits, dependency checks, and build helpers.
- `tests/` — tests for repository helper scripts.
- `.github/workflows/infinityx-static-audit.yml` — static CI for the Infinity X port branch.
- `docs/` — port blockers, bring-up notes, design and branding documentation.
- `vendor/richardos/` — RichardOS product configuration, branding, overlays and wallpaper assets.
- `patches/lineage/Settings/` — legacy experimental patch; it still targets LineageOS and is not currently part of the Infinity X build.

## Static checks

The Infinity X static audit workflow checks the local manifest and upstream device-tree layout, runs the overlay XML validator, compiles Python scripts, performs shell syntax checks, and runs whitespace validation.

These checks are useful for catching repository-level mistakes before a build host is available. A passing workflow is **not** a successful ROM build and does not validate binary compatibility of kernel or vendor components.

## Build preparation

A Linux x86_64 build host is required. The current documented planning baseline is at least 8 CPU threads, 32 GB RAM, and 350 GB of free SSD space before source sync. Actual space requirements can vary with build output and caches.

Initialize the Project Infinity X Android 17 source tree and add the local device manifest:

```bash
mkdir -p "$HOME/android/richardos-mojito"
cd "$HOME/android/richardos-mojito"

repo init -u https://github.com/ProjectInfinity-X/manifest -b 17 --git-lfs --no-clone-bundle
mkdir -p .repo/local_manifests
cp /path/to/RichardOS-mojito/manifests/infinityx-mojito.xml \
  .repo/local_manifests/richardos-mojito.xml

repo sync -j4 --fail-fast
```

Replace `/path/to/RichardOS-mojito` with the actual local clone path. Do not start a build until the kernel and both device-specific and common vendor source directories have been resolved and checked for Android 17 compatibility.

The baseline helper is intended to build the unmodified device target first:

```bash
JOBS=4 bash scripts/build-baseline.sh "$HOME/android/richardos-mojito"
```

It verifies the Project Infinity X manifest checkout, required device/kernel/vendor paths, build dependencies and host resources before invoking:

```bash
source build/envsetup.sh
lunch infinity_mojito-userdebug
m bacon
```

**Current limitation:** the baseline helper deliberately stops when required kernel or vendor sources are missing. The current local manifest does not yet provide verified kernel or vendor projects, so a successful baseline build must not be assumed. Resolve those dependencies first, then run the helper and retain the complete build log.

## Next bring-up tasks

1. Identify and verify an Android 17-compatible `kernel/xiaomi/mojito` source.
2. Resolve compatible `vendor/xiaomi/mojito` and `vendor/xiaomi/sm6150-common` blobs.
3. Sync the complete source tree and run the baseline helper.
4. Fix compile-time issues revealed by the first real build.
5. Rebase and validate the Settings customization against the actual Infinity X source.
6. Integrate RichardOS branding and overlays, rebuild, then perform controlled device testing.

Until those steps are complete, this repository should be treated as **port preparation**, not as a release-ready ROM. Do not flash an image unless it has been built for the exact device, its checksum and installation procedure have been verified, and a backup is available.

## Licensing

Original scripts and documentation retain their applicable notices. Android platform code, device trees, kernel sources, and proprietary vendor files retain their upstream licenses and redistribution restrictions. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
