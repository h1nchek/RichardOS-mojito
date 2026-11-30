#
# RichardOS universal ARM64 GSI product.
# Inherits the upstream LineageOS GSI and adds only RichardOS identity.
#

$(call inherit-product, device/generic/common/gsi_arm64.mk)

PRODUCT_NAME := richardos_gsi_arm64
PRODUCT_DEVICE := generic_arm64
PRODUCT_BRAND := RichardOS
PRODUCT_MODEL := RichardOS ARM64 GSI
PRODUCT_MANUFACTURER := RichardOS

PRODUCT_SYSTEM_PROPERTIES += \
    ro.richardos.device=gsi_arm64 \
    ro.richardos.version=0.9.0-pre-release \
    ro.richardos.codename=RichardOS \
    ro.richardos.build_type=UNOFFICIAL
