# RichardOS product configuration

This directory contains product-level RichardOS makefiles.

## Universal GSI

- Product: `richardos_gsi_arm64`
- Lunch target: `richardos_gsi_arm64-userdebug`
- Base product: `device/generic/common/gsi_arm64.mk`
- Configuration: `richardos_gsi.mk`

The GSI product adds RichardOS identity properties only. It does not inherit
the Redmi Note 10 branding layer and does not add Qualcomm, Xiaomi, kernel or
proprietary device dependencies.

## Redmi Note 10 port

`branding.mk` remains the separate mojito product identity layer. Include it
from the final `device/xiaomi/mojito` product makefile only after checking the
synced device tree and include order. It is not part of the universal GSI
product.
