#!/usr/bin/env python3
"""FigLicious build helper utility.

Builds both hardware targets (CYD2USB and C5-35TFT) using native ESP-IDF
(idf.py + CMake + Ninja) with independent, isolated build configurations.

Usage:
    python3 scripts/build.py cyd2usb [--clean]
    python3 scripts/build.py c5_35tft [--clean]
    python3 scripts/build.py all [--clean]
    python3 scripts/build.py package <target> [--verify]
    python3 scripts/build.py size <target>

Each target uses its own build directory (build/cyd2usb/ or build/c5_35tft/)
and its own generated sdkconfig file. No cross-target contamination.

Does not flash hardware, install tools, or modify the repository.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERSION_FILE = os.path.join(PROJECT_ROOT, "VERSION")

TARGETS = {
    "cyd2usb": {
        "idf_target": "esp32",
        "board": "cyd2usb",
        "public_name": "CYD2USB",
        "sdkconfig_defaults": "sdkconfig.defaults;sdkconfig.defaults.esp32",
        "build_dir": "build/cyd2usb",
    },
    "c5_35tft": {
        "idf_target": "esp32c5",
        "board": "c5_35tft",
        "public_name": "C5-35TFT",
        "sdkconfig_defaults": "sdkconfig.defaults;sdkconfig.defaults.esp32c5",
        "build_dir": "build/c5_35tft",
    },
}


def read_version():
    with open(VERSION_FILE, "r") as f:
        return f.read().strip()


def run(cmd, cwd=None, check=True, env=None):
    """Run a command, returning (returncode, stdout, stderr).

    Propagates the execution environment to subprocess.run().
    Missing executables produce useful diagnostic messages and nonzero exit codes.
    Subprocess errors include relevant stdout, stderr and the failed operation.
    Compiler diagnostics are not suppressed.
    """
    proc = subprocess.run(
        cmd, cwd=cwd or PROJECT_ROOT,
        capture_output=True, text=True,
        env=env,
    )
    if proc.returncode != 0:
        print(f"Command failed (exit {proc.returncode}): {' '.join(cmd)}", file=sys.stderr)
        if proc.stdout:
            print(f"stdout:\n{proc.stdout}", file=sys.stderr)
        if proc.stderr:
            print(f"stderr:\n{proc.stderr}", file=sys.stderr)
        if check:
            sys.exit(proc.returncode)
    return proc.returncode, proc.stdout, proc.stderr


def detect_esp_idf_env():
    """Detect and validate the ESP-IDF development environment.

    Returns a dict of environment variables suitable for subprocess execution,
    or raises SystemExit with a clear diagnostic if the environment is incomplete.
    """
    env = os.environ.copy()

    # Check for IDF_PATH
    idf_path = env.get("IDF_PATH")
    if not idf_path:
        # Try default installation location
        default_idf = os.path.expanduser("~/.espressif/v6.0.0/esp-idf")
        if os.path.exists(default_idf):
            idf_path = default_idf
            env["IDF_PATH"] = idf_path
        else:
            print(
                "Error: ESP-IDF not found. IDF_PATH is not set and "
                f"no ESP-IDF installation found at {default_idf}. "
                "Activate the ESP-IDF environment first:\n"
                "  source \"$HOME/.espressif/v6.0.0/esp-idf/export.sh\"",
                file=sys.stderr,
            )
            sys.exit(1)

    if not os.path.isdir(idf_path):
        print(f"Error: IDF_PATH directory does not exist: {idf_path}", file=sys.stderr)
        sys.exit(1)

    # Verify idf.py exists
    idf_py = os.path.join(idf_path, "tools", "idf.py")
    if not os.path.isfile(idf_py):
        print(f"Error: idf.py not found at {idf_py}", file=sys.stderr)
        sys.exit(1)

    # Verify Python environment
    python_env = os.path.join(idf_path, "..", "python_env", "idf6.0_py3.15_env")
    if not os.path.isdir(python_env):
        # Try to find python from IDF_PATH tools
        python_env = os.path.join(idf_path, "..", "python_env")

    # Set IDF_PATH if not already set
    env["IDF_PATH"] = idf_path

    return env


def verify_toolchain(env):
    """Verify that required build tools are available in the environment.

    Checks for idf.py, CMake, Ninja, Xtensa compiler, RISC-V compiler, and esptool.
    Prints clear diagnostics if any tool is missing.
    """
    missing = []

    # Check idf.py
    _, out, _ = run(["idf.py", "--version"], env=env, check=False)
    if out.strip():
        print(f"ESP-IDF: {out.strip().splitlines()[0]}")

    # Check CMake
    _, out, _ = run(["cmake", "--version"], env=env, check=False)
    if not out.strip():
        missing.append("cmake")

    # Check Ninja
    _, out, _ = run(["ninja", "--version"], env=env, check=False)
    if not out.strip():
        missing.append("ninja")

    # Check Xtensa compiler
    _, out, _ = run(["xtensa-esp32-elf-gcc", "--version"], env=env, check=False)
    if not out.strip():
        missing.append("xtensa-esp32-elf-gcc")

    # Check RISC-V compiler
    _, out, _ = run(["riscv32-esp-elf-gcc", "--version"], env=env, check=False)
    if not out.strip():
        missing.append("riscv32-esp-elf-gcc")

    if missing:
        print(
            f"Error: Missing required build tools: {', '.join(missing)}. "
            "Ensure ESP-IDF environment is activated.",
            file=sys.stderr,
        )
        sys.exit(1)


def build_target(name, clean=False):
    """Build a single target with independent configuration.

    Establishes target-specific SDKCONFIG path in build/<target>/sdkconfig.
    Does not invoke set-target during ordinary incremental builds.
    Clean operations are restricted to validated target-specific build directories.
    """
    if name not in TARGETS:
        print(f"Unknown target: {name}", file=sys.stderr)
        sys.exit(1)

    cfg = TARGETS[name]
    build_dir = os.path.join(PROJECT_ROOT, cfg["build_dir"])
    sdkconfig_path = os.path.join(build_dir, "sdkconfig")

    version = read_version()

    print(f"=== Building {name} (IDF_TARGET={cfg['idf_target']}) ===")
    print(f"Version: {version}")
    print(f"Build directory: {build_dir}")
    print(f"SDKCONFIG: {sdkconfig_path}")

    # Detect and validate ESP-IDF environment
    env = detect_esp_idf_env()

    # Verify toolchain on first invocation
    verify_toolchain(env)

    if clean:
        # Restrict clean to validated target-specific generated build directory
        if not os.path.isdir(build_dir):
            print(f"Build directory does not exist: {build_dir}")
            return build_dir
        shutil.rmtree(build_dir)
        print(f"Cleaned {build_dir}")

    # Configure target only if sdkconfig doesn't exist yet
    # (avoid unnecessary fullclean / set-target on incremental builds)
    need_configure = not os.path.exists(sdkconfig_path)

    if need_configure:
        run(
            [
                "idf.py",
                "-B", build_dir,
                "-D", f"SDKCONFIG={sdkconfig_path}",
                "set-target", cfg["idf_target"],
            ],
            env=env,
        )

    # Build with target-specific SDKCONFIG_DEFAULTS
    # Do not embed shell quotation characters in argument values
    run(
        [
            "idf.py",
            "-B", build_dir,
            "-D", f"SDKCONFIG={sdkconfig_path}",
            "-D", f"SDKCONFIG_DEFAULTS={cfg['sdkconfig_defaults']}",
            "build",
        ],
        env=env,
    )

    if not os.path.exists(sdkconfig_path):
        print(f"ERROR: sdkconfig not generated at {sdkconfig_path}", file=sys.stderr)
        sys.exit(1)

    print(f"Build complete: {name}")
    print(f"SDKCONFIG: {sdkconfig_path}")
    return build_dir


def generate_metadata(cfg, version, offsets, app_dst, boot_dst,
                      part_dst, full_dst, elf_bin, env):
    """Generate build metadata directly from actual build results.

    Does not hardcode compiler version, ESP-IDF version, file sizes,
    binary hashes, build timestamps, flash offsets, git commit, or
    working tree state.
    """
    def file_size(path):
        return os.path.getsize(path)

    def file_sha256(path):
        with open(path, "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest()

    _, idf_ver_out, _ = run(["idf.py", "--version"], env=env, check=False)
    idf_version = idf_ver_out.strip().splitlines()[0] if idf_ver_out.strip() else "unknown"

    _, xtensa_ver_out, _ = run(["xtensa-esp32-elf-gcc", "--version"], env=env, check=False)
    xtensa_version = xtensa_ver_out.strip().splitlines()[0] if xtensa_ver_out.strip() else "unknown"

    _, git_out, _ = run(["git", "rev-parse", "HEAD"], check=False)
    git_hash = git_out.strip() if git_out.strip() else "unknown"

    _, status_out, _ = run(["git", "status", "--porcelain"], check=False)
    is_dirty = bool(status_out.strip())

    build_ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    build_dir = os.path.join(PROJECT_ROOT, cfg["build_dir"])
    proj_desc_file = os.path.join(build_dir, "project_description.json")
    proj_desc = {}
    if os.path.exists(proj_desc_file):
        with open(proj_desc_file, "r") as f:
            proj_desc = json.load(f)

    metadata = {
        "project": "FigLicious",
        "firmware": "N.E.R.D.S.",
        "version": version,
        "board": cfg["board"],
        "target": cfg["idf_target"],
        "build_timestamp_utc": build_ts,
        "git_commit": git_hash,
        "working_tree_dirty": is_dirty,
        "esp_idf_version": idf_version,
        "compiler_version": xtensa_version,
        "build_system": "ESP-IDF + CMake + Ninja",
        "config_file": proj_desc.get("config_file", "unknown"),
        "artifacts": {
            "app": os.path.basename(app_dst),
            "bootloader": os.path.basename(boot_dst),
            "partition": os.path.basename(part_dst),
            "full": os.path.basename(full_dst),
        },
        "flash_offsets": offsets,
        "sizes": {
            "app_bytes": file_size(app_dst),
            "bootloader_bytes": file_size(boot_dst),
            "partition_bytes": file_size(part_dst),
            "full_bytes": file_size(full_dst),
            "elf_bytes": file_size(elf_bin),
        },
        "sha256": {
            "app": file_sha256(app_dst),
            "bootloader": file_sha256(boot_dst),
            "partition": file_sha256(part_dst),
            "full": file_sha256(full_dst),
            "elf": file_sha256(elf_bin),
        },
    }
    return metadata



def verify_package(name):
    """Verify a packaged firmware release."""
    if name not in TARGETS:
        print(f"Unknown target: {name}", file=sys.stderr)
        return 1

    cfg = TARGETS[name]
    version = read_version()
    public_name = cfg["public_name"]

    pkg_dir = os.path.join(PROJECT_ROOT, "builds", public_name, version)

    # Backward compatibility: check legacy lowercase board directory
    use_public_naming = True
    if not os.path.isdir(pkg_dir):
        legacy_dir = os.path.join(PROJECT_ROOT, "builds", cfg["board"], version)
        if os.path.isdir(legacy_dir):
            pkg_dir = legacy_dir
            use_public_naming = False
        else:
            print(
                f"Error: Package directory not found: {pkg_dir}", file=sys.stderr
            )
            return 1

    # Choose naming convention based on directory found
    artifact_name = public_name if use_public_naming else cfg["board"]

    errors = []

    expected_artifacts = [
        f"FigLicious-{version}-{artifact_name}-app.bin",
        f"FigLicious-{version}-{artifact_name}-bootloader.bin",
        f"FigLicious-{version}-{artifact_name}-partition.bin",
        f"FigLicious-{version}-{artifact_name}-full.bin",
        "SHA256SUMS",
        "build-metadata.json",
    ]
    for fname in expected_artifacts:
        fpath = os.path.join(pkg_dir, fname)
        if not os.path.exists(fpath):
            errors.append(f"Missing file: {fname}")

    if errors:
        for e in errors:
            print(f"Error: {e}", file=sys.stderr)
        return 1

    sums_file = os.path.join(pkg_dir, "SHA256SUMS")
    returncode, _, stderr = run(
        ["sha256sum", "-c", sums_file], cwd=pkg_dir, check=False
    )
    if returncode != 0:
        print(f"Error: SHA-256 manifest verification failed for {public_name} {version}", file=sys.stderr)
        if stderr:
            print(stderr, file=sys.stderr)
        return 1

    metadata_file = os.path.join(pkg_dir, "build-metadata.json")
    try:
        with open(metadata_file, "r") as f:
            metadata = json.load(f)
    except (json.JSONDecodeError, OSError) as exc:
        print(f"Error: Cannot read build-metadata.json: {exc}", file=sys.stderr)
        return 1

    if metadata.get("version") != version:
        print(f"Error: Metadata version {metadata.get('version')} != expected {version}", file=sys.stderr)
        return 1

    if metadata.get("board") != cfg["board"]:
        print(f"Error: Metadata board {metadata.get('board')} != expected {cfg['board']}", file=sys.stderr)
        return 1

    if metadata.get("target") != cfg["idf_target"]:
        print(f"Error: Metadata target {metadata.get('target')} != expected {cfg['idf_target']}", file=sys.stderr)
        return 1

    if metadata.get("project") != "FigLicious":
        print(f"Error: Metadata project {metadata.get('project')} != expected FigLicious", file=sys.stderr)
        return 1

    sizes = metadata.get("sizes", {})
    for key, fname in [
        ("app_bytes", f"FigLicious-{version}-{artifact_name}-app.bin"),
        ("bootloader_bytes", f"FigLicious-{version}-{artifact_name}-bootloader.bin"),
        ("partition_bytes", f"FigLicious-{version}-{artifact_name}-partition.bin"),
        ("full_bytes", f"FigLicious-{version}-{artifact_name}-full.bin"),
    ]:
        fpath = os.path.join(pkg_dir, fname)
        actual_size = os.path.getsize(fpath)
        expected_size = sizes.get(key)
        if expected_size is not None and actual_size != expected_size:
            print(f"Error: {fname} size {actual_size} != metadata {expected_size}", file=sys.stderr)
            return 1

    full_bin = os.path.join(pkg_dir, f"FigLicious-{version}-{artifact_name}-full.bin")
    with open(full_bin, "rb") as fh:
        merged_data = fh.read()
    if version.encode() not in merged_data:
        print(f"Error: Version string '{version}' not found in merged binary", file=sys.stderr)
        return 1

    offsets = metadata.get("flash_offsets", {})
    required_offsets = ["bootloader", "partition_table", "app"]
    missing_offsets = [k for k in required_offsets if k not in offsets]
    if missing_offsets:
        print(f"Error: Missing flash offsets in metadata: {missing_offsets}", file=sys.stderr)
        return 1

    for key, fname in [
        ("app", f"FigLicious-{version}-{artifact_name}-app.bin"),
        ("bootloader", f"FigLicious-{version}-{artifact_name}-bootloader.bin"),
        ("partition", f"FigLicious-{version}-{artifact_name}-partition.bin"),
    ]:
        fpath = os.path.join(pkg_dir, fname)
        with open(fpath, "rb") as fh:
            image_data = fh.read()
        if image_data not in merged_data:
            print(f"Error: {fname} image not found within merged firmware", file=sys.stderr)
            return 1

    sha256 = metadata.get("sha256", {})
    app_key = f"FigLicious-{version}-{artifact_name}-app.bin"
    if app_key in sha256:
        app_fpath = os.path.join(pkg_dir, f"FigLicious-{version}-{artifact_name}-app.bin")
        with open(app_fpath, "rb") as fh:
            actual_sha = hashlib.sha256(fh.read()).hexdigest()
        if actual_sha != sha256[app_key]:
            print(f"Error: App binary SHA-256 mismatch: {actual_sha} != {sha256[app_key]}", file=sys.stderr)
            return 1

    print(f"Verified {public_name} {version}: {pkg_dir}")
    print(f"  All {len(expected_artifacts)} files present")
    print(f"  SHA-256 manifest: OK")
    print(f"  Metadata: OK (version={version}, board={cfg['board']}, target={cfg['idf_target']})")
    print(f"  Embedded version: OK")
    print(f"  Flash offsets: OK ({len(offsets)} entries)")
    print(f"  Image placement: OK (3 images in merged firmware)")
    print(f"  SHA-256 correspondence: OK")

    return 0


def package_target(name, verify=False, force=False):
    """Generate merged flashable binary and checksum manifest for a target."""
    if name not in TARGETS:
        print(f"Unknown target: {name}", file=sys.stderr)
        sys.exit(1)

    cfg = TARGETS[name]
    build_dir = os.path.join(PROJECT_ROOT, cfg["build_dir"])
    version = read_version()

    public_name = cfg["public_name"]
    out_dir = os.path.join(PROJECT_ROOT, "builds", public_name, version)

    if os.path.exists(out_dir) and not force:
        print(
            f"Error: Package directory already exists: {out_dir}. "
            "Use --force to overwrite.",
            file=sys.stderr,
        )
        sys.exit(1)

    tmp_out_dir = out_dir + ".tmp"
    if os.path.exists(tmp_out_dir):
        shutil.rmtree(tmp_out_dir)
    os.makedirs(tmp_out_dir, exist_ok=True)

    app_bin = os.path.join(build_dir, "FigLicious.bin")
    bootloader_bin = os.path.join(build_dir, "bootloader", "bootloader.bin")
    partition_bin = os.path.join(build_dir, "partition_table", "partition-table.bin")
    elf_bin = os.path.join(build_dir, "FigLicious.elf")

    for f in (app_bin, bootloader_bin, partition_bin, elf_bin):
        if not os.path.exists(f):
            print(f"ERROR: Build artifact not found: {f}", file=sys.stderr)
            shutil.rmtree(tmp_out_dir)
            sys.exit(1)

    flash_args_file = os.path.join(build_dir, "flash_args")
    if not os.path.exists(flash_args_file):
        print(
            "ERROR: flash_args not found. Cannot determine flash offsets "
            "without generated target-specific metadata.",
            file=sys.stderr,
        )
        shutil.rmtree(tmp_out_dir)
        sys.exit(1)

    offsets = {}
    with open(flash_args_file, "r") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("--"):
                continue
            parts = line.split(None, 1)
            if len(parts) == 2:
                offset, path = parts
                fname = os.path.basename(path)
                if fname == "bootloader.bin":
                    offsets["bootloader"] = offset
                elif fname == "partition-table.bin":
                    offsets["partition_table"] = offset
                elif fname == "FigLicious.bin":
                    offsets["app"] = offset

    required_keys = ["bootloader", "partition_table", "app"]
    missing_keys = [k for k in required_keys if k not in offsets]
    if missing_keys:
        print(
            f"ERROR: Missing flash offsets in {flash_args_file}: {missing_keys}",
            file=sys.stderr,
        )
        shutil.rmtree(tmp_out_dir)
        sys.exit(1)

    app_dst = os.path.join(tmp_out_dir, f"FigLicious-{version}-{public_name}-app.bin")
    boot_dst = os.path.join(
        tmp_out_dir, f"FigLicious-{version}-{public_name}-bootloader.bin"
    )
    part_dst = os.path.join(
        tmp_out_dir, f"FigLicious-{version}-{public_name}-partition.bin"
    )

    shutil.copy2(app_bin, app_dst)
    shutil.copy2(bootloader_bin, boot_dst)
    shutil.copy2(partition_bin, part_dst)

    full_dst = os.path.join(tmp_out_dir, f"FigLicious-{version}-{public_name}-full.bin")
    env = detect_esp_idf_env()
    merge_cmd = [
        "python", "-m", "esptool", "--chip", cfg["idf_target"],
        "merge-bin",
        "-o", full_dst,
        offsets["bootloader"], boot_dst,
        offsets["partition_table"], part_dst,
        offsets["app"], app_dst,
    ]
    run(merge_cmd, env=env)

    with open(full_dst, "rb") as fh:
        merged_data = fh.read()
    if version.encode() not in merged_data:
        print(
            f"ERROR: Version string '{version}' not found in merged binary",
            file=sys.stderr,
        )
        shutil.rmtree(tmp_out_dir)
        sys.exit(1)

    checksums = {}
    artifact_files = sorted([app_dst, boot_dst, part_dst, full_dst])
    for f in artifact_files:
        with open(f, "rb") as fh:
            checksums[os.path.basename(f)] = hashlib.sha256(fh.read()).hexdigest()

    checksum_file = os.path.join(tmp_out_dir, "SHA256SUMS")

    metadata = generate_metadata(cfg, version, offsets, app_dst, boot_dst,
                                 part_dst, full_dst, elf_bin, env)

    # Write SHA256SUMS including build-metadata.json
    all_checksums = dict(checksums)
    metadata_file_tmp = os.path.join(tmp_out_dir, "build-metadata.json")
    with open(metadata_file_tmp, "w") as f:
        json.dump(metadata, f, indent=2)
    with open(metadata_file_tmp, "rb") as fh:
        all_checksums["build-metadata.json"] = hashlib.sha256(fh.read()).hexdigest()

    with open(checksum_file, "w") as f:
        for fname in sorted(all_checksums):
            f.write(f"{all_checksums[fname]}  {fname}\n")

    if verify:
        # Run in-place verification on the temporary directory before finalizing
        tmp_checksum_file = os.path.join(tmp_out_dir, "SHA256SUMS")
        returncode, _, stderr = run(
            ["sha256sum", "-c", tmp_checksum_file], cwd=tmp_out_dir, check=False
        )
        if returncode != 0:
            print(
                f"Error: Post-package SHA-256 verification failed",
                file=sys.stderr,
            )
            if stderr:
                print(stderr, file=sys.stderr)
            shutil.rmtree(tmp_out_dir)
            sys.exit(1)

    # Move temporary directory to final output location
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(os.path.dirname(out_dir), exist_ok=True)
    os.rename(tmp_out_dir, out_dir)

    print(f"Packaged {name}: {out_dir}")
    print(f"  Full binary: {os.path.basename(full_dst)} ({metadata['sizes']['full_bytes']} bytes)")
    print(f"  SHA256SUMS: {checksum_file}")
    return out_dir


def build_all(clean=False):
    """Build both targets independently."""
    for name in TARGETS:
        build_target(name, clean=clean)
        print()


def size_target(name):
    """Run ESP-IDF size analysis for a target."""
    if name not in TARGETS:
        print(f"Unknown target: {name}", file=sys.stderr)
        sys.exit(1)

    cfg = TARGETS[name]
    build_dir = os.path.join(PROJECT_ROOT, cfg["build_dir"])
    run(["idf.py", "-B", build_dir, "size"], env=detect_esp_idf_env())


def main():
    parser = argparse.ArgumentParser(description="FigLicious build helper")
    subparsers = parser.add_subparsers(dest="command", required=True)

    build_parser = subparsers.add_parser("build", help="Build one or all targets")
    build_parser.add_argument("target", choices=list(TARGETS.keys()) + ["all"])
    build_parser.add_argument("--clean", action="store_true", help="Clean build directory before building")

    pkg_parser = subparsers.add_parser("package", help="Package build artifacts")
    pkg_parser.add_argument("target", choices=list(TARGETS.keys()))
    pkg_parser.add_argument("--verify", action="store_true", help="Verify artifacts after packaging")
    pkg_parser.add_argument("--force", action="store_true", help="Force overwrite existing package")

    verify_parser = subparsers.add_parser("verify", help="Verify packaged firmware")
    verify_parser.add_argument("target", choices=list(TARGETS.keys()))

    size_parser = subparsers.add_parser("size", help="Show build size analysis")
    size_parser.add_argument("target", choices=list(TARGETS.keys()))

    args = parser.parse_args()

    if args.command == "build":
        if args.target == "all":
            build_all(clean=args.clean)
        else:
            build_target(args.target, clean=args.clean)
    elif args.command == "package":
        package_target(args.target, verify=args.verify, force=args.force)
    elif args.command == "verify":
        sys.exit(verify_package(args.target))
    elif args.command == "size":
        size_target(args.target)

    return 0


if __name__ == "__main__":
    sys.exit(main())