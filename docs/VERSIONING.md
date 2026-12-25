# FigLicious Firmware Versioning

Permanent firmware versioning policy for the FigLicious N.E.R.D.S. project.

**Maintained by:** Four Fig Newtons

## 1. Version Format

FigLicious uses [Semantic Versioning 2.0.0](https://semver.org/) (SemVer) as the
permanent firmware versioning convention.

### Supported Formats

| Format | Example | Description |
|---|---|---|
| `MAJOR.MINOR.PATCH` | `0.1.0` | Stable release |
| `MAJOR.MINOR.PATCH-dev.N` | `0.1.0-dev.2` | Development build |
| `MAJOR.MINOR.PATCH-alpha.N` | `0.1.0-alpha.1` | Alpha release |
| `MAJOR.MINOR.PATCH-beta.N` | `0.1.0-beta.1` | Beta release |
| `MAJOR.MINOR.PATCH-rc.N` | `0.1.0-rc.1` | Release candidate |

### Version Components

- **MAJOR**: Breaking changes that invalidate prior compatibility
- **MINOR**: New features, backwards-compatible
- **PATCH**: Bug fixes, backwards-compatible
- **Prerelease**: Development, alpha, beta, or release candidate suffix

## 2. Version Authority

The root `VERSION` file is the **single authoritative source** of firmware
version information. No other independently editable version source exists.

### Version Propagation

The VERSION value is propagated to:

- ESP-IDF `PROJECT_VER` (native application descriptor)
- Compiled application descriptor (embedded in firmware binary)
- Runtime serial diagnostics
- Application filenames (`FigLicious-<version>-<board>-*.bin`)
- Merged firmware filenames
- Build metadata (`build-metadata.json`)
- Checksum manifests (`SHA256SUMS`)
- Permanent documentation

### Rejection Rules

- Invalid SemVer strings are rejected during CMake configuration
- Version strings exceeding 31 characters (ESP-IDF app descriptor limit,
  `char version[32]`) are rejected
- Numeric-only CMake `VERSION` arguments are not used for prerelease strings
- Leading zeros in numeric identifiers are rejected (e.g., `01.1.0`,
  `0.01.0`, `0.1.00`, `0.1.0-dev.01`)
- Fallback to `git describe` or any independent version source is prevented
- Versions are never silently truncated

## 3. Development Revisions

Development builds use the `-dev.N` suffix:

| Version | Stage | Use Case |
|---|---|---|
| `0.1.0-dev.1` | Development | Initial development build |
| `0.1.0-dev.2` | Development | Second development iteration |

Development revisions are not stable releases and are not physically validated.
They represent work-in-progress states.

## 4. Pre-release Stages

### Alpha (`-alpha.N`)

Early pre-release for internal testing. May contain incomplete features.

### Beta (`-beta.N`)

Feature-complete pre-release for broader testing. API may still change.

### Release Candidate (`-rc.N`)

Release candidate for final validation. No new features; only critical bug
fixes expected before stable release.

## 5. Stable Releases

A stable release has the format `MAJOR.MINOR.PATCH` with no prerelease suffix.

Example: `0.1.0`

Stable releases are physically validated on target hardware before publication.

## 6. Version Management Commands

The `scripts/version.py` utility manages the VERSION file:

```bash
# Show current version
python3 scripts/version.py show

# Validate current VERSION file
python3 scripts/version.py validate

# Bump prerelease (dev -> dev.2)
python3 scripts/version.py bump dev

# Bump to alpha stage
python3 scripts/version.py bump alpha

# Bump to beta stage
python3 scripts/version.py bump beta

# Bump to release candidate
python3 scripts/version.py bump rc

# Bump patch version (stable)
python3 scripts/version.py bump patch

# Bump minor version (stable)
python3 scripts/version.py bump minor

# Bump major version (stable)
python3 scripts/version.py bump major

# Set explicit version
python3 scripts/version.py set 0.1.0-dev.3

# Promote release candidate to stable
python3 scripts/version.py promote

# Preview changes without writing (either position works)
python3 scripts/version.py --dry-run bump dev
python3 scripts/version.py bump dev --dry-run

# Force an intentional version downgrade
python3 scripts/version.py set 0.1.0-dev.2 --force
```

Version downgrades are prevented unless `--force` is explicitly specified.

### Prerelease Stage Transitions

| From | To | Behavior |
|---|---|---|
| `0.1.0-dev.2` | `bump dev` | `0.1.0-dev.3` |
| `0.1.0-dev.3` | `bump alpha` | `0.1.0-alpha.1` |
| `0.1.0-alpha.1` | `bump alpha` | `0.1.0-alpha.2` |
| `0.1.0-alpha.2` | `bump beta` | `0.1.0-beta.1` |
| `0.1.0-beta.1` | `bump rc` | `0.1.0-rc.1` |
| `0.1.0-rc.1` | `promote` | `0.1.0` (stable release) |
| `0.1.0-rc.1` | `bump patch` | `0.1.1` (stable, drops prerelease) |
| `0.1.0` | `bump minor` | `0.2.0` |

### Release Promotion

A release candidate (`-rc.N`) is promoted to a stable release using the
`promote` command, which drops the prerelease suffix without incrementing
the patch number:

```bash
python3 scripts/version.py promote
```

This is distinct from `bump patch`, which increments the patch number:

```
0.1.0-rc.1  --promote-->  0.1.0
0.1.0-rc.1  --bump patch-->  0.1.1
```

Tags must only be created after explicit authorization:

- Stable: `v0.1.0`
- Prerelease: `v0.1.0-dev.2`

## 6. Build Identification

A separate build identity is maintained from the semantic firmware version.
Build metadata (`build-metadata.json`) records:

- Firmware semantic version
- Project name (FigLicious N.E.R.D.S.)
- Hardware profile (cyd2usb / c5_35tft)
- Processor target (esp32 / esp32c5)
- ESP-IDF version (v6.0)
- Compiler version (Xtensa/RISC-V GCC 15.2.0)
- Git commit hash
- Git working tree state (dirty/clean)
- Build timestamp (UTC)
- Application ELF SHA-256
- Individual artifact SHA-256 values

Git hashes are never substituted for firmware versions. An uncommitted working
tree is not represented as an exact reproduction of the previous commit.

## 7. Artifact Naming

| Artifact | Filename Pattern |
|---|---|
| Application binary | `FigLicious-<version>-<board>-app.bin` |
| Bootloader binary | `FigLicious-<version>-<board>-bootloader.bin` |
| Partition table | `FigLicious-<version>-<board>-partition.bin` |
| Merged flashable | `FigLicious-<version>-<board>-full.bin` |

Hardware profile names remain separate from semantic versions.

## 8. Release Tagging Convention

- Stable release: `v<MAJOR>.<MINOR>.<PATCH>` (e.g., `v0.1.0`)
- Prerelease: `v<MAJOR>.<MINOR>.<PATCH>-<stage>.<N>` (e.g., `v0.1.0-dev.2`)

Tags are created only after explicit authorization.

## 9. Development Artifact Retention

Previous development artifacts (e.g., `0.1.0-dev.1`) are preserved and not
overwritten when new development versions are built. Each version gets its own
directory under `builds/<BOARD>/<VERSION>/`.

---

*This document is part of the permanent FigLicious documentation. It does not
contain private investigation history or developer-specific absolute paths.*