# FigLicious — Building

Reproducible build instructions for the FigLicious N.E.R.D.S. firmware.

## Prerequisites

- ESP-IDF 6.0.0 (installed at `$HOME/.espressif/v6.0.0/esp-idf`)
- CMake 4.0.3
- Ninja 1.12.1
- Xtensa GCC/G++ 15.2.0 (for ESP32 / CYD2USB)
- RISC-V GCC/G++ 15.2.0 (for ESP32-C5 / C5-35TFT)

## Environment Activation

Activate the ESP-IDF 6.0.0 environment in each shell session:

```bash
source "$HOME/.espressif/v6.0.0/esp-idf/export.sh"
export PATH="$HOME/.espressif/tools/xtensa-esp-elf/esp-15.2.0_20251204/xtensa-esp-elf/bin:$PATH"
```

Verify toolchains:

```bash
idf.py --version
cmake --version
ninja --version
xtensa-esp32-elf-gcc --version
riscv32-esp-elf-gcc --version
```

## Build Commands

Build configurations are isolated per target. Each target uses its own build
directory and its own generated SDKCONFIG file. No cross-target contamination.

### CYD2USB (ESP32)

```bash
idf.py -B build/cyd2usb -D SDKCONFIG=build/cyd2usb/sdkconfig set-target esp32
idf.py -B build/cyd2usb -D SDKCONFIG=build/cyd2usb/sdkconfig -D SDKCONFIG_DEFAULTS="sdkconfig.defaults;sdkconfig.defaults.esp32" build
```

### C5-35TFT (ESP32-C5)

```bash
idf.py -B build/c5_35tft -D SDKCONFIG=build/c5_35tft/sdkconfig set-target esp32c5
idf.py -B build/c5_35tft -D SDKCONFIG=build/c5_35tft/sdkconfig -D SDKCONFIG_DEFAULTS="sdkconfig.defaults;sdkconfig.defaults.esp32c5" build
```

### Using the Build Helper

```bash
python3 scripts/build.py build all
python3 scripts/build.py build cyd2usb --clean
python3 scripts/build.py build c5_35tft --clean
```

## Build Artifacts

Build outputs are placed in target-specific directories:

```
build/cyd2usb/          # CYD2USB build products
build/c5_35tft/         # C5-35TFT build products
```

Merged flashable binaries and checksums are published under:

```
builds/CYD2USB/0.1.0-dev.2/
builds/C5-35TFT/0.1.0-dev.2/
```

Artifact naming convention:

```
FigLicious-0.1.0-dev.2-CYD2USB-app.bin
FigLicious-0.1.0-dev.2-CYD2USB-bootloader.bin
FigLicious-0.1.0-dev.2-CYD2USB-partition.bin
FigLicious-0.1.0-dev.2-CYD2USB-full.bin

FigLicious-0.1.0-dev.2-C5-35TFT-app.bin
FigLicious-0.1.0-dev.2-C5-35TFT-bootloader.bin
FigLicious-0.1.0-dev.2-C5-35TFT-partition.bin
FigLicious-0.1.0-dev.2-C5-35TFT-full.bin
```

## Flash Offsets

Derived from target-specific build metadata:

| Target | Bootloader | Partition Table | App |
|---|---|---|---|
| CYD2USB (esp32) | 0x1000 | 0x8000 | 0x10000 |
| C5-35TFT (esp32c5) | 0x2000 | 0x8000 | 0x10000 |

## Build Isolation Verification

Building one target cannot overwrite the other's configuration due to separate
`-B` directories, independent `SDKCONFIG` paths, and generated `sdkconfig`
files under `build/<target>/config/`. No manual file editing is required
between builds.

Each `project_description.json` reports a different `config_file` field:

- `build/cyd2usb/project_description.json` → `build/cyd2usb/sdkconfig`
- `build/c5_35tft/project_description.json` → `build/c5_35tft/sdkconfig`

## Path with Spaces

The repository path contains a space (`/Users/trashpanda/New attempt`). All
build commands quote paths correctly. No renaming or relocation of the
repository is required.

## Size Analysis

```bash
idf.py -B build/cyd2usb size
idf.py -B build/c5_35tft size
```

## Clean Build

```bash
idf.py -B build/cyd2usb clean
idf.py -B build/c5_35tft clean
```

Or using the build helper:

```bash
python3 scripts/build.py build all --clean
```

## Board Selection Enforcement

Incompatible `IDF_TARGET`/board profile combinations are rejected at CMake
configure time with a `FATAL_ERROR`. Only `esp32` (cyd2usb) and `esp32c5`
(c5_35tft) are supported.