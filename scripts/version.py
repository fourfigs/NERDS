#!/usr/bin/env python3
"""FigLicious firmware version management utility.

Manages the root VERSION file as the single authoritative source of firmware
version information. Implements Semantic Versioning 2.0.0 (SemVer).

Supported formats:
    MAJOR.MINOR.PATCH
    MAJOR.MINOR.PATCH-dev.N
    MAJOR.MINOR.PATCH-alpha.N
    MAJOR.MINOR.PATCH-beta.N
    MAJOR.MINOR.PATCH-rc.N

Maximum permitted version length: 31 ASCII characters (ESP-IDF application
descriptor field: char version[32]).

Usage:
    python3 scripts/version.py show
    python3 scripts/version.py validate
    python3 scripts/version.py bump dev|alpha|beta|rc|patch|minor|major [--dry-run]
    python3 scripts/version.py --dry-run bump dev|alpha|beta|rc|patch|minor|major
    python3 scripts/version.py set <version> [--dry-run]
    python3 scripts/version.py promote [--dry-run]

All modification commands support --dry-run to preview changes without
writing the VERSION file. Version changes are never committed, tagged,
or pushed automatically.

Version downgrades are prevented unless explicitly overridden with --force.
"""

import argparse
import os
import re
import sys
import tempfile

VERSION_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "VERSION")

MAX_VERSION_LEN = 31

# SemVer 2.0.0 with no leading zeros in numeric identifiers.
SEMVER_RE = re.compile(
    r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
    r"(-(dev|alpha|beta|rc)\.(0|[1-9][0-9]*))?$"
)

PRERELEASE_STAGES = ["dev", "alpha", "beta", "rc"]
PRERELEASE_ORDER = {"dev": 0, "alpha": 1, "beta": 2, "rc": 3}


def read_version(version_file=None):
    """Read the current version from VERSION file."""
    if version_file is None:
        version_file = VERSION_FILE
    with open(version_file, "r") as f:
        return f.read().strip()


def write_version(version, version_file=None):
    """Atomically write the version to VERSION file."""
    if version_file is None:
        version_file = VERSION_FILE
    if len(version) > MAX_VERSION_LEN:
        raise ValueError(
            f"Version '{version}' exceeds {MAX_VERSION_LEN} characters "
            f"(ESP-IDF app descriptor field limit: char version[32])"
        )
    dir_name = os.path.dirname(version_file)
    fd, tmp_path = tempfile.mkstemp(dir=dir_name, prefix=".VERSION.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(version + "\n")
        os.replace(tmp_path, version_file)
    except Exception:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise


def parse_version(version):
    """Parse a SemVer string into components."""
    m = SEMVER_RE.match(version)
    if not m:
        raise ValueError(f"Invalid SemVer version: {version}")
    major = int(m.group(1))
    minor = int(m.group(2))
    patch = int(m.group(3))
    stage = m.group(5)
    prerelease_num = int(m.group(6)) if m.group(6) else None
    return major, minor, patch, stage, prerelease_num


def format_version(major, minor, patch, stage=None, prerelease_num=None):
    """Format version components into a SemVer string."""
    version = f"{major}.{minor}.{patch}"
    if stage is not None:
        version += f"-{stage}.{prerelease_num}"
    return version


def validate_version(version):
    """Validate a version string. Returns True if valid SemVer within length limit."""
    if len(version) > MAX_VERSION_LEN:
        return False
    return SEMVER_RE.match(version) is not None


def version_less_than(a, b):
    """Compare two valid SemVer versions. Returns True if a < b."""
    ma, mi, pa, sa, pna = parse_version(a)
    mb, mi_b, pb, sb, pnb = parse_version(b)

    if (ma, mi, pa) != (mb, mi_b, pb):
        return (ma, mi, pa) < (mb, mi_b, pb)

    if sa is None and sb is not None:
        return False
    if sa is not None and sb is None:
        return True
    if sa is None and sb is None:
        return False

    stage_order_a = PRERELEASE_ORDER.get(sa, 99)
    stage_order_b = PRERELEASE_ORDER.get(sb, 99)
    if stage_order_a != stage_order_b:
        return stage_order_a < stage_order_b
    if pna is None and pnb is None:
        return False
    if pna is None:
        return False
    if pnb is None:
        return True
    return pna < pnb


def cmd_show(args):
    """Display the current version."""
    version = read_version(getattr(args, 'version_file', None))
    print(version)


def cmd_validate(args):
    """Validate the current VERSION file."""
    version = read_version(getattr(args, 'version_file', None))
    if validate_version(version):
        print(f"Valid: {version}")
        return 0
    else:
        print(f"Invalid: {version}", file=sys.stderr)
        return 1


def cmd_bump(args):
    """Bump the version according to the specified part."""
    version = read_version(getattr(args, 'version_file', None))
    version_file = getattr(args, 'version_file', None)
    major, minor, patch, stage, prerelease_num = parse_version(version)
    dry_run = getattr(args, 'dry_run', False)

    part = args.part

    if part in ("major", "minor", "patch"):
        if part == "major":
            major += 1
            minor = 0
            patch = 0
        elif part == "minor":
            minor += 1
            patch = 0
        elif part == "patch":
            patch += 1
        stage = None
        prerelease_num = None
    elif part in PRERELEASE_STAGES:
        if stage == part:
            if prerelease_num is None:
                prerelease_num = 1
            else:
                prerelease_num += 1
        else:
            if stage is None:
                prerelease_num = 1
            elif PRERELEASE_ORDER[part] > PRERELEASE_ORDER.get(stage, -1):
                prerelease_num = 1
            else:
                raise ValueError(
                    f"Cannot move from '{stage}' to earlier stage '{part}'. "
                    f"This would be a version regression."
                )
            stage = part

    new_version = format_version(major, minor, patch, stage, prerelease_num)

    if len(new_version) > MAX_VERSION_LEN:
        raise ValueError(
            f"Resulting version '{new_version}' exceeds {MAX_VERSION_LEN} characters"
        )

    if dry_run:
        print(f"{version} -> {new_version} (dry run, no changes written)")
    else:
        write_version(new_version, version_file)
        print(f"{version} -> {new_version}")

    return 0


def cmd_promote(args):
    """Promote a release candidate to a stable release."""
    version = read_version(getattr(args, 'version_file', None))
    version_file = getattr(args, 'version_file', None)
    dry_run = getattr(args, 'dry_run', False)

    major, minor, patch, stage, prerelease_num = parse_version(version)

    if stage != "rc":
        raise ValueError(
            f"Cannot promote '{version}': only release candidates (-rc.N) "
            f"can be promoted to stable. Current stage: {stage or 'stable'}"
        )

    new_version = format_version(major, minor, patch)

    if dry_run:
        print(f"{version} -> {new_version} (dry run, no changes written)")
    else:
        write_version(new_version, version_file)
        print(f"{version} -> {new_version}")

    return 0


def cmd_set(args):
    """Set the version to an explicit value."""
    version = args.version
    dry_run = getattr(args, 'dry_run', False)
    force = getattr(args, 'force', False)

    if not validate_version(version):
        print(f"Error: '{version}' is not a valid SemVer 2.0.0 version.", file=sys.stderr)
        return 1

    current = read_version(getattr(args, 'version_file', None))

    if not force:
        try:
            if not version_less_than(current, version):
                if current == version:
                    print(f"Version already at {version}. No change needed.")
                    return 0
                print(
                    f"Error: Refusing to downgrade from '{current}' to '{version}'. "
                    f"Use --force to override.",
                    file=sys.stderr,
                )
                return 1
        except ValueError:
            pass

    if not dry_run:
        write_version(version, getattr(args, 'version_file', None))
        print(f"{current} -> {version}")
    else:
        print(f"{current} -> {version} (dry run, no changes written)")

    return 0


def main():
    parser = argparse.ArgumentParser(
        description="FigLicious firmware version management utility"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without writing the VERSION file",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Allow intentional version downgrade (use with caution)",
    )
    parser.add_argument(
        "--version-file",
        help="Path to VERSION file (default: project root VERSION)",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("show", help="Display the current version")
    subparsers.add_parser("validate", help="Validate the current VERSION file")

    bump_parser = subparsers.add_parser("bump", help="Bump the version")
    bump_parser.add_argument(
        "--dry-run",
        action="store_true",
        default=argparse.SUPPRESS,
        help="Preview changes without writing the VERSION file",
    )
    bump_parser.add_argument(
        "--force",
        action="store_true",
        default=argparse.SUPPRESS,
        help="Allow intentional version downgrade (use with caution)",
    )
    bump_parser.add_argument(
        "part",
        choices=["dev", "alpha", "beta", "rc", "patch", "minor", "major"],
        help="Version part to bump",
    )

    set_parser = subparsers.add_parser("set", help="Set the version explicitly")
    set_parser.add_argument(
        "--dry-run",
        action="store_true",
        default=argparse.SUPPRESS,
        help="Preview changes without writing the VERSION file",
    )
    set_parser.add_argument(
        "--force",
        action="store_true",
        default=argparse.SUPPRESS,
        help="Allow intentional version downgrade (use with caution)",
    )
    set_parser.add_argument("version", help="Target SemVer version string")

    promote_parser = subparsers.add_parser(
        "promote", help="Promote release candidate to stable release"
    )
    promote_parser.add_argument(
        "--dry-run",
        action="store_true",
        default=argparse.SUPPRESS,
        help="Preview changes without writing the VERSION file",
    )
    promote_parser.add_argument(
        "--force",
        action="store_true",
        default=argparse.SUPPRESS,
        help="Allow intentional version downgrade (use with caution)",
    )

    args = parser.parse_args()

    if args.command == "show":
        cmd_show(args)
    elif args.command == "validate":
        return cmd_validate(args)
    elif args.command == "bump":
        return cmd_bump(args)
    elif args.command == "set":
        return cmd_set(args)
    elif args.command == "promote":
        return cmd_promote(args)

    return 0


if __name__ == "__main__":
    sys.exit(main())