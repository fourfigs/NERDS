#!/usr/bin/env python3
"""Automated tests for the FigLicious version management utility.

Uses Python standard-library testing functionality (unittest).
Tests use temporary directories and the version_file parameter —
the real VERSION file is never modified during test execution.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import version


class TestVersionParsing(unittest.TestCase):
    """Test version parsing and validation."""

    def test_valid_versions(self):
        valid = [
            "0.1.0", "1.0.0", "10.20.30",
            "0.1.0-dev.1", "0.1.0-dev.2",
            "0.1.0-alpha.1", "0.1.0-beta.1", "0.1.0-rc.1",
            "1.2.3-dev.456",
        ]
        for v in valid:
            with self.subTest(version=v):
                self.assertTrue(version.validate_version(v))
                major, minor, patch, stage, num = version.parse_version(v)
                self.assertIsInstance(major, int)
                self.assertIsInstance(minor, int)
                self.assertIsInstance(patch, int)

    def test_invalid_versions(self):
        invalid = [
            "01.1.0", "0.01.0", "0.1.00", "0.1.0-dev.01",
            "0.1", "0.1.0.", "0.1.0-dev", "0.1.0-invalid.1",
            "1.2.3.4", "abc", "",
        ]
        for v in invalid:
            with self.subTest(version=v):
                self.assertFalse(version.validate_version(v))
                with self.assertRaises(ValueError):
                    version.parse_version(v)

    def test_thirty_one_char_boundary(self):
        v = "999.999.999-dev." + "9" * 15
        self.assertEqual(len(v), 31)
        self.assertTrue(version.validate_version(v))

    def test_thirty_two_char_rejection(self):
        v = "999.999.999-dev." + "9" * 16
        self.assertEqual(len(v), 32)
        self.assertFalse(version.validate_version(v))


class TestVersionProgression(unittest.TestCase):
    """Test version progression rules."""

    def test_dev_progression(self):
        self.assertTrue(version.version_less_than("0.1.0-dev.1", "0.1.0-dev.2"))

    def test_alpha_progression(self):
        self.assertTrue(version.version_less_than("0.1.0-alpha.1", "0.1.0-alpha.2"))

    def test_stage_progression(self):
        self.assertTrue(version.version_less_than("0.1.0-dev.1", "0.1.0-alpha.1"))
        self.assertTrue(version.version_less_than("0.1.0-alpha.1", "0.1.0-beta.1"))
        self.assertTrue(version.version_less_than("0.1.0-beta.1", "0.1.0-rc.1"))

    def test_prerelease_less_than_stable(self):
        self.assertTrue(version.version_less_than("0.1.0-dev.1", "0.1.0"))
        self.assertTrue(version.version_less_than("0.1.0-rc.99", "0.1.0"))

    def test_stable_progression(self):
        self.assertTrue(version.version_less_than("0.1.0", "0.1.1"))
        self.assertTrue(version.version_less_than("0.1.1", "0.2.0"))
        self.assertTrue(version.version_less_than("0.2.0", "1.0.0"))



class TestVersionUtility(unittest.TestCase):
    """Test the version management utility with temporary files."""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.version_file = os.path.join(self.test_dir, "VERSION")
        with open(self.version_file, "w") as f:
            f.write("0.1.0-dev.1\n")

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def _args(self, **kwargs):
        class Args:
            pass
        a = Args()
        for k, v in kwargs.items():
            setattr(a, k, v)
        return a

    def test_validate_valid(self):
        from version import cmd_validate
        args = self._args(version_file=self.version_file)
        result = cmd_validate(args)
        self.assertEqual(result, 0)

    def test_validate_invalid(self):
        from version import cmd_validate
        with open(self.version_file, "w") as f:
            f.write("01.1.0\n")
        args = self._args(version_file=self.version_file)
        result = cmd_validate(args)
        self.assertEqual(result, 1)

    def test_bump_dev_dry_run(self):
        from version import cmd_bump
        args = self._args(part="dev", dry_run=True, version_file=self.version_file)
        result = cmd_bump(args)
        self.assertEqual(result, 0)
        with open(self.version_file, "r") as f:
            self.assertEqual(f.read().strip(), "0.1.0-dev.1")

    def test_bump_dev_actual(self):
        from version import cmd_bump
        args = self._args(part="dev", dry_run=False, version_file=self.version_file)
        result = cmd_bump(args)
        self.assertEqual(result, 0)
        with open(self.version_file, "r") as f:
            self.assertEqual(f.read().strip(), "0.1.0-dev.2")

    def test_set_dry_run(self):
        from version import cmd_set
        args = self._args(version="0.1.0", dry_run=True, version_file=self.version_file)
        result = cmd_set(args)
        self.assertEqual(result, 0)
        with open(self.version_file, "r") as f:
            self.assertEqual(f.read().strip(), "0.1.0-dev.1")

    def test_set_actual(self):
        from version import cmd_set
        args = self._args(version="0.1.0-alpha.1", dry_run=False, version_file=self.version_file)
        result = cmd_set(args)
        self.assertEqual(result, 0)
        with open(self.version_file, "r") as f:
            self.assertEqual(f.read().strip(), "0.1.0-alpha.1")

    def test_downgrade_protection(self):
        from version import cmd_set
        args = self._args(version="0.1.0-dev.1", dry_run=False, version_file=self.version_file)
        result = cmd_set(args)
        self.assertEqual(result, 0)

        args2 = self._args(version="0.0.9", dry_run=False, version_file=self.version_file)
        result = cmd_set(args2)
        self.assertEqual(result, 1)

        with open(self.version_file, "r") as f:
            self.assertEqual(f.read().strip(), "0.1.0-dev.1")

    def test_atomic_update(self):
        from version import cmd_bump
        args = self._args(part="dev", dry_run=False, version_file=self.version_file)
        cmd_bump(args)
        tmp_files = [f for f in os.listdir(self.test_dir) if f.startswith(".VERSION.")]
        self.assertEqual(len(tmp_files), 0)
        with open(self.version_file, "r") as f:
            content = f.read()
        self.assertEqual(content, "0.1.0-dev.2\n")




class TestVersionPromotion(unittest.TestCase):
    """Test release candidate promotion."""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.version_file = os.path.join(self.test_dir, "VERSION")
        with open(self.version_file, "w") as f:
            f.write("0.1.0-rc.1\n")

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def _args(self, **kwargs):
        class Args:
            pass
        a = Args()
        for k, v in kwargs.items():
            setattr(a, k, v)
        return a

    def test_stable_promotion(self):
        from version import cmd_promote
        args = self._args(dry_run=False, version_file=self.version_file)
        result = cmd_promote(args)
        self.assertEqual(result, 0)
        with open(self.version_file, "r") as f:
            self.assertEqual(f.read().strip(), "0.1.0")

    def test_dry_run_promotion(self):
        from version import cmd_promote
        args = self._args(dry_run=True, version_file=self.version_file)
        result = cmd_promote(args)
        self.assertEqual(result, 0)
        with open(self.version_file, "r") as f:
            self.assertEqual(f.read().strip(), "0.1.0-rc.1")

    def test_invalid_promotion_rejection(self):
        from version import cmd_promote
        with open(self.version_file, "w") as f:
            f.write("0.1.0-dev.1\n")
        args = self._args(dry_run=False, version_file=self.version_file)
        with self.assertRaises(ValueError) as ctx:
            cmd_promote(args)
        self.assertIn("only release candidates", str(ctx.exception))

    def test_promote_temp_file_isolation(self):
        from version import cmd_promote
        args = self._args(dry_run=False, version_file=self.version_file)
        result = cmd_promote(args)
        self.assertEqual(result, 0)
        with open(self.version_file, "r") as f:
            self.assertEqual(f.read().strip(), "0.1.0")


class TestVersionCLI(unittest.TestCase):
    """Test the version management CLI via subprocess with isolated temp files."""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.version_file = os.path.join(self.test_dir, "VERSION")
        with open(self.version_file, "w") as f:
            f.write("0.1.0-dev.3\n")
        self.script = os.path.join(
            os.path.dirname(__file__), "..", "scripts", "version.py"
        )

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def _run_version(self, *extra_args):
        env = os.environ.copy()
        result = subprocess.run(
            [sys.executable, self.script, "--version-file",
             self.version_file] + list(extra_args),
            capture_output=True, text=True, env=env,
        )
        return result

    def test_global_dry_run_preserves_version(self):
        """--dry-run before subcommand should not modify VERSION."""
        before = open(self.version_file, "rb").read()
        result = self._run_version("--dry-run", "bump", "dev")
        self.assertEqual(result.returncode, 0)
        after = open(self.version_file, "rb").read()
        self.assertEqual(before, after)
        self.assertIn("dry run", result.stdout)

    def test_subcommand_dry_run_preserves_version(self):
        """--dry-run after subcommand should not modify VERSION."""
        before = open(self.version_file, "rb").read()
        result = self._run_version("bump", "dev", "--dry-run")
        self.assertEqual(result.returncode, 0)
        after = open(self.version_file, "rb").read()
        self.assertEqual(before, after)
        self.assertIn("dry run", result.stdout)

    def test_global_force_allows_downgrade(self):
        """--force before subcommand should allow intentional downgrade."""
        result = self._run_version("--force", "set", "0.0.9")
        self.assertEqual(result.returncode, 0)
        with open(self.version_file, "r") as f:
            self.assertEqual(f.read().strip(), "0.0.9")

    def test_subcommand_force_allows_downgrade(self):
        """--force after subcommand should allow intentional downgrade."""
        with open(self.version_file, "w") as f:
            f.write("0.1.0-dev.3\n")
        result = self._run_version("set", "0.0.9", "--force")
        self.assertEqual(result.returncode, 0)
        with open(self.version_file, "r") as f:
            self.assertEqual(f.read().strip(), "0.0.9")

    def test_downgrade_without_force_fails(self):
        """Downgrade without --force should fail with nonzero exit code."""
        result = self._run_version("set", "0.0.9")
        self.assertEqual(result.returncode, 1)
        with open(self.version_file, "r") as f:
            self.assertEqual(f.read().strip(), "0.1.0-dev.3")
        self.assertIn("Refusing to downgrade", result.stderr)

    def test_show_command(self):
        """show should print the current version."""
        result = self._run_version("show")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "0.1.0-dev.3")

    def test_validate_command(self):
        """validate should succeed for valid VERSION."""
        result = self._run_version("validate")
        self.assertEqual(result.returncode, 0)

    def test_promote_rc_to_stable(self):
        """promote should convert 0.1.0-rc.1 to 0.1.0."""
        with open(self.version_file, "w") as f:
            f.write("0.1.0-rc.1\n")
        result = self._run_version("promote")
        self.assertEqual(result.returncode, 0)
        with open(self.version_file, "r") as f:
            self.assertEqual(f.read().strip(), "0.1.0")

    def test_promote_non_rc_fails(self):
        """promote should fail on non-rc versions."""
        with open(self.version_file, "w") as f:
            f.write("0.1.0-dev.1\n")
        result = self._run_version("promote")
        self.assertEqual(result.returncode, 1)
        self.assertIn("only release candidates", result.stderr)


if __name__ == "__main__":
    unittest.main()