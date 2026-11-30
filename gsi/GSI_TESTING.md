# RichardOS 0.9.0 GSI — prototype and tester intake

The first universal prototype is based on **LineageOS 24.0 / Android 17**, using
the upstream generic ARM64 GSI product. The local manifest is intentionally
device-neutral: it adds only the generic ARM64 product repositories and does
not sync Qualcomm, Xiaomi, kernel or proprietary device trees.

## Source manifest

Use `manifests/richardos-gsi.xml` as a local manifest alongside the standard
LineageOS `lineage-24.0` manifest. It enables the generic common GSI product
and the matching AOSP generic ARM64 definitions.

The separate `manifests/mojito-lineage24.xml` remains for the Redmi Note 10
device port. Do not combine the two local manifests for the universal GSI
prototype.

## Product target

The RichardOS product is registered by
`vendor/richardos/gsi/AndroidProducts.mk` and defined in
`vendor/richardos/config/richardos_gsi.mk`. It inherits the upstream
`device/generic/common/gsi_arm64.mk` product and adds RichardOS identity
properties only.

The registered lunch target is:

```text
richardos_gsi_arm64-userdebug
```

The build helper links this repository's `vendor/richardos` directory into
the Android source tree before invoking the product build.

## Status

- Source manifest: prepared; CI validates it against LineageOS 24 upstream.
- Product definition: prepared; CI checks the inherited upstream GSI contract.
- Image: not built yet.
- Device compatibility: not established.
- No installable RichardOS image is currently available.

## Tester intake

This page collects compatibility information for the experimental 0.9.0 GSI
track. It is not an installation guide.

### Device information

Record only information needed to assess compatibility:

- Manufacturer and exact model number
- Device codename, if known
- Android version and current vendor build version
- CPU/userspace architecture, if already known
- Whether the manufacturer documents Project Treble support
- Whether this is a spare test device (not a daily-use phone)

Mark unknown values as unknown; do not guess. A 64-bit processor alone does
not establish GSI compatibility.

### Test stages

- Stage 0 — interest and intake: collect device details only.
- Stage 1 — compatibility review: maintainers assess the device as a possible candidate.
- Stage 2 — internal validation: maintainers verify an actual build and its release notes.
- Stage 3 — limited pre-release feedback: testers report against a named 0.9.0-pre.N build and checksum, once one exists.

Do not ask testers to change device security settings, erase data or modify
their phones during intake. Any future real-device test needs informed adult
oversight and a device-specific recovery plan.

### Bug report checklist

- Exact RichardOS build identifier and checksum (once published)
- Exact device model/codename
- Android and vendor build versions
- Expected behaviour and actual behaviour
- Reproduction frequency
- Screenshot or redacted log excerpt

Remove phone numbers, account names, email addresses, serial numbers, IMEI,
precise location and other personal identifiers before sharing logs.

### Known limitations

- A GSI does not include every manufacturer's hardware customization.
- Camera, fingerprint, NFC, mobile data, VoLTE, audio and sensors may vary by device.
- One device passing a test does not prove compatibility with another device.
- A bug is not fixed until the fix is present in a named build and verified.
