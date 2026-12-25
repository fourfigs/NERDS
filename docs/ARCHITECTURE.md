# FigLicious Architecture

Permanent architecture specification for the FigLicious N.E.R.D.S. firmware
project (Network Enumeration, Reconnaissance & Diagnostics System).

Maintained by Four Fig Newtons.

## 1. Purpose and Scope

This document defines the native ESP-IDF application architecture for FigLicious,
covering component responsibilities, execution model, hardware abstraction,
memory strategy, bus ownership, storage ownership, error recovery, and the
Phase 06 implementation contract. It is the authoritative technical reference
for developers and future contributors.

Hardware-specific pin assignments live in docs/HARDWARE.md. This document
references HARDWARE.md rather than duplicating pin tables.

## 2. Approved Engineering Direction

- Native ESP-IDF 6.0.0 as the preferred baseline (pending compilation validation)
- Native CMake build system with idf.py as the authoritative build tool
- C and C++ as appropriate; no Arduino compatibility layer
- FreeRTOS for task scheduling
- LVGL 9 with esp_lvgl_port for graphics (Phase 07+)
- Native ESP-IDF peripheral interfaces (esp_lcd, esp_lcd_touch, SPI master, NVS, FatFs)
- Shared application architecture supporting both CYD2USB and C5-35TFT
- Hardware-specific board profiles isolating target differences
- Modular, maintainable component design

Engineering priorities, in order:

1. Stability
2. Correctness
3. Maintainability
4. Resource efficiency
5. Performance
6. Extensibility
7. Visual polish

## 3. Hardware Targets

| Attribute | CYD2USB | C5-35TFT |
|---|---|---|
| Board | ESP32-2432S0282USB | Waveshare ESP32-C5 Wi-Fi 6 DevKit + Elecrow 3.5-inch SPI TFT |
| SoC | ESP32 (Xtensa, dual-core) | ESP32-C5HR8 rev 1.2 (RISC-V, single-core) |
| Display | 2.8-inch, 320x240 | 3.5-inch, 480x320 |
| SPI controllers | SPI2 + SPI3 (general-purpose) | SPI2 only (general-purpose) |
| PSRAM | None expected | 8 MB previously reported, unverified |

See docs/HARDWARE.md for complete pin assignments, bus relationships, and

## 4. Project Structure

```
FigLicious/
├── CMakeLists.txt
├── VERSION
├── sdkconfig.defaults
├── sdkconfig.defaults.esp32
├── sdkconfig.defaults.esp32c5
├── main/
│   ├── CMakeLists.txt
│   ├── idf_component.yml
│   └── main.cpp            (app_main, Candy Factory)
├── components/
│   ├── candy_factory/      (Application lifecycle, First Batch init)
│   ├── candy_wrapper/      (Hardware abstraction, consumes Recipe Cards)
│   ├── recipe_book/        (NVS configuration)
│   ├── crumb_trail/        (ESP_LOG logging wrapper)
│   ├── sour_drops/         (Error code mapping)
│   ├── sugar_rush/         (FreeRTOS task/table management)
│   ├── tic_tacs/           (esp_timer services)
│   ├── marshmallow/        (heap_caps memory management)
│   ├── ingredient_cabinet/ (Mutex/resource arbitration)
│   ├── candy_conveyor/     (Queues/task notifications)
│   ├── sprinkle_shower/    (esp_event pub/sub)
│   ├── candy_pantry/       (FatFs filesystem operations)
│   ├── candy_jar/          (sdspi_host physical SD interface)
│   ├── candy_cassette/     (Session record/replay)
│   ├── candy_carousel/     (Module manager)
│   ├── gumdrop/            (esp_lcd display)
│   ├── sticky_fingers/     (esp_lcd_touch)
│   ├── candy_compass/      (Navigation/routing)
│   ├── candy_shop/         (Main menu)
│   ├── candy_counter/      (Dashboard)
│   ├── secret_recipe/      (Settings UI)
│   ├── sprinkles/          (User notifications)
│   ├── figgy/              (Mascot)
│   └── mixing_bowl/        (Shared utilities)
├── boards/
│   ├── cyd2usb/
│   │   ├── board.h
│   │   └── partitions.csv
│   └── c5_35tft/
│       ├── board.h
│       └── partitions.csv
├── assets/
├── tests/
├── docs/
├── features/               (Inherited reference — excluded from compilation)
├── scripts/
└── .devtools/              (Private, git-ignored)
```

### 4.1 Board Profile Location

One authoritative location for board profiles: `boards/cyd2usb/` and
`boards/c5_35tft/`. Recipe Cards consumes these definitions; Candy Wrapper
consumes Recipe Cards. Board definitions are **not** duplicated inside Candy
Wrapper.

CMake and Kconfig select and register the appropriate board profile via a
`FIGLICIOUS_BOARD` choice. Incompatible combinations of `IDF_TARGET` and
selected board profile produce a Kconfig error at menuconfig time.

### 4.2 Entry Point

One application entry point: `main/main.cpp` containing `app_main()`. Candy
Factory owns the application lifecycle. First Batch owns initialization
sequencing. `app_main` is defined in exactly one component.

### 4.3 Inherited Reference Implementations

The `features/` directory contains inherited reference implementations from
HaleHound and DroneHunter. These are read-only reference material and are
**excluded from the production compilation environment**. No inherited code is
compiled into FigLicious firmware.

## 5. Component Architecture

### 5.1 Component Responsibilities

| Component | Purpose | Dependencies | Resource Ownership | Priority |
|---|---|---|---|---|
| Candy Factory | Application lifecycle; owns app_main; task creation; controlled shutdown | All foundation components | app_main thread, task handles | P0 |
| First Batch | Ordered initialization sequence | Candy Wrapper, Recipe Book, Marshmallow, Crumb Trail | None (sequencer) | P0 |
| Candy Wrapper | Hardware abstraction; DisplayInterface, TouchscreenInterface, StorageInterface | Recipe Cards, board profiles | Interface registrations | P0 |
| Recipe Cards | Per-board GPIO, SPI, panel, touch, SD definitions | None | Board config data | P0 |
| Sugar Rush | FreeRTOS task/stack/priority table | FreeRTOS | Task creation API | P0 |
| Sprinkle Shower | esp_event pub/sub bus | esp_event | Event loop handles | P1 |
| Marshmallow | heap_caps allocation, PSRAM tracking, minimum heap reserve | heap_caps | Allocation tracking | P0 |
| Recipe Book | NVS preferences, versioning, defaults, corruption recovery | NVS | NVS namespaces | P0 |
| Crumb Trail | Centralized ESP_LOG output | ESP_LOG | Log tags/buffers | P0 |
| Sour Drops | ESP_ERR mapping, recovery actions | None | Error tables | P0 |
| Ingredient Cabinet | Mutexes, single-active-device bus arbitration | FreeRTOS mutexes | Mutex handles | P1 |
| Candy Conveyor | Point-to-point queues/task notifications | FreeRTOS queues | Queue handles | P1 |
| Tic Tacs | esp_timer wall/elapsed time, software timers | esp_timer | Timer handles | P1 |
| Candy Pantry | FatFs directory/file operations | FatFs, esp_vfs_fat | File/directory handles | P1 |
| Candy Jar | sdspi_host physical SD interface | sdspi_host, SPI bus | SD card handle | P1 |
| Candy Cassette | Session record/load/replay | Candy Pantry, Candy Jar | Session files | P2 |
| Gumdrop | esp_lcd panel + display flushing | Candy Wrapper, SPI bus | Panel handle | P1 |
| Sticky Fingers | esp_lcd_touch input | Candy Wrapper, SPI/I2C | Touch handle | P1 |
| Candy Compass | Screen transitions, menu index, nav events | Gumdrop, Sticky Fingers | Navigation state | P2 |
| Candy Shop | Main menu tiles | Candy Compass, Gumdrop | Menu UI objects | P2 |
| Candy Counter | Dashboard status tiles | Candy Compass, Gumdrop | Dashboard UI objects | P2 |
| Secret Recipe | Settings UI over NVS | Recipe Book, Gumdrop | Settings UI objects | P2 |
| Sprinkles | On-screen notifications | Gumdrop, LEDC | Notification UI objects | P2 |
| Candy Carousel | Module registration, availability, lifecycle | None | Module registry | P3 |
| Figgy | Mascot/about screen | Gumdrop | Mascot UI objects | P3 |

### 5.2 Dependency Rules

- No circular dependencies.
- UI components depend on HAL; HAL depends on Recipe Cards; services depend on foundation; nothing depends on UI.
- Candy Factory depends on all foundation components at the top of the hierarchy.
- Candy Wrapper depends on Recipe Cards (board data) but not on specific GPIO values.
- Candy Pantry depends on Candy Jar (physical SD) but not on display or touch.

### 5.3 Component Consolidation

Candy Dictionary identities are logical responsibilities, not mandated ESP-IDF
components. Closely related responsibilities are consolidated where technically
appropriate:

- **Crumb Trail** — logging wrapper around `ESP_LOG`; may be header-only where no state is needed.
- **Tic Tacs** — `esp_timer` wrapper; single module, not necessarily a standalone component.
- **Sour Drops** — `ESP_ERR` mapping helpers; utility under Mixing Bowl or small standalone component.
- **Candy Conveyor** — queues/task notifications; can live within Sugar Rush or as a lightweight component.
- **Ingredient Cabinet** — justified as standalone component due to bus arbitration ownership.

Independent components are justified where independent resource ownership or
lifecycle exists. C++ virtual interfaces are justified only where multiple
runtime implementations are needed (e.g., board-specific display/touch).

Empty placeholder components are **not** created for future functionality.

## 6. Application Lifecycle

### 6.1 Initialization Stages

Mandatory stages (failure aborts initialization):

1. Early logging (Crumb Trail)
2. Reset reason identification (esp_system)
3. Board identification (Recipe Cards / Candy Wrapper)
4. Memory inspection (Marshmallow)
5. NVS initialization (Recipe Book)
6. Configuration loading (Recipe Book)

Optional/degraded stages (failure enters recovery or disables service):

7. Bus initialization (Candy Wrapper) — failure degrades affected peripherals
8. Display initialization (Gumdrop) — failure enters recovery screen
9. Touchscreen initialization (Sticky Fingers) — failure disables touch input
10. Storage initialization (Candy Jar / Candy Pantry) — missing SD continues degraded
11. Graphics initialization (LVGL) — Phase 07+
12. Service initialization (all services)
13. Dashboard startup (Candy Counter / Candy Shop) — Phase 08+

### 6.2 Failure Behavior

| Failure | Action |
|---|---|
| NVS init fails | Load factory defaults, continue |
| Missing microSD | Continue degraded; storage services disabled |
| Failed filesystem mount | Continue degraded; no automatic formatting |
| Display init fails | Enter recovery screen (serial-only operation) |
| Touch init fails | Disable touch input; continue with serial/UI fallback |
| Bus init fails | Degrade affected peripherals; continue with others |
| Memory allocation fails | Abort with error (Sour Drops) |

Missing or damaged microSD must not prevent basic application operation.

### 6.3 Normal Operation

- Ordered initialization completes
- Serial heartbeat runs (Phase 06)
- Service tasks execute per Sugar Rush table
- LVGL tick and UI rendering (Phase 07+)
- Watchdog fed in service loop (Jawbreaker, Phase 08+)

### 6.4 Degraded Operation

- Storage unavailable: Candy Pantry/Candy Jar/Candy Cassette disabled via Ingredient Cabinet
- Display unavailable: Serial logging continues; UI components no-op
- Touch unavailable: Navigation via serial commands or default screen

### 6.5 Recovery and Controlled Restart

- Controlled restart via Candy Factory shutdown sequence
- First Batch re-runs initialization on restart
- Watchdog timeout triggers reset (Jawbreaker)
- No automatic partition erasure or destructive NVS recovery

## 7. Hardware Abstraction

### 7.1 Strategy

Hardware-specific differences are isolated within board profiles (`boards/`)
and appropriate drivers. Candy Wrapper exposes C interfaces (DisplayInterface,
TouchscreenInterface, StorageInterface) with board-provided implementations
registered at First Batch init.

No distributed `#ifdef` board-specific conditional compilation in application
or UI logic.

### 7.2 Board Selection

Compile-time board selection via `IDF_TARGET` plus a `FIGLICIOUS_BOARD`
Kconfig choice (`cyd2usb` / `c5_35tft`), set in target-specific
`sdkconfig.defaults.esp32` / `sdkconfig.defaults.esp32c5`.

New boards are introduced by adding a `boards/<new>/` directory and Kconfig
choice; no application service changes required.

### 7.3 Interface Boundaries

- **DisplayInterface** — panel init, flush, backlight, dimensions
- **TouchscreenInterface** — touch read, calibration, interrupt handling
- **StorageInterface** — card detect, mount, file operations

## 8. SPI and Peripheral Bus Management

### 8.1 Bus Ownership

| Target | SPI Host 1 | SPI Host 2 | Other buses |
|---|---|---|---|
| CYD2USB (ESP32) | Display (SPI2 or SPI3) | SD (SPI3 or SPI2) | Touch: SPI |
| C5-35TFT (ESP32-C5) | Display + SD share SPI2 | N/A (SPI1 = flash/PSRAM) | Touch: I2C |

ESP32-C5 has only one general-purpose SPI controller (SPI2). Display and
microSD share SPI2 with independent chip selects. SD card must be placed into
SPI mode before other peripherals communicate on the shared bus.

### 8.2 Shared SPI Startup Sequence

1. SPI bus initialization (host selected by board profile; CS pins inactive/high)
2. SD card SPI-mode initialization (card detect, CMD0 reset, ACMD41)
3. Filesystem mount attempt (FatFs + esp_vfs_fat) — distinct from physical init
4. Display initialization (panel reset, esp_lcd bus attach, device add)
5. Touchscreen initialization (after display is stable)
6. Deferred storage recovery retry with bounded backoff if mount failed

Physical SD initialization is distinct from successful filesystem mounting.
Missing storage must not prevent basic application operation. No automatic
formatting of failed filesystems.

### 8.3 Bus Arbitration

ESP-IDF provides native SPI bus arbitration via the SPI master driver.
`spi_bus_lock_get_by_id()` is a private interface (`esp_private/`) and must not
be used in application code. `spi_device_acquire_bus()` /
`spi_device_release_bus()` are evaluated only where explicit exclusive
ownership is justified. Bounded application-level behavior is provided where
the API requires `portMAX_DELAY`.

esp_lcd and SDSPI drivers manage their respective device handles through
supported interfaces. No redundant bus registration.

### 8.4 DMA

`SPI_TRANS_DMA_USE_PSRAM` is a transaction-level flag (defined in
`driver/spi_master.h`), not a device attachment flag. Direct PSRAM DMA is
retained as a future optimization requiring independent validation. Internal
DMA-capable SRAM buffers are the initial conservative implementation.

## 9. Memory and Rendering Strategy

### 9.1 Framebuffer Calculations (RGB565, 2 bytes/pixel)

| Configuration | CYD2USB (320x240) | C5-35TFT (480x320) |
|---|---|---|
| Full framebuffer | 153,600 bytes | 307,200 bytes |
| Double framebuffer | 307,200 bytes | 614,400 bytes |
| Single 20-line buffer | 12,800 bytes | 25,600 bytes |
| Single 40-line buffer | 25,600 bytes | 51,200 bytes |
| Double 20-line buffers | 25,600 bytes | 51,200 bytes |
| Double 40-line buffers | 51,200 bytes | 102,400 bytes |

### 9.2 Provisional Rendering Configurations

| Target | Format | Strategy | Buffer | Bytes | Memory |
|---|---|---|---|---|---|
| CYD2USB | RGB565 | Partial rendering | Single 20-line | 12,800 | Internal DMA SRAM |
| C5-35TFT | RGB565 | Partial rendering | Single 40-line | 38,400 | Internal DMA SRAM |

Single and double buffering are evaluated in Phase 07. Buffer configuration
selection is based on measurable criteria:

- Available internal heap
- Largest contiguous allocation
- Minimum free heap reserve
- Frame rendering time
- Display transfer time
- UI responsiveness
- Storage latency
- CPU utilization

Direct PSRAM DMA and double buffering are future measured optimization
opportunities. No graphics dependencies are introduced in Phase 06.

## 10. FreeRTOS Execution Model

### 10.1 Task Table (Provisional)

| Task | Responsibility | Priority | Stack (est.) | Blocking | Activation |
|---|---|---|---|---|---|
| main_service | Init sequence, service dispatch, serial heartbeat | High | 8 KB | Queue/notification wait | app_main |
| lvgl_tick | LVGL timer/task handler (Phase 07+) | Medium | 6 KB | esp_timer/semaphore | esp_lvgl_port |
| storage_io | Blocking SD/card ops (Phase 07+) | Low | 8 KB | Semaphore wait | Candy Pantry |
| diagnostics | Periodic hardware checks (within main_service) | Low | 4 KB | Timer wait | Tic Tacs |

All values are **provisional** pending measurement.

### 10.2 Phase Requirements

- **Phase 06**: Single-task model (`main_service`) supporting init, heartbeat, memory diagnostics
- **Phase 07**: LVGL integration via esp_lvgl_port (owns its task/timer), storage task if blocking ops justified
- **Phase 08**: Navigation/dashboard within existing UI execution context

No task per feature. `esp_lvgl_port` task and timer ownership investigated
before any independent LVGL task is proposed, preventing duplicate LVGL
execution tasks, tick sources, or timer handlers.

Initially, periodic diagnostics run within `main_service` context. A dedicated
storage task is introduced only when required by blocking storage operations.

### 10.3 Constraints

- Works correctly on single-core ESP32-C5 and dual-core ESP32
- No multiple cores required for correct operation
- No busy-wait loops or unnecessary polling
- Watchdog fed in service loop
- Interrupts: GPIO touch/SD detect only

## 11. Configuration and Storage

### 11.1 Ownership Boundaries

| Component | Responsibility | Storage Medium |
|---|---|---|
| Recipe Book | NVS configuration, versioning, defaults | NVS |
| Candy Pantry | Filesystem/directory/file operations | FatFs + microSD |
| Candy Jar | Physical SD interface | sdspi_host + SPI |
| Secret Recipe | Settings UI over NVS | NVS (via Recipe Book) |
| Candy Cassette | Session record/load/replay | FatFs-backed session files |
| Crumb Trail | Application logging | ESP_LOG (RAM/serial) |

### 11.2 NVS Behavior

- Factory defaults loaded on first boot or corruption
- Configuration versioning with schema migration
- Atomic updates where practical
- Write frequency minimized to reduce flash wear
- Corruption recovery: load defaults, continue operation
- No sensitive information stored in source files or public diagnostics

### 11.3 Storage Unavailable Behavior

Missing or damaged microSD does not prevent boot. Storage services are
disabled via Ingredient Cabinet. Application operates with reduced
functionality. Filesystem corruption does not trigger automatic formatting.

## 12. Module Architecture (Candy Carousel)

Candy Carousel is the general module manager:

- **Registration**: Modules register capabilities at init
- **Capability requirements**: Declared per module
- **Availability**: Queryable at runtime
- **Initialization**: Called by Candy Carousel after registration
- **Activation/Deactivation**: Module lifecycle control
- **Suspension**: Temporary pause with resource retention
- **Resource ownership**: Module owns allocated resources; released on deactivation
- **Failure isolation**: Module failure does not crash application
- **UI integration**: Modules expose UI elements through Candy Compass
- **Configuration ownership**: Modules own their NVS namespace via Recipe Book
- **Module diagnostics**: Taste Tester integration

No plugin frameworks or runtime loading mechanisms without justification.
Future module implementations are outside Phase 05 scope.

## 13. Build System and Dependencies

### 13.1 Build Configuration

| Item | Configuration |
|---|---|
| Build system | Native ESP-IDF CMake |
| Build tool | idf.py |
| Target selection | `idf.py set-target esp32` / `idf.py set-target esp32c5` |
| Build directories | `build/cyd2usb/`, `build/c5_35tft/` (isolated) |
| SDK config | Target-specific `sdkconfig.defaults.esp32` / `.esp32c5` |
| Partition tables | Target-specific `boards/<name>/partitions.csv` |
| Firmware version | `VERSION` file |
| Firmware naming | `NERDS-{version}-{device}.bin` |

### 13.2 Build Commands

CYD2USB:

```
idf.py set-target esp32
idf.py -B build/cyd2usb -D SDKCONFIG_DEFAULTS="sdkconfig.defaults;sdkconfig.defaults.esp32" build
```

C5-35TFT:

```
idf.py set-target esp32c5
idf.py -B build/c5_35tft -D SDKCONFIG_DEFAULTS="sdkconfig.defaults;sdkconfig.defaults.esp32c5" build
```

Building one target cannot overwrite the other's build configuration due to
separate `-B` directories and generated `sdkconfig` files.

### 13.3 Dependency Classification

**Built-in ESP-IDF components:**
esp_lcd, esp_timer, esp_event, nvs_flash, fatfs, esp_driver_spi, esp_vfs_fat, sdmmc/sdspi

**Managed components (ESP-IDF Component Manager):**
espressif/esp_lcd_ili9341, espressif/esp_lcd_st7796, espressif/esp_lcd_touch
espressif/esp_lvgl_port, lvgl/lvgl

ST7789 support is documented separately due to the CYD2USB controller
discrepancy.

Exact registry identifiers, release compatibility, and supported targets must
be verified against official sources before Phase 07. Graphics dependency
validation does not block Phase 06.

## 14. Error Handling (Sour Drops)

- ESP_ERR codes mapped to recovery actions
- Errors logged via Crumb Trail with technical detail (codes, hardware IDs, conditions)
- User-facing messages via Sprinkles (on-screen) or serial
- No machine-readable output changes without compatibility strategy
- Error messages preserve technical clarity

## 15. Phase 06 Implementation Contract

### 15.1 Minimum Components

- `candy_factory` — Application lifecycle, app_main, First Batch init
- `candy_wrapper` — Hardware abstraction stubs
- `boards/cyd2usb/` and `boards/c5_35tft/` — Board definition stubs
- `crumb_trail` — ESP_LOG logging wrapper
- `sour_drops` — Error code mapping
- `sugar_rush` — FreeRTOS task table
- `tic_tacs` — esp_timer services
- `marshmallow` — heap_caps memory inspection
- `recipe_book` — NVS defaults/read only (no writes)

### 15.2 Files to Create

- Root `CMakeLists.txt`, `VERSION`, `sdkconfig.defaults`, `sdkconfig.defaults.esp32`, `sdkconfig.defaults.esp32c5`
- `main/CMakeLists.txt`, `main/idf_component.yml`, `main/main.cpp`
- Component CMakeLists.txt + headers for the 9 components above
- `boards/cyd2usb/board.h`, `boards/c5_35tft/board.h`, partition tables

### 15.3 Initialization Order

`app_main` → early logging → reset reason → board ID → memory inspect → NVS init → load config → serial heartbeat → idle

### 15.4 Build Commands

As specified in Section 13.2.

### 15.5 Expected Serial Output

```
[FIGLICIOUS] Opening the Candy Factory...
[FIRST_BATCH] Initialization stage: reset reason
[FIRST_BATCH] Initialization stage: board identification
[FIRST_BATCH] Initialization stage: memory inspection
[CRUMB TRAIL] Logging initialized
[RECIPE BOOK] Configuration loaded
[CANDY FACTORY] Heartbeat: OK
```

### 15.6 Acceptance Criteria

- Clean build on both targets
- Successful boot on both targets
- Repeated restart without crash
- Stable heap (no unbounded growth)
- Serial heartbeat present

### 15.7 Deferred Functionality

- Display initialization (Gumdrop)
- Touchscreen initialization (Sticky Fingers)
- SD initialization (Candy Jar / Candy Pantry)
- LVGL and graphics
- Dashboard and navigation (Candy Counter / Candy Shop / Candy Compass)
- Advanced module management (Candy Carousel)
- NVS writes
- Optional peripherals

### 15.8 Known Unresolved Dependencies

- Display controller for CYD2USB (ILI9341 vs ST7789 conflict)
- Touch controller for C5-35TFT (FT6336U candidate)
- GPIO assignments (none finalized)
- PSRAM presence on C5-35TFT (8 MB previously reported, unverified)

## 16. Testing and Acceptance

### 16.1 Validation Categories

| Category | Scope |
|---|---|
| Static verification | Code review, naming consistency, dependency classification |
| Compilation verification | Clean builds on both targets |
| Automated testing | Host-based unit tests where practical |
| Hardware validation | Physical device testing (not yet performed) |
| Manual acceptance testing | Developer verification of boot, heartbeat, restart |

### 16.2 Phase 06 Validation

- Clean build (both targets) — PASSED
  - CYD2USB (esp32): 139,456 bytes app, 26,128 bytes bootloader
  - C5-35TFT (esp32c5): 165,184 bytes app, 22,192 bytes bootloader
- Successful boot — REQUIRES_PHYSICAL_HARDWARE (no device access)
- Repeated restart — REQUIRES_PHYSICAL_HARDWARE
- Missing peripherals — NOT_APPLICABLE (no peripherals initialized in Phase 06)
- Memory exhaustion — NOT_APPLICABLE
- Heap stability — COMPILATION_VERIFIED (static analysis only, no runtime measurement)

Build verification completed on both targets using ESP-IDF 6.0.0.
Physical hardware validation pending — no device access available.

## 17. Phase 06 Completion Record

Phase 06 (Compilable Native Application Foundation) is complete.

### Files Created (31 production files)

Root: `CMakeLists.txt`, `VERSION`, `sdkconfig.defaults`, `sdkconfig.defaults.esp32`, `sdkconfig.defaults.esp32c5`
`main/`: `CMakeLists.txt`, `main.cpp`
`components/` (9): `candy_factory/`, `candy_wrapper/`, `recipe_cards/`, `crumb_trail/`, `sour_drops/`, `sugar_rush/`, `tic_tacs/`, `marshmallow/`, `recipe_book/`
`boards/`: `cyd2usb/board.h`, `c5_35tft/board.h`

### Architecture Corrections Applied

1. Component consolidation per DEC-0006 §7 — candy identities are logical
   responsibilities, not mandated ESP-IDF components.
2. Obsolete constraint "Do not begin hardware-based reorganization (Phase 06)"
   corrected — board profile stubs are required Phase 06 deliverables.
3. Obsolete constraint "Do not begin candy-themed renaming (Phase 07)" corrected
   — Phase 06 creates new candy-themed component directories per DEC-0005.
4. Git status corrected — repository has 2 commits (not 0 as previously stated).

### Build Artifacts

`builds/CYD2USB/0.1.0-dev.2/` and `builds/C5-35TFT/0.1.0-dev.2/` contain
app, bootloader, partition, merged full binary, SHA-256 checksum manifest,
and build metadata. Previous 0.1.0-dev.1 artifacts preserved.

### Verification Classification

| Type | Status |
|---|---|
| Implementation complete | PASSED |
| Configuration verified | PASSED |
| Compilation verified | PASSED (both targets) |
| Artifact verified | PASSED (SHA-256 manifest) |
| Physical hardware validation | REQUIRES_PHYSICAL_HARDWARE |

### Deferred Functionality (unchanged from Phase 06 scope)

- Display initialization (Gumdrop)
- Touchscreen initialization (Sticky Fingers)
- SD initialization (Candy Jar / Candy Pantry)
- LVGL and graphics
- Dashboard and navigation (Candy Counter / Candy Shop / Candy Compass)
- Advanced module management (Candy Carousel)
- NVS writes
- Optional peripherals

### Known Unresolved Dependencies

- Display controller for CYD2USB (ILI9341 vs ST7789 conflict)
- Touch controller for C5-35TFT (FT6336U candidate)
- GPIO assignments (none finalized)
- PSRAM presence on C5-35TFT (8 MB previously reported, unverified)

---