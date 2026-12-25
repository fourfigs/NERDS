# FigLicious Hardware Specification

Permanent hardware documentation for the FigLicious N.E.R.D.S. firmware project.
Supported targets: CYD2USB and C5-35TFT.

## 1. Supported Hardware Targets

| Attribute | CYD2USB | C5-35TFT |
|---|---|---|
| Board | ESP32-2432S0282USB | Waveshare ESP32-C5 Wi-Fi 6 DevKit + Elecrow 3.5-inch SPI TFT |
| SoC | ESP32 (Xtensa LX6, dual-core) | ESP32-C5HR8 rev 1.2 (RISC-V, single-core) |
| Display | 2.8-inch, 320x240 landscape | 3.5-inch, 480x320 landscape |
| Display controller | ILI9341 (project records); ST7789 (Marauder reference — discrepancy) | ST7796 |
| Touchscreen | Resistive (controller unconfirmed) | Capacitive (FT6336U candidate, unconfirmed) |
| Storage | Integrated microSD | Integrated microSD |
| PSRAM | None expected | 8 MB previously reported, unverified |
| Operating without PSRAM | Required | Designed for, PSRAM optional |

## 2. Hardware Compatibility Requirement

FigLicious establishes hardware wiring compatibility as a permanent engineering
requirement. Where practical, alternative firmware must be installable on the
same physical device without rewiring peripherals.

Compatible reference profiles:

- **Pancake** (ESP32-C5-based) — git revision `02528ded8feb242a8400e575b14e489ada1f960b`
- **ESP32 Marauder** (Arduino-ESP32) — git revision `5534e2385089e5bf5ff97da027ffb46882b4e613` (tag v1.22.0)

Reference repositories are treated as read-only hardware references. No firmware
implementations are copied. Active preprocessor definitions, conditional
compilation, board variants, and initialization code were independently
verified rather than relying exclusively on README tables.

Applicable Marauder profile: `MARAUDER_CYD_2USB` for CYD2USB, `MARAUDER_PANCAKE`
for C5-35TFT. `MARAUDER_WS_C5_35` is explicitly not used, as it represents a
different physical hardware assembly.

## 3. C5-35TFT Pin Assignments

### Display (SPI2)

| Signal | GPIO | Direction | Classification | Source |
|---|---|---|---|---|
| SCK | 23 | Output | Source verified | Pancake main.c |
| MOSI | 24 | Output | Source verified | Pancake main.c |
| MISO | 4 | Input | Source verified | Pancake main.c |
| CS | 5 | Output | Source verified | Pancake main.c |
| DC/RS | 3 | Output | Source verified | Pancake main.c |
| RST | 2 | Output | Source verified | Pancake main.c |
| BACKLIGHT | 26 | Output | Compatibility reservation | Pancake main.c, reserved |

### Capacitive Touchscreen (I2C)

| Signal | GPIO | Direction | Classification | Source |
|---|---|---|---|---|
| SDA | 9 | Bidirectional | Source verified | Pancake main.c |
| SCL | 10 | Bidirectional | Source verified | Pancake main.c |
| RST | 8 | Output | Source verified | Pancake main.c |
| INT | 25 | Input | Source verified | Pancake main.c |

Touch controller: FT6336U is a reference candidate from Pancake. The actual
Elecrow controller identity is **unresolved** pending physical verification.

### microSD (SPI2, shared with display)

| Signal | GPIO | Direction | Classification | Source |
|---|---|---|---|---|
| SCK | 23 | Output | Source verified | Pancake wifi_common.h |
| MOSI | 24 | Output | Source verified | Pancake wifi_common.h |
| MISO | 4 | Input | Source verified | Pancake wifi_common.h |
| CS | 7 | Output | Source verified | Pancake wifi_common.h |

Display and microSD share SPI2 with independent chip selects (display CS=5,
SD CS=7). SD card must be placed into SPI mode before other peripherals
communicate on the shared bus.

### Additional Compatibility Reservations

| Signal | GPIO | Direction | Classification | Notes |
|---|---|---|---|---|
| Battery ADC | 6 | Input | Compatibility reservation | GPIO6 repurposed from LCD_CS in Pancake |
| GPS TX | 13 | Output | Compatibility reservation | Direction from controller perspective |
| GPS RX | 14 | Input | Compatibility reservation | Direction from controller perspective |
| NeoPixel | 27 | Output | Compatibility reservation | From Pancake wifi_common.h |

UART signal direction must be verified from the controller's perspective before
treating GPS assignments as final.

### Backlight Configuration

The previously tested display backlight on C5-35TFT was connected directly to
3V3 (fixed hardware backlight, no GPIO control). GPIO26 is reserved as a
potential GPIO-controlled backlight option. **Do not enable GPIO26 output unless
the corresponding physical connection and electrical interface are verified.**

Support both configurations:
- Fixed hardware backlight (tied to 3V3)

## 4. CYD2USB Pin Assignments

### Display (SPI)

| Signal | GPIO | Direction | Classification | Source |
|---|---|---|---|---|
| SCK | 14 | Output | Source verified | Marauder User_Setup_cyd_2usb.h |
| MOSI | 13 | Output | Source verified | Marauder User_Setup_cyd_2usb.h |
| MISO | 12 | Input | Source verified | Marauder User_Setup_cyd_2usb.h |
| CS | 15 | Output | Source verified | Marauder User_Setup_cyd_2usb.h |
| DC | 2 | Output | Source verified | Marauder User_Setup_cyd_2usb.h |
| RST | -1 | — | Source verified | Connected to RST or 3.3V (no GPIO) |
| BACKLIGHT | 21 | Output | Source verified | Marauder User_Setup_cyd_2usb.h |

### Resistive Touchscreen (SPI)

| Signal | GPIO | Direction | Classification | Source |
|---|---|---|---|---|
| SCK | 25 | Output | Source verified | Marauder User_Setup_cyd_2usb.h |
| MOSI | 32 | Output | Source verified | Marauder User_Setup_cyd_2usb.h |
| MISO | 39 | Input | Source verified | Marauder User_Setup_cyd_2usb.h |
| CS | 33 | Output | Source verified | Marauder User_Setup_cyd_2usb.h |
| IRQ | 36 | Input | Source verified | Marauder User_Setup_cyd_2usb.h |

Touch controller: unconfirmed (XPT2046 probable). Classification: unresolved.

### microSD (SPI)

| Signal | GPIO | Direction | Classification | Source |
|---|---|---|---|---|
| SCK | 18 | Output | Source verified | Marauder User_Setup_cyd_2usb.h |
| MOSI | 23 | Output | Source verified | Marauder User_Setup_cyd_2usb.h |
| MISO | 19 | Input | Source verified | Marauder User_Setup_cyd_2usb.h |
| CS | 5 | Output | Source verified | Marauder User_Setup_cyd_2usb.h |

CYD2USB has three separate physical SPI signal groups for display, touchscreen,
and storage. These are supported using the ESP32's two general-purpose SPI
controllers (SPI2 and SPI3), with an appropriate alternative transport (I2C or
bit-banged SPI) for the remaining peripheral. Physically separate wiring must
not be arbitrarily merged or pins reassigned.

## 5. Display Controller Discrepancy (CYD2USB)

**Conflicting assignments identified:**

- Marauder `User_Setup_cyd_2usb.h` enables `ST7789_DRIVER` with 240x320 resolution.
- Existing FigLicious project records identify `ILI9341` with 320x240 resolution.

This discrepancy is **unresolved**. Do not select a final panel driver solely
from the board product name. The hardware abstraction must preserve the ability
to accommodate verified hardware revisions without duplicating the application.

## 6. GPIO Compatibility and Electrical Review

| Review Area | CYD2USB | C5-35TFT |
|---|---|---|
| Boot strapping pins | Unresolved | Unresolved |
| Flash/PSRAM reservations | No PSRAM expected | SPI1 reserved for flash/PSRAM |
| USB and serial interfaces | Unresolved | Unresolved |
| Input-only GPIO restrictions | Unresolved | Unresolved |
| Onboard peripherals | Unresolved | NeoPixel on GPIO27 |
| Pull-up/pull-down requirements | Unresolved | Unresolved |
| Chip-select startup states | Unresolved | Unresolved |
| Backlight control circuitry | GPIO21 | GPIO26 reserved / fixed 3V3 |
| ADC restrictions | Unresolved | GPIO6 repurposed from LCD_CS |
| Shared peripheral conflicts | Three separate SPI groups | Display+SD share SPI2 |
| Hardware revision differences | Unresolved | ESP32-C5HR8 rev 1.2 observed |

Each GPIO assignment is classified as:
- **Physically verified** — confirmed by measurement on the actual device
- **Source verified** — confirmed from reference firmware source code
- **Manufacturer documented** — confirmed from vendor documentation
- **Compatibility reservation** — reserved for future use, not yet active
- **Proposed** — recommended but not verified
- **Unresolved** — unknown, requires investigation
- **Conflicting** — conflicting sources require resolution

No assignment is silently resolved. Conflicts are documented above.

## 7. SPI Bus Architecture

| Attribute | CYD2USB (ESP32) | C5-35TFT (ESP32-C5) |
|---|---|---|
| General-purpose SPI controllers | SPI2, SPI3 | SPI2 only |
| SPI1 role | Flash/PSRAM | Flash/PSRAM |
| Display bus | SPI host (TBD) | SPI2 (shared with SD) |
| SD bus | SPI host (TBD) | SPI2 (shared with display) |
| Touchscreen bus | SPI (resistive) | I2C (capacitive) |
| Bus arbitration | ESP-IDF public API | ESP-IDF public API |

ESP32-C5 has only one general-purpose SPI controller (SPI2). Display and
microSD must share SPI2 with independent chip selects. `spi_bus_lock_get_by_id()`
is a private ESP-IDF interface and must not be used in application code. Use
`spi_device_acquire_bus()` / `spi_device_release_bus()` only where explicit
exclusive ownership is justified.

## 8. Compatibility Matrix

| Feature | Pancake Reference | Marauder Reference | FigLicious Target |
|---|---|---|---|
| C5-35TFT display | ST7796, 480x320 | ST7796 (Pancake profile) | ST7796 |
| C5-35TFT touch | FT6336U (I2C) | FT6336 (I2C-only) | FT6336U candidate |
| C5-35TFT SD | Shared SPI2, CS=7 | HAS_C5_SD | Shared SPI2, CS=7 |
| C5-35TFT backlight | GPIO26 | GPIO26 | GPIO26 reserved / fixed 3V3 |
| CYD2USB display | — | ST7789 (Marauder) | ILI9341 vs ST7789 (conflict) |
| CYD2USB touch | — | Resistive, TOUCH_CS=33 | Resistive, controller unknown |
| CYD2USB SD | — | CS=5 | CS=5 |

## 9. Unresolved Assignments

| ID | Target | Assignment | Classification | Required Action |
|---|---|---|---|---|
| HW-001 | CYD2USB | Display controller | Conflicting | Resolve ILI9341 vs ST7789 |
| HW-002 | CYD2USB | Touch controller | Unresolved | Identify resistive touch IC |
| HW-003 | C5-35TFT | Touch controller | Unresolved | Verify FT6336U or alternative |
| HW-004 | C5-35TFT | PSRAM presence | Unresolved | Verify 8 MB PSRAM |
| HW-005 | Both | GPIO boot strapping | Unresolved | Document restricted pins |
| HW-006 | Both | Chip-select startup states | Unresolved | Verify idle CS levels |
| HW-007 | C5-35TFT | Backlight circuitry | Unresolved | Verify 3V3-tied vs GPIO26 |
| HW-008 | Both | Flash capacity | Unresolved | Verify flash size |

All unresolved assignments require physical hardware verification. No GPIO
assignments are finalized in this document.

## 10. Connector and Physical Labels

Physical connector labels and pinout diagrams are not available from source
analysis. This section must be completed during physical hardware bring-up with
verified measurements.

## 11. Power Requirements

Power requirements are not verified from source analysis. This section must be
completed during physical hardware bring-up with measured current consumption
for each target.

---
*Source references: Pancake git 02528ded, ESP32 Marauder git 5534e23 (tag v1.22.0).
No absolute local filesystem paths or private investigation history included.*
- GPIO-controlled backlight (GPIO26, pending verification)