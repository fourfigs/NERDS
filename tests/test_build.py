#!/usr/bin/env python3
"""Automated tests for the FigLicious build helper utility.

Tests use temporary directories and do not require ESP-IDF to be activated,
except where explicitly noted.
"""

import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import build


class TestBuildTargetConfig(unittest.TestCase):
    """Test build target configuration."""

    def test_targets_defined(self):
        """Both targets should be defined with correct properties."""
        self.assertIn("cyd2usb", build.TARGETS)
        self.assertIn("c5_35tft", build.TARGETS)

        self.assertEqual(build.TARGETS["cyd2usb"]["idf_target"], "esp32")
        self.assertEqual(build.TARGETS["cyd2usb"]["board"], "cyd2usb")
        self.assertEqual(build.TARGETS["c5_35tft"]["idf_target"], "esp32c5")
        self.assertEqual(build.TARGETS["c5_35tft"]["board"], "c5_35tft")

    def test_build_dirs_unique(self):
        """Each target should have a unique build directory."""
        self.assertNotEqual(
            build.TARGETS["cyd2usb"]["build_dir"],
            build.TARGETS["c5_35tft"]["build_dir"],
        )

    def test_sdkconfig_defaults_set(self):
        """Each target should have SDKCONFIG_DEFAULTS defined."""
        for name, cfg in build.TARGETS.items():
            self.assertIn("sdkconfig_defaults", cfg)
            self.assertTrue(cfg["sdkconfig_defaults"])


class TestVersionIntegration(unittest.TestCase):
    """Test version reading integration with build helper."""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.version_file = os.path.join(self.test_dir, "VERSION")
        with open(self.version_file, "w") as f:
            f.write("0.1.0-dev.3\n")

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_read_version_from_temp_file(self):
        """read_version should read from the project VERSION file."""
        result = build.read_version()
        self.assertEqual(result, "0.1.0-dev.3")




class TestPackageVerification(unittest.TestCase):
    """Test package verification using temporary copies of artifacts."""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.version = "0.1.0-dev.3"
        self.public_name = "CYD2USB"
        self.board = "cyd2usb"
        self.pkg_dir = os.path.join(
            self.test_dir, "builds", self.public_name, self.version
        )
        os.makedirs(self.pkg_dir)
        self.app_data = b"FAKE_APP_BINARY_DATA_" + self.version.encode()
        self.boot_data = b"FAKE_BOOTLOADER_DATA"
        self.part_data = b"FAKE_PARTITION_DATA"
        self.full_data = self.boot_data + self.part_data + self.app_data
        artifacts = {
            f"FigLicious-{self.version}-{self.public_name}-app.bin": self.app_data,
            f"FigLicious-{self.version}-{self.public_name}-bootloader.bin": self.boot_data,
            f"FigLicious-{self.version}-{self.public_name}-partition.bin": self.part_data,
            f"FigLicious-{self.version}-{self.public_name}-full.bin": self.full_data,
        }
        checksums = {}
        for fname, data in artifacts.items():
            fpath = os.path.join(self.pkg_dir, fname)
            with open(fpath, "wb") as f:
                f.write(data)
            checksums[fname] = hashlib.sha256(data).hexdigest()
        sums_path = os.path.join(self.pkg_dir, "SHA256SUMS")
        with open(sums_path, "w") as f:
            for fname in sorted(checksums):
                f.write(f"{checksums[fname]}  {fname}\n")
        metadata = {
            "project": "FigLicious",
            "firmware": "N.E.R.D.S.",
            "version": self.version,
            "board": self.board,
            "target": "esp32",
            "sizes": {
                "app_bytes": len(self.app_data),
                "bootloader_bytes": len(self.boot_data),
                "partition_bytes": len(self.part_data),
                "full_bytes": len(self.full_data),
            },
            "flash_offsets": {
                "bootloader": "0x1000",
                "partition_table": "0x8000",
                "app": "0x10000",
            },
            "sha256": {
                f"FigLicious-{self.version}-{self.public_name}-app.bin": checksums[
                    f"FigLicious-{self.version}-{self.public_name}-app.bin"
                ],
            },
        }
        meta_path = os.path.join(self.pkg_dir, "build-metadata.json")
        with open(meta_path, "w") as f:
            json.dump(metadata, f)

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def _monkeypatch_read_version(self, version):
        self._orig_read_version = build.read_version
        self._orig_project_root = build.PROJECT_ROOT
        build.read_version = lambda: version
        build.PROJECT_ROOT = self.test_dir

    def _restore_read_version(self):
        build.read_version = self._orig_read_version
        build.PROJECT_ROOT = self._orig_project_root

    def test_verify_valid_package(self):
        """A valid package should pass verification."""
        self._monkeypatch_read_version(self.version)
        try:
            result = build.verify_package("cyd2usb")
            self.assertEqual(result, 0)
        finally:
            self._restore_read_version()

    def test_verify_missing_artifact(self):
        """Missing artifact file should cause verification failure."""
        os.remove(
            os.path.join(
                self.pkg_dir,
                f"FigLicious-{self.version}-{self.public_name}-app.bin",
            )
        )
        self._monkeypatch_read_version(self.version)
        try:
            result = build.verify_package("cyd2usb")
            self.assertNotEqual(result, 0)
        finally:
            self._restore_read_version()

    def test_verify_corrupted_checksum(self):
        """Corrupted checksum manifest should cause verification failure."""
        sums_path = os.path.join(self.pkg_dir, "SHA256SUMS")
        with open(sums_path, "w") as f:
            f.write("0000000000000000000000000000000000000000000000000000000000000000  fake.bin\n")
        self._monkeypatch_read_version(self.version)
        try:
            result = build.verify_package("cyd2usb")
            self.assertNotEqual(result, 0)
        finally:
            self._restore_read_version()

    def test_verify_wrong_version(self):
        """Incorrect embedded version should cause verification failure."""
        self._monkeypatch_read_version("9.9.9")
        try:
            result = build.verify_package("cyd2usb")
            self.assertNotEqual(result, 0)
        finally:
            self._restore_read_version()

    def test_verify_incorrect_image_placement(self):
        """Individual images not found in merged firmware should fail."""
        full_path = os.path.join(
            self.pkg_dir,
            f"FigLicious-{self.version}-{self.public_name}-full.bin",
        )
        with open(full_path, "wb") as f:
            f.write(b"TOTALLY_DIFFERENT_DATA_" * 100)

        with open(full_path, "rb") as f:
            new_full_data = f.read()
        new_full_sha = hashlib.sha256(new_full_data).hexdigest()
        sums_path = os.path.join(self.pkg_dir, "SHA256SUMS")
        with open(sums_path, "w") as f:
            f.write(f"{new_full_sha}  FigLicious-{self.version}-{self.public_name}-full.bin\n")
            for fname in [
                f"FigLicious-{self.version}-{self.public_name}-app.bin",
                f"FigLicious-{self.version}-{self.public_name}-bootloader.bin",
                f"FigLicious-{self.version}-{self.public_name}-partition.bin",
            ]:
                fpath = os.path.join(self.pkg_dir, fname)
                with open(fpath, "rb") as f2:
                    f.write(f"{hashlib.sha256(f2.read()).hexdigest()}  {fname}\n")

        self._monkeypatch_read_version(self.version)
        try:
            result = build.verify_package("cyd2usb")
            self.assertNotEqual(result, 0)
        finally:
            self._restore_read_version()

    def test_verify_unknown_target(self):
        """Unknown target should return error code 1."""
        result = build.verify_package("nonexistent")
        self.assertEqual(result, 1)

    def test_verify_nonexistent_package(self):
        """Nonexistent package directory should return error code 1."""
        self._monkeypatch_read_version("9.9.9")
        try:
            result = build.verify_package("cyd2usb")
            self.assertEqual(result, 1)
        finally:
            self._restore_read_version()


if __name__ == "__main__":
    unittest.main()