import pathlib
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_manifest_dependencies import audit


class ManifestDependencyAuditTests(unittest.TestCase):
    def test_detects_missing_qualcomm_policy_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            local = root / "local.xml"
            upstream = root / "upstream.xml"
            local.write_text(
                '<manifest>'
                '<project name="android_device_qcom_sepolicy" path="device/qcom/sepolicy"/>'
                '</manifest>',
                encoding="utf-8",
            )
            upstream.write_text(
                '<manifest>'
                '<project name="LineageOS/android_packages_apps_Settings" path="packages/apps/Settings"/>'
                '</manifest>',
                encoding="utf-8",
            )
            errors = audit(local, [upstream])
            self.assertTrue(any("device/qcom/sepolicy_vndr" in error for error in errors))
            self.assertTrue(any("device/qcom/sepolicy" in error for error in errors))

    def test_rejects_unknown_extend_project_name_or_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            local = root / "local.xml"
            upstream = root / "upstream.xml"
            local.write_text(
                '<manifest><extend-project name="LineageOS/android_wrong" '
                'path="hardware/wrong"/></manifest>',
                encoding="utf-8",
            )
            upstream.write_text(
                '<manifest><project name="LineageOS/android_right" '
                'path="hardware/right"/></manifest>',
                encoding="utf-8",
            )
            errors = audit(local, [upstream])
            self.assertTrue(any("does not match" in error for error in errors))

    def test_local_manifest_uses_current_lineage24_qualcomm_refs(self):
        root = ET.parse(ROOT / "manifests/mojito-lineage24.xml").getroot()
        projects = {node.get("path"): node for node in root.findall("project")}
        extensions = {node.get("path"): node for node in root.findall("extend-project")}
        all_entries = {**projects, **extensions}
        expected = {
            "device/qcom/sepolicy": "refs/heads/lineage-24.0",
            "device/qcom/sepolicy_vndr": "refs/heads/lineage-24.0-legacy-um",
            "hardware/qcom-caf/bootctrl": "refs/heads/lineage-24.0-caf",
            "hardware/qcom-caf/common": "refs/heads/lineage-24.0",
            "hardware/qcom-caf/sm8150/audio": "refs/heads/lineage-24.0-caf-sm8150",
            "hardware/qcom-caf/sm8150/display": "refs/heads/lineage-24.0-caf-sm8150",
            "hardware/qcom-caf/sm8150/media": "refs/heads/lineage-24.0-caf-sm8150",
            "hardware/qcom-caf/wlan": "refs/heads/lineage-24.0-caf",
        }
        for path, revision in expected.items():
            with self.subTest(path=path):
                self.assertEqual(all_entries[path].get("revision"), revision)


if __name__ == "__main__":
    unittest.main()
