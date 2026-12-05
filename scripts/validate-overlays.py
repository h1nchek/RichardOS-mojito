#!/usr/bin/env python3
"""Validate RichardOS source-resource overlays without invoking AAPT2."""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path("vendor/richardos/overlay")


def resource_name(element: ET.Element) -> tuple[str, str] | None:
    name = element.get("name")
    if element.tag == "item":
        kind = element.get("type")
    elif element.tag == "public":
        kind = element.get("type")
    else:
        kind = element.tag
    if name and kind:
        return kind, name
    return None


def main() -> int:
    if not ROOT.is_dir():
        print(f"INFO: {ROOT} does not exist; overlay validation skipped.")
        return 0

    errors: list[str] = []
    xml_files = sorted(ROOT.rglob("*.xml"))
    resources: dict[Path, dict[tuple[str, str], Path]] = defaultdict(dict)
    checked = 0
    manifests = 0

    for path in xml_files:
        try:
            root = ET.parse(path).getroot()
        except (ET.ParseError, OSError) as exc:
            errors.append(f"{path}: invalid XML: {exc}")
            continue
        checked += 1

        if path.name == "AndroidManifest.xml":
            manifests += 1
            overlay_nodes = root.findall(".//{http://schemas.android.com/apk/res/android}overlay")
            for overlay in overlay_nodes:
                target = overlay.get("{http://schemas.android.com/apk/res/android}targetPackage")
                if not target or not target.strip():
                    errors.append(f"{path}: <overlay> is missing android:targetPackage")

        if path.parent.name != "values":
            continue

        # Each resource overlay subtree is treated as a separate target package.
        package_root = path.parents[3] if len(path.parents) > 3 else path.parent
        for element in root:
            key = resource_name(element)
            if key is None:
                continue
            previous = resources[package_root].get(key)
            if previous is not None:
                errors.append(
                    f"duplicate resource {key[0]}/{key[1]} in {package_root}: "
                    f"{previous} and {path}"
                )
            else:
                resources[package_root][key] = path

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"PASS: parsed {checked}/{len(xml_files)} XML files under {ROOT}")
    total_resources = sum(len(items) for items in resources.values())
    print(f"PASS: checked {total_resources} named values resources for duplicates")
    if manifests == 0:
        print("INFO: no overlay AndroidManifest.xml found; targetPackage checks are not applicable.")
    else:
        print(f"PASS: inspected {manifests} overlay manifest(s) for targetPackage declarations")
    print("INFO: source-resource overlay validation is not an AAPT2 build.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
