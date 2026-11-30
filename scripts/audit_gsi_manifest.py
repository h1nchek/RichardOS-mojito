#!/usr/bin/env python3
"""Ensure the universal GSI local manifest contains only generic ARM64 sources."""
from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

EXPECTED = {
    ("LineageOS/android_device_generic_common", "device/generic/common"),
    ("device/generic/arm64", "device/generic/arm64"),
}


def parse(path: Path):
    try:
        return ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        raise ValueError(f"{path}: cannot parse XML: {exc}") from exc


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("local_manifest", type=Path)
    parser.add_argument("upstream_manifests", nargs="+", type=Path)
    args = parser.parse_args()

    try:
        local = parse(args.local_manifest)
        upstream = [parse(path) for path in args.upstream_manifests]
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    errors = []
    if local.tag != "manifest":
        errors.append("local GSI manifest root must be <manifest>")
    if local.findall("project"):
        errors.append("GSI manifest must not add standalone device/vendor projects")

    actual = set()
    for node in local.findall("extend-project"):
        name = node.get("name")
        path = node.get("path") or name
        if name and path:
            actual.add((name, path))
    if actual != EXPECTED:
        errors.append(
            "GSI manifest projects differ from the approved generic set: "
            f"expected {sorted(EXPECTED)}, got {sorted(actual)}"
        )

    upstream_projects = set()
    for root in upstream:
        for node in root.findall("project"):
            name = node.get("name")
            path = node.get("path") or name
            if name and path:
                upstream_projects.add((name, path))
    for item in sorted(EXPECTED):
        if item not in upstream_projects:
            errors.append(f"generic GSI dependency {item!r} is absent from upstream manifests")

    text = args.local_manifest.read_text(encoding="utf-8").lower()
    for forbidden in ("qualcomm", "qcom", "mojito", "sm6150", "xiaomi", "kernel/"):
        if forbidden in text:
            errors.append(f"GSI manifest contains forbidden device-specific reference: {forbidden}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("OK: GSI manifest is generic ARM64-only and matches LineageOS 24 upstream.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
