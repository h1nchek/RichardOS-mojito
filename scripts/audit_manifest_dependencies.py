#!/usr/bin/env python3
"""Verify mojito manifest dependencies and Qualcomm refs against LineageOS 24."""
from __future__ import annotations

import argparse
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REQUIRED_LOCAL_PATHS = {
    "device/qcom/sepolicy",
    "device/qcom/sepolicy_vndr",
    "hardware/xiaomi",
    "hardware/qcom-caf/bootctrl",
    "hardware/qcom-caf/common",
    "hardware/qcom-caf/sm8150/audio",
    "hardware/qcom-caf/sm8150/display",
    "hardware/qcom-caf/sm8150/media",
    "hardware/qcom-caf/wlan",
    "vendor/qcom/opensource/usb",
    "vendor/qcom/opensource/dataservices",
    "vendor/qcom/opensource/commonsys-intf/display",
    "vendor/qcom/opensource/display",
    "vendor/qcom/opensource/interfaces",
}

# These are the exact revisions assigned by LineageOS' lineage-24.0
# default.xml + snippets/lineage.xml for the corresponding Qualcomm projects.
# The sepolicy_vndr checkout is intentionally rooted one directory higher than
# the upstream snippet path because the SM6150 device tree includes
# device/qcom/sepolicy_vndr/SEPolicy.mk directly.
QUALCOMM_PROJECTS = {
    "device/qcom/sepolicy": (
        "android_device_qcom_sepolicy", "device/qcom/sepolicy", "lineage-24.0"
    ),
    "device/qcom/sepolicy_vndr": (
        "android_device_qcom_sepolicy_vndr",
        "device/qcom/sepolicy_vndr/legacy-um",
        "lineage-24.0-legacy-um",
    ),
    "hardware/qcom-caf/bootctrl": (
        "LineageOS/android_hardware_qcom_bootctrl",
        "hardware/qcom-caf/bootctrl", "lineage-24.0-caf"
    ),
    "hardware/qcom-caf/common": (
        "LineageOS/android_hardware_qcom-caf_common",
        "hardware/qcom-caf/common", "lineage-24.0"
    ),
    "hardware/qcom-caf/sm8150/audio": (
        "LineageOS/android_hardware_qcom_audio",
        "hardware/qcom-caf/sm8150/audio", "lineage-24.0-caf-sm8150"
    ),
    "hardware/qcom-caf/sm8150/display": (
        "LineageOS/android_hardware_qcom_display",
        "hardware/qcom-caf/sm8150/display", "lineage-24.0-caf-sm8150"
    ),
    "hardware/qcom-caf/sm8150/media": (
        "LineageOS/android_hardware_qcom_media",
        "hardware/qcom-caf/sm8150/media", "lineage-24.0-caf-sm8150"
    ),
    "hardware/qcom-caf/wlan": (
        "LineageOS/android_hardware_qcom_wlan",
        "hardware/qcom-caf/wlan", "lineage-24.0-caf"
    ),
    "vendor/qcom/opensource/usb": (
        "LineageOS/android_vendor_qcom_opensource_usb",
        "vendor/qcom/opensource/usb", "lineage-24.0"
    ),
    "vendor/qcom/opensource/dataservices": (
        "LineageOS/android_vendor_qcom_opensource_dataservices",
        "vendor/qcom/opensource/dataservices", "lineage-24.0"
    ),
    "vendor/qcom/opensource/commonsys-intf/display": (
        "LineageOS/android_vendor_qcom_opensource_display-commonsys-intf",
        "vendor/qcom/opensource/commonsys-intf/display", "lineage-24.0"
    ),
    "vendor/qcom/opensource/display": (
        "LineageOS/android_vendor_qcom_opensource_display",
        "vendor/qcom/opensource/display", "lineage-24.0"
    ),
    "vendor/qcom/opensource/interfaces": (
        "LineageOS/android_vendor_qcom_opensource_interfaces",
        "vendor/qcom/opensource/interfaces", "lineage-24.0"
    ),
}


def load(path: Path):
    try:
        return ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        raise ValueError(f"{path}: cannot parse manifest: {exc}") from exc


def normalize_revision(value: str | None) -> str | None:
    if value is None:
        return None
    return value.removeprefix("refs/heads/").removeprefix("refs/tags/")


def audit(local_path: Path, upstream_paths: list[Path], verify_remote: bool = False) -> list[str]:
    errors: list[str] = []
    local = load(local_path)
    upstream_projects: dict[tuple[str, str], ET.Element] = {}
    upstream_by_name: dict[str, list[ET.Element]] = {}
    default_revision = None

    for upstream_path in upstream_paths:
        root = load(upstream_path)
        default = root.find("default")
        if default is not None and default.get("revision"):
            default_revision = default.get("revision")
        for project in root.findall("project"):
            name = project.get("name")
            path = project.get("path") or name
            if name and path:
                upstream_projects[(name, path)] = project
                upstream_by_name.setdefault(name.split("/")[-1], []).append(project)

    local_entries: dict[str, ET.Element] = {}
    for tag in ("project", "extend-project"):
        for node in local.findall(tag):
            path = node.get("path") or node.get("name")
            if path:
                local_entries[path] = node

    for extension in local.findall("extend-project"):
        name = extension.get("name")
        path = extension.get("path") or name
        if not name or not path:
            continue
        # The sepolicy vendor tree is deliberately relocated to the root expected
        # by the device tree; all other extensions must match name + path exactly.
        if path == "device/qcom/sepolicy_vndr":
            continue
        if (name, path) not in upstream_projects:
            errors.append(
                f"extend-project {name!r} at {path!r} does not match a project "
                "in the selected upstream manifest"
            )

    local_paths = set(local_entries)
    missing = sorted(REQUIRED_LOCAL_PATHS - local_paths)
    for path in missing:
        errors.append(f"required device dependency is absent from local manifest: {path}")

    verified_remote_refs: set[tuple[str, str]] = set()
    for local_path_name, (project_name, upstream_path, expected_branch) in QUALCOMM_PROJECTS.items():
        node = local_entries.get(local_path_name)
        if node is None:
            continue

        local_name = node.get("name", "")
        if local_name.split("/")[-1] != project_name.split("/")[-1]:
            errors.append(
                f"{local_path_name}: expected project {project_name!r}, got {local_name!r}"
            )

        expected_revision = f"refs/heads/{expected_branch}"
        actual_revision = node.get("revision")
        if actual_revision != expected_revision:
            errors.append(
                f"{local_path_name}: expected revision {expected_revision!r}, "
                f"got {actual_revision!r}"
            )

        upstream_candidates = upstream_by_name.get(project_name.split("/")[-1], [])
        upstream_project = next(
            (item for item in upstream_candidates if (item.get("path") or item.get("name")) == upstream_path),
            None,
        )
        if upstream_project is None:
            errors.append(
                f"{local_path_name}: matching upstream project {project_name!r} "
                f"at {upstream_path!r} is absent"
            )
        else:
            upstream_revision = upstream_project.get("revision") or default_revision
            if normalize_revision(upstream_revision) != expected_branch:
                errors.append(
                    f"{local_path_name}: expected upstream manifest revision "
                    f"{expected_branch!r}, got {upstream_revision!r}"
                )

        if verify_remote and (project_name, expected_branch) not in verified_remote_refs:
            repository = project_name.split("/")[-1]
            url = f"https://github.com/LineageOS/{repository}.git"
            try:
                result = subprocess.run(
                    ["git", "ls-remote", "--exit-code", "--heads", url,
                     f"refs/heads/{expected_branch}"],
                    check=False, capture_output=True, text=True, timeout=45,
                )
            except (OSError, subprocess.TimeoutExpired) as exc:
                errors.append(f"{local_path_name}: cannot verify upstream ref: {exc}")
            else:
                if result.returncode != 0 or not result.stdout.strip():
                    detail = result.stderr.strip() or "branch ref not found"
                    errors.append(
                        f"{local_path_name}: upstream ref {url} "
                        f"refs/heads/{expected_branch} is unavailable: {detail}"
                    )
            verified_remote_refs.add((project_name, expected_branch))

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("local_manifest", type=Path)
    parser.add_argument("upstream_manifests", nargs="+", type=Path)
    parser.add_argument(
        "--verify-remote-refs", action="store_true",
        help="use git ls-remote to verify every declared Qualcomm branch exists upstream",
    )
    args = parser.parse_args()
    try:
        errors = audit(args.local_manifest, args.upstream_manifests, args.verify_remote_refs)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("OK: local device dependencies match LineageOS 24 upstream names, paths and Qualcomm refs.")
    if args.verify_remote_refs:
        print(f"OK: all {len(QUALCOMM_PROJECTS)} Qualcomm branch refs exist on GitHub.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
