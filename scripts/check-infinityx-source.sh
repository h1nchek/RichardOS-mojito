#!/usr/bin/env bash
# Guard a synced Project Infinity X Android 17 checkout before RichardOS porting.
set -Eeuo pipefail

ANDROID_DIR="${1:-}"
fail() { echo "ERROR: $*" >&2; exit 1; }
[[ -n "$ANDROID_DIR" ]] || fail "Usage: $0 /path/to/infinityx-source"
[[ -d "$ANDROID_DIR/.repo" ]] || fail "Not an Android repo checkout: $ANDROID_DIR"
[[ -f "$ANDROID_DIR/build/envsetup.sh" ]] || fail "Missing build/envsetup.sh; source sync incomplete"
MANIFEST="$ANDROID_DIR/.repo/manifest.xml"
[[ -f "$MANIFEST" ]] || fail "Missing resolved .repo/manifest.xml"
python3 - "$MANIFEST" <<'PY'
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
manifest = Path(sys.argv[1])
try:
    root = ET.parse(manifest).getroot()
except (OSError, ET.ParseError) as exc:
    print(f"ERROR: cannot parse resolved manifest: {exc}", file=sys.stderr)
    raise SystemExit(1)
projects = {p.get("path") or p.get("name"): p for p in root.findall("project")}
required = ("packages/apps/Settings", "packages/apps/InfinitySuite", "packages/SystemUI", "frameworks/base", "vendor/infinity")
errors = [f"missing manifest project {path}" for path in required if path not in projects]
root_dir = manifest.parent.parent
errors += [f"missing synced source directory {path}" for path in required if not (root_dir / path).exists()]
settings = projects.get("packages/apps/Settings")
if settings is not None:
    remotes = {r.get("name"): r.get("fetch", "") for r in root.findall("remote")}
    fetch = remotes.get(settings.get("remote", ""), "")
    if "gitea.com/projectInfinity-x" not in fetch:
        errors.append(f"unexpected Settings remote: {fetch!r}")
if errors:
    for error in errors: print(f"ERROR: {error}", file=sys.stderr)
    raise SystemExit(1)
print("OK: required Infinity X Android 17 projects are present")
PY
echo "INFO: this preflight does not validate Java APIs or build compatibility."
echo "INFO: do not apply patches/lineage/Settings to this checkout."
