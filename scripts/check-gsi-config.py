#!/usr/bin/env python3
"""Validate RichardOS GSI metadata, product registration and upstream GSI contract."""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_text(path: Path, label: str, errors: list[str]) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        errors.append(f"cannot read {label}: {exc}")
        return ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream_product", nargs="?", type=Path)
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    args = parser.parse_args()

    errors: list[str] = []
    config_path = args.repo_root / "gsi" / "targets.json"
    try:
        data = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read GSI metadata: {exc}", file=sys.stderr)
        return 2

    checks = [
        (data.get("schema_version") == 1, "unsupported schema_version"),
        (data.get("status") == "preparation", "GSI status must remain preparation until a build is verified"),
        (data.get("platform", {}).get("name") == "LineageOS", "unexpected platform"),
        (data.get("platform", {}).get("branch") == "lineage-24.0", "unexpected platform branch"),
    ]
    target = data.get("target", {})
    checks.extend([
        (target.get("name") == "richardos_gsi_arm64", "unexpected RichardOS GSI product name"),
        (target.get("product_definition") == "vendor/richardos/config/richardos_gsi.mk", "unexpected RichardOS product definition path"),
        (target.get("base_product_definition") == "device/generic/common/gsi_arm64.mk", "unexpected upstream base product definition"),
        (target.get("architecture") == "arm64", "GSI architecture must be arm64"),
        (target.get("binder_bitness") == 64, "GSI binder bitness must be 64"),
        (target.get("variant") == "userdebug", "GSI build variant must remain userdebug"),
        (target.get("lunch_alias") == "richardos_gsi_arm64-userdebug", "unexpected or unverified lunch choice"),
        (data.get("device_specific") is False, "generic GSI must not include device-specific configuration"),
        (data.get("image_built") is False, "metadata must not claim an image was built"),
        (data.get("device_tested") is False, "metadata must not claim device testing"),
    ])
    errors.extend(message for passed, message in checks if not passed)

    catalog_path = args.repo_root / "gsi" / "compatibility-sources.json"
    try:
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"cannot read compatibility source catalog: {exc}")
    else:
        if catalog.get("schema_version") != 1:
            errors.append("unsupported compatibility source catalog schema")
        if catalog.get("target_platform") != "LineageOS lineage-24.0":
            errors.append("compatibility catalog target does not match the GSI platform")
        sources = catalog.get("sources")
        if not isinstance(sources, list) or not sources:
            errors.append("compatibility source catalog must contain at least one source")
        else:
            for source in sources:
                if source.get("integrated") is not False:
                    errors.append("compatibility source must remain review-only: " + str(source.get("name", "unnamed")))

    gsi_root = args.repo_root / "gsi"
    forbidden = re.compile(r"(?i)(?:mojito|sm6150|xiaomi|qualcomm|hardware/qcom|vendor/qcom)")
    if gsi_root.is_dir():
        for source in sorted(gsi_root.rglob("*")):
            if source.is_file() and source.suffix.lower() in {".json", ".mk", ".bp", ".xml", ".sh", ".py"}:
                try:
                    contents = source.read_text(encoding="utf-8")
                except (OSError, UnicodeError) as exc:
                    errors.append(f"cannot audit GSI source {source.relative_to(args.repo_root)}: {exc}")
                    continue
                if forbidden.search(contents):
                    errors.append(f"GSI source {source.relative_to(args.repo_root)} contains device-specific references")
    else:
        errors.append("GSI source directory is missing")

    product_path = args.repo_root / "vendor/richardos/config/richardos_gsi.mk"
    product = read_text(product_path, "RichardOS GSI product makefile", errors)
    for expression, message in [
        (r"(?m)^\$\(call inherit-product, device/generic/common/gsi_arm64\.mk\)\s*$", "RichardOS product must inherit upstream gsi_arm64.mk"),
        (r"(?m)^PRODUCT_NAME\s*:=\s*richardos_gsi_arm64\s*$", "RichardOS PRODUCT_NAME is incorrect"),
        (r"(?m)^PRODUCT_DEVICE\s*:=\s*generic_arm64\s*$", "RichardOS PRODUCT_DEVICE is incorrect"),
        (r"(?m)^PRODUCT_BRAND\s*:=\s*RichardOS\s*$", "RichardOS product brand is missing"),
        (r"ro\.richardos\.device=gsi_arm64", "RichardOS GSI device property is missing"),
    ]:
        if not re.search(expression, product):
            errors.append(message)

    registration_path = args.repo_root / "vendor/richardos/gsi/AndroidProducts.mk"
    registration = read_text(registration_path, "RichardOS GSI AndroidProducts.mk", errors)
    if "$(LOCAL_DIR)/../config/richardos_gsi.mk" not in registration or "richardos_gsi_arm64-userdebug" not in registration:
        errors.append("AndroidProducts.mk does not register the RichardOS GSI lunch target")

    if re.search(r"(?i)(?:mojito|sm6150|xiaomi|qualcomm|hardware/qcom|vendor/qcom)", product + registration):
        errors.append("RichardOS GSI product registration contains device-specific Qualcomm/Xiaomi references")

    if args.upstream_product:
        upstream = read_text(args.upstream_product, "upstream product definition", errors)
        for expression, message in [
            (r"(?m)^PRODUCT_NAME\s*:=\s*gsi_arm64\s*$", "upstream PRODUCT_NAME is not gsi_arm64"),
            (r"(?m)^PRODUCT_DEVICE\s*:=\s*generic_arm64\s*$", "upstream PRODUCT_DEVICE is not generic_arm64"),
            (r"core_64_bit\.mk", "upstream product does not inherit core_64_bit.mk"),
            (r"generic_system\.mk", "upstream product does not inherit generic_system.mk"),
            (r"gsi_system_ext\.mk", "upstream product does not inherit gsi_system_ext.mk"),
            (r"gsi_product\.mk", "upstream product does not inherit gsi_product.mk"),
            (r"gsi_release\.mk", "upstream product does not inherit gsi_release.mk"),
            (r"(?m)^PRODUCT_SOONG_DEFINED_SYSTEM_IMAGE\s*:=\s*android_gsi\s*$", "upstream system image definition is not android_gsi"),
            (r"(?m)^USE_SOONG_DEFINED_SYSTEM_IMAGE\s*:=\s*true\s*$", "upstream product does not enable the Soong-defined system image"),
        ]:
            if not re.search(expression, upstream):
                errors.append(message)

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    suffix = " and upstream product definition" if args.upstream_product else ""
    print(f"RichardOS GSI product{suffix}, metadata and source separation valid; build and device testing remain unclaimed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
