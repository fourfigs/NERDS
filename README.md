# FigLicious N.E.R.D.S.

Network Enumeration, Reconnaissance & Diagnostics System — Embedded firmware
for ESP32 and ESP32-C5 hardware targets.

**Maintained by:** Four Fig Newtons
**Framework:** Native ESP-IDF 6.0.0 (no Arduino compatibility)
**Build system:** CMake + Ninja via `idf.py`
**Version:** 0.1.0-dev.3

## Supported Targets

| Target | Board | SoC | Display |
|---|---|---|---|
| CYD2USB | ESP32-2432S0282USB | ESP32 (Xtensa, dual-core) | 2.8-inch, 320x240 |
| C5-35TFT | Waveshare ESP32-C5 Wi-Fi 6 DevKit | ESP32-C5HR8 rev 1.2 (RISC-V, single-core) | 3.5-inch, 480x320 |

## Project Structure

```
FigLicious/
├── CMakeLists.txt          # ESP-IDF project definition
├── VERSION                 # Firmware version (0.1.0-dev.2)
├── sdkconfig.defaults      # Common SDK configuration
├── sdkconfig.defaults.esp32   # CYD2USB-specific defaults
├── sdkconfig.defaults.esp32c5 # C5-35TFT-specific defaults
├── main/
│   ├── CMakeLists.txt
│   └── main.cpp            # app_main entry point
├── components/             # Candy-themed ESP-IDF components
│   ├── candy_factory/      # Application lifecycle
│   ├── candy_wrapper/      # Hardware abstraction
│   ├── recipe_cards/       # Board definitions
│   ├── crumb_trail/        # Logging (ESP_LOG wrapper)
│   ├── sour_drops/         # Error handling (esp_err_t)
│   ├── sugar_rush/         # FreeRTOS context
│   ├── tic_tacs/           # Timing (esp_timer)
│   ├── marshmallow/        # Memory (heap_caps)
│   └── recipe_book/        # Compile-time defaults
├── boards/
│   ├── cyd2usb/board.h
│   └── c5_35tft/board.h
├── scripts/
│   ├── version.py          # Version management utility
│   └── build.py            # Build and packaging helper
├── builds/                 # Generated artifacts (git-ignored)
├── docs/                   # Permanent documentation
├── features/               # Inherited reference (excluded from build)
└── .devtools/              # Private development records (git-ignored)
```

## Build

See `docs/BUILDING.md` for complete instructions.

Quick start:

```bash
source "$HOME/.espressif/v6.0.0/esp-idf/export.sh"
export PATH="$HOME/.espressif/tools/xtensa-esp-elf/esp-15.2.0_20251204/xtensa-esp-elf/bin:$PATH"

# CYD2USB
idf.py -B build/cyd2usb -D SDKCONFIG=build/cyd2usb/sdkconfig set-target esp32
idf.py -B build/cyd2usb -D SDKCONFIG=build/cyd2usb/sdkconfig -D SDKCONFIG_DEFAULTS="sdkconfig.defaults;sdkconfig.defaults.esp32" build

# C5-35TFT
idf.py -B build/c5_35tft -D SDKCONFIG=build/c5_35tft/sdkconfig set-target esp32c5
idf.py -B build/c5_35tft -D SDKCONFIG=build/c5_35tft/sdkconfig -D SDKCONFIG_DEFAULTS="sdkconfig.defaults;sdkconfig.defaults.esp32c5" build
```

Or use the build helper:

```bash
python3 scripts/build.py build all
```

## Version Management

```bash
python3 scripts/version.py show
python3 scripts/version.py validate
python3 scripts/version.py --dry-run bump dev
```

See `docs/VERSIONING.md` for the complete versioning policy.

## Expected Serial Output

```
[FIGLICIOUS] Opening the Candy Factory...
[FIGLICIOUS] N.E.R.D.S.
[FIGLICIOUS] Firmware: 0.1.0-dev.3
[FIGLICIOUS] Developer: Four Fig Newtons

[FIRST_BATCH] Initializing application
[RECIPE_CARDS] Board: cyd2usb
[RECIPE_CARDS] Processor: ESP32
[RECIPE_CARDS] Revision: unspecified
[RECIPE_CARDS] Reset reason: Power-on

[MARSHMALLOW] Total internal heap: <bytes>
[MARSHMALLOW] Available internal heap: <bytes>
[MARSHMALLOW] Minimum free internal heap: <bytes>
[MARSHMALLOW] Largest contiguous free allocation: <bytes>
[MARSHMALLOW] DMA-capable memory: <bytes>
[MARSHMALLOW] PSRAM: not expected / disabled
[MARSHMALLOW] Current task stack high-water mark: <bytes>

[RECIPE BOOK] Configuration loaded (compile-time defaults, read-only)
[CANDY_FACTORY] Initialization complete
[CANDY_FACTORY] Application ready

[CANDY_FACTORY] Heartbeat: OK uptime=<ms>ms free_heap=<bytes> min_free_heap=<bytes> ready=1
```

## Phase Status

| Phase | Name | Status |
|---|---|---|
| 06A | Compilable native application foundation (with versioning & corrections) | COMPLETE |
| 07 | Display, touchscreen and storage integration | NOT_STARTED |
| 08 | Interactive dashboard and navigation | NOT_STARTED |

## License

See `features/LICENSE` for inherited reference code licensing. First-party
Phase 06A code is maintained by Four Fig Newtons.