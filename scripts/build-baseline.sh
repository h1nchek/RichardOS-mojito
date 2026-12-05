#!/usr/bin/env bash
# Build a clean Project Infinity X Android 17 baseline for mojito.
# Run this before applying RichardOS branding or patchsets.
set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ANDROID_DIR="${1:-$HOME/android/richardos-mojito}"
DEFAULT_JOBS="$(nproc)"
if (( DEFAULT_JOBS > 8 )); then DEFAULT_JOBS=8; fi
JOBS="${JOBS:-$DEFAULT_JOBS}"

fail() { echo "ERROR: $*" >&2; exit 1; }

[[ "$JOBS" =~ ^[1-9][0-9]*$ ]] && (( JOBS <= 8 )) || fail "JOBS must be an integer from 1 to 8."
[[ "$(uname -s)" == Linux && "$(uname -m)" == x86_64 ]] || fail "Use a Linux x86_64 build host."
for tool in repo git git-lfs python3 sha256sum awk df; do
  command -v "$tool" >/dev/null 2>&1 || fail "Required tool is missing from PATH: $tool"
done

bash "$ROOT/scripts/check-build-deps.sh" baseline

ANDROID_DIR="$(realpath -m "$ANDROID_DIR")"
[[ -d "$ANDROID_DIR/.repo" ]] || fail "No repo checkout at $ANDROID_DIR."
[[ -f "$ANDROID_DIR/build/envsetup.sh" ]] || fail "Missing build/envsetup.sh; source sync is incomplete."
[[ -f "$ANDROID_DIR/device/xiaomi/mojito/infinity_mojito.mk" ]] || fail "Missing Infinity X product: device/xiaomi/mojito/infinity_mojito.mk."
[[ -f "$ANDROID_DIR/device/xiaomi/mojito/BoardConfig.mk" ]] || fail "Missing mojito BoardConfig.mk."
[[ -f "$ANDROID_DIR/device/xiaomi/sm6150-common/BoardConfigCommon.mk" ]] || fail "Missing SM6150 common BoardConfig."

# Verify that this checkout is based on Project Infinity X Android 17.
MANIFEST_CHECKOUT="$ANDROID_DIR/.repo/manifests"
[[ -d "$MANIFEST_CHECKOUT/.git" || -f "$MANIFEST_CHECKOUT/.git" ]] || fail "Missing manifest Git checkout."
MANIFEST_URL="$(git -C "$MANIFEST_CHECKOUT" config --get remote.origin.url || true)"
[[ "$MANIFEST_URL" == "https://github.com/ProjectInfinity-X/manifest" || "$MANIFEST_URL" == "git@github.com:ProjectInfinity-X/manifest.git" ]] ||
  fail "Manifest remote is not ProjectInfinity-X/manifest (found: ${MANIFEST_URL:-none})."
git -C "$MANIFEST_CHECKOUT" show-ref --verify --quiet refs/remotes/origin/17 ||
  fail "Manifest branch origin/17 is not present in the local manifest checkout."

# Fail before invoking Soong/Make if any device-critical source is absent.
REQUIRED_DEVICE_DIRS=(
  kernel/xiaomi/mojito
  vendor/xiaomi/mojito
  vendor/xiaomi/sm6150-common
)
for relative_path in "${REQUIRED_DEVICE_DIRS[@]}"; do
  [[ -d "$ANDROID_DIR/$relative_path" ]] || fail "Missing required device dependency: $relative_path"
done
[[ -f "$ANDROID_DIR/kernel/xiaomi/mojito/Makefile" ]] || fail "Kernel source is incomplete: kernel/xiaomi/mojito/Makefile is missing."
[[ -f "$ANDROID_DIR/vendor/xiaomi/mojito/BoardConfigVendor.mk" ]] || fail "Missing device vendor BoardConfigVendor.mk."
[[ -f "$ANDROID_DIR/vendor/xiaomi/mojito/mojito-vendor.mk" ]] || fail "Missing device mojito-vendor.mk."
[[ -f "$ANDROID_DIR/vendor/xiaomi/sm6150-common/BoardConfigVendor.mk" ]] || fail "Missing common vendor BoardConfigVendor.mk."
[[ -f "$ANDROID_DIR/vendor/xiaomi/sm6150-common/sm6150-common-vendor.mk" ]] || fail "Missing common sm6150-common-vendor.mk."

AVAILABLE_GB="$(df -BG "$ANDROID_DIR" | awk 'NR==2 {gsub(/G/,"",$4); print $4}')"
[[ -n "$AVAILABLE_GB" ]] || fail "Could not determine free disk space."
(( AVAILABLE_GB >= 80 )) || fail "At least 80 GB free is recommended; found ${AVAILABLE_GB} GB."
MEMORY_KB="$(awk '/MemTotal/ {print $2}' /proc/meminfo)"
MEMORY_GB=$(( MEMORY_KB / 1024 / 1024 ))
(( MEMORY_GB >= 32 )) || fail "At least 32 GB RAM is recommended; found ${MEMORY_GB} GB."

echo "Starting clean Project Infinity X Android 17 baseline: infinity_mojito-userdebug"
echo "No RichardOS branding, patches, or device-tree modifications will be applied."
cd "$ANDROID_DIR"
source build/envsetup.sh
lunch infinity_mojito-userdebug
m bacon -j"$JOBS"

OUT_DIR="$ANDROID_DIR/out/target/product/mojito"
[[ -d "$OUT_DIR" ]] || fail "Build returned without the expected output directory: $OUT_DIR"
mapfile -t PACKAGES < <(find "$OUT_DIR" -maxdepth 1 -type f -name '*.zip' -print | sort)
(( ${#PACKAGES[@]} > 0 )) || fail "Build completed but no ZIP package was found in $OUT_DIR."

echo
echo "Baseline package(s):"
for package in "${PACKAGES[@]}"; do sha256sum "$package"; done
echo "Baseline build finished. Review package target and checksum before any installation."
