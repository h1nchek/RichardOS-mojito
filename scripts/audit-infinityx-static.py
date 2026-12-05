#!/usr/bin/env python3
"""Static audit for the RichardOS Project Infinity X mojito port.

This does not sync the Android tree or compile Android. It checks the local
manifest against the upstream Android 17 device trees and reports unresolved
kernel/vendor source dependencies separately from structural failures.
"""
from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

EXPECTED = {
    "device/xiaomi/mojito": ("device_xiaomi_mojito", "17"),
    "device/xiaomi/sm6150-common": ("device_xiaomi_sm6150-common", "17"),
}
REQUIRED_FILES = {
    "device": ("BoardConfig.mk", "device.mk", "infinity_mojito.mk"),
    "common": ("BoardConfigCommon.mk", "sm6150.mk"),
}
VENDOR_PATHS = (
    "vendor/xiaomi/mojito/mojito-vendor.mk",
    "vendor/xiaomi/sm6150-common/sm6150-common-vendor.mk",
)


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--device", required=True, type=Path)
    parser.add_argument("--common", required=True, type=Path)
    args = parser.parse_args()

    errors: list[str] = []
    warnings: list[str] = []

    try:
        root = ET.parse(args.manifest).getroot()
    except (OSError, ET.ParseError) as exc:
        fail(f"invalid local manifest: {exc}")
        return 1

    remotes = {node.get("name"): node.get("fetch", "") for node in root.findall("remote")}
    projects = {
        node.get("path") or node.get("name"): node
        for node in root.findall("project")
    }

    for path, (name, revision) in EXPECTED.items():
        project = projects.get(path)
        if project is None:
            errors.append(f"manifest is missing {path}")
            continue
        if project.get("name") != name:
            errors.append(f"{path}: expected repository {name}, got {project.get('name')!r}")
        if project.get("revision") != revision:
            errors.append(f"{path}: expected revision {revision}, got {project.get('revision')!r}")
        remote = remotes.get(project.get("remote", ""), "")
        if "Infinity-X-Devices" not in remote:
            errors.append(f"{path}: unexpected remote {remote!r}")

    for label, directory in (("device", args.device), ("common", args.common)):
        if not directory.is_dir():
            errors.append(f"upstream {label} checkout is missing: {directory}")
            continue
        for relative in REQUIRED_FILES[label]:
            if not (directory / relative).is_file():
                errors.append(f"upstream {label} tree is missing {relative}")

    device_mk = args.device / "device.mk"
    common_mk = args.common / "sm6150.mk"
    board_files = [args.device / "BoardConfig.mk", args.common / "BoardConfigCommon.mk"]
    source_values: list[str] = []
    for file in board_files:
        if not file.is_file():
            continue
        content = file.read_text(encoding="utf-8", errors="replace")
        source_values.extend(re.findall(r"^\s*TARGET_KERNEL_SOURCE\s*:?=\s*(\S+)", content, re.M))

    if "kernel/xiaomi/mojito" not in source_values:
        errors.append("TARGET_KERNEL_SOURCE does not resolve to kernel/xiaomi/mojito")
    else:
        warnings.append("kernel source is required at kernel/xiaomi/mojito, but no Android 17 kernel project is enabled in the local manifest")

    for file in (device_mk, common_mk):
        if not file.is_file():
            continue
        content = file.read_text(encoding="utf-8", errors="replace")
        for vendor_path in VENDOR_PATHS:
            if vendor_path in content:
                warnings.append(f"required vendor makefile is referenced: {vendor_path}")

    active_vendor_projects = [
        path for path in projects
        if path.startswith("vendor/xiaomi/mojito") or path.startswith("vendor/xiaomi/sm6150-common")
    ]
    if not active_vendor_projects:
        warnings.append("device/common vendor projects are not enabled in the local manifest; proprietary blobs remain unresolved")

    for message in errors:
        fail(message)
    for message in warnings:
        print(f"WARNING: {message}")

    if errors:
        return 1
    print("PASS: Infinity X mojito manifest and upstream device-tree structure are valid.")
    print("INFO: this is a static source audit, not an Android compile or boot test.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
