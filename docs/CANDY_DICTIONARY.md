# FigLicious Candy Dictionary

Permanent naming reference for the FigLicious firmware project
(N.E.R.D.S. — Network Enumeration, Reconnaissance & Diagnostics System).

Maintained by Four Fig Newtons.

## 1. Purpose

This document establishes the permanent candy-themed naming system for the
entire FigLicious project. The candy name identifies the component. The
method describes its responsibility.

The naming system must remain technically readable, searchable, maintainable,
and scalable. This dictionary is the authoritative permanent naming reference.
It synchronizes with Section 11 (Established Candy Dictionary) of
`.clinerules/00-figlicious.md`.

No production source files are renamed by this document. Candy-themed naming
applies to new component directories, C identifier prefixes, logging tags, and
configuration namespaces introduced during implementation phases.

## 2. Identity Approval Status

Each identity carries one of these approval statuses:

- **APPROVED** — cleared for use; implementation may proceed per roadmap priority.
- **RESERVED** — name held for a defined component; component not yet scoped.
- **DEFERRED** — functionality postponed to a future phase; identity retained.

Approval status is independent of implementation status and implementation
priority. An approved identity may have deferred functionality.

## 3. Approved Component Dictionary

| Candy identity | Technical responsibility | Category | Directory | C identifier prefix | Logging tag | Config namespace | Hardware deps | Scope | Priority | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| Candy Factory | Application lifecycle | System | candy_factory/ | candy_factory_ | CANDY_FACTORY | candy_factory | None | Shared | P0 | APPROVED |
| First Batch | Boot and initialization | System | candy_factory/ | first_batch_ | FIRST_BATCH | first_batch | None | Shared | P0 | APPROVED |
| Candy Wrapper | Hardware abstraction | HAL | candy_wrapper/ | candy_wrapper_ | CANDY_WRAPPER | candy_wrapper | BoardProfile | Shared | P0 | APPROVED |
| Recipe Cards | Board definitions | HAL | candy_wrapper/boards/ | recipe_cards_ | RECIPE_CARDS | recipe_cards | Per-board GPIO/display/touch/SD | Target-specific | P0 | APPROVED |
| Sugar Rush | Task scheduling | RTOS | sugar_rush/ | sugar_rush_ | SUGAR_RUSH | sugar_rush | FreeRTOS | Shared | P0 | APPROVED |
| Sprinkle Shower | Publish/subscribe event distribution | Events | sprinkle_shower/ | sprinkle_shower_ | SPRINKLE_SHOWER | sprinkle_shower | esp_event | Shared | P1 | APPROVED |
| Marshmallow | Memory management | Memory | marshmallow/ | marshmallow_ | MARSHMALLOW | marshmallow | heap_caps | Shared | P0 | APPROVED |
| Recipe Book | Configuration management | Config | recipe_book/ | recipe_book_ | RECIPE_BOOK | recipe_book | NVS | Shared | P0 | APPROVED |
| Crumb Trail | Application logging | Diagnostics | crumb_trail/ | crumb_trail_ | CRUMB_TRAIL | crumb_trail | ESP_LOG | Shared | P0 | APPROVED |
| Taste Tester | Hardware diagnostics | Diagnostics | taste_tester/ | taste_tester_ | TASTE_TESTER | taste_tester | heap_caps/esp_chip_info | Shared | P1 | APPROVED |
| Jawbreaker | Watchdog | System | jawbreaker/ | jawbreaker_ | JAWBREAKER | jawbreaker | ESP-IDF watchdog | Shared | P3 | APPROVED |
| Fresh Batch | Firmware updates | System | fresh_batch/ | fresh_batch_ | FRESH_BATCH | fresh_batch | OTA | Shared | DEFERRED | APPROVED |
| Mixing Bowl | Shared utilities | Utils | mixing_bowl/ | mixing_bowl_ | MIXING_BOWL | mixing_bowl | None | Shared | P1 | APPROVED |
| Ingredient Cabinet | Resource ownership | Resources | ingredient_cabinet/ | ingredient_cabinet_ | INGREDIENT_CABINET | ingredient_cabinet | FreeRTOS mutexes | Shared | P1 | APPROVED |
| Sour Drops | Error handling | Errors | sour_drops/ | sour_drops_ | SOUR_DROPS | sour_drops | ESP_ERR | Shared | P0 | APPROVED |
| Candy Conveyor | Direct component-to-component messaging | Comms | candy_conveyor/ | candy_conveyor_ | CANDY_CONVEYOR | candy_conveyor | Queues/task notifications | Shared | P1 | APPROVED |
| Tic Tacs | Time and timer services | Timing | tic_tacs/ | tic_tacs_ | TIC_TACS | tic_tacs | esp_timer | Shared | P1 | APPROVED |
| Candy Cassette | Session recording, loading, replay | Storage | candy_cassette/ | candy_cassette_ | CANDY_CASSETTE | candy_cassette | FatFs / SD card | Shared | P2 | APPROVED |

| Gumdrop | Display | UI | gumdrop/ | gumdrop_ | GUMDROP | gumdrop | esp_lcd panel | Target-specific | P1 | APPROVED |
| Sticky Fingers | Touchscreen | UI | sticky_fingers/ | sticky_fingers_ | STICKY_FINGERS | sticky_fingers | esp_lcd_touch | Target-specific | P1 | APPROVED |
| Jelly Bean | Button | UI | jelly_bean/ | jelly_bean_ | JELLY_BEAN | jelly_bean | GPIO | Target-specific | P3 | APPROVED |
| Candy Shop | Main menu | UI | candy_shop/ | candy_shop_ | CANDY_SHOP | candy_shop | TouchscreenInterface/DisplayInterface | Shared | P2 | APPROVED |
| Candy Counter | Dashboard | UI | candy_counter/ | candy_counter_ | CANDY_COUNTER | candy_counter | DisplayInterface/TouchscreenInterface | Shared | P2 | APPROVED |
| Candy Compass | Navigation and routing | UI | candy_compass/ | candy_compass_ | CANDY_COMPASS | candy_compass | TouchscreenInterface/DisplayInterface | Shared | P2 | APPROVED |
| Secret Recipe | Settings interface | Config/UI | secret_recipe/ | secret_recipe_ | SECRET_RECIPE | secret_recipe | NVS | Shared | P2 | APPROVED |
| Sprinkles | User notifications | UI | sprinkles/ | sprinkles_ | SPRINKLES | sprinkles | DisplayInterface/LEDC | Shared | P2 | APPROVED |
| Candy Pantry | Filesystem and storage management | Storage | candy_pantry/ | candy_pantry_ | CANDY_PANTRY | candy_pantry | FatFs/esp_vfs_fat | Shared | P1 | APPROVED |
| Candy Jar | Physical microSD interface | Storage/HW | candy_jar/ | candy_jar_ | CANDY_JAR | candy_jar | sdspi_host/SPI | Target-specific | P1 | APPROVED |
| Candy Carousel | General module manager | System | candy_carousel/ | candy_carousel_ | CANDY_CAROUSEL | candy_carousel | None | Shared | P3 | APPROVED |
| Chocolate Bar | Battery monitoring and power status | System | chocolate_bar/ | chocolate_bar_ | CHOCOLATE_BAR | chocolate_bar | ADC/fuel gauge | Shared | P3 | Approved, implementation pending |
| Candy Land | Web interface | UI | candy_land/ | candy_land_ | CANDY_LAND | candy_land | Wi-Fi/lwIP | Shared | P3 | Approved, deferred |
| Candy Nap | Sleep and low-power management | System | candy_nap/ | candy_nap_ | CANDY_NAP | candy_nap | esp_pm/sleep APIs | Shared | P3 | Approved, deferred |
| Figgy | Mascot | UI | figgy/ | figgy_ | FIGGY | figgy | None | Shared | P3 | APPROVED |
| Frosting | UI theme management | UI | frosting/ | frosting_ | FROSTING | frosting | DisplayInterface | Shared | P2 | Approved, planned |
| Melting Chocolate | Boot and screen loading display | UI | melting_chocolate/ | melting_chocolate_ | MELTING_CHOCOLATE | melting_chocolate | DisplayInterface | Shared | P2 | Approved, planned |
| Sugar Crash | Power management and low-power mode transitions | System | sugar_crash/ | sugar_crash_ | SUGAR_CRASH | sugar_crash | esp_pm/sleep APIs | Shared | P3 | Approved, deferred |
| Sugar Swirls | UI animation and transition effects | UI | sugar_swirls/ | sugar_swirls_ | SUGAR_SWIRLS | sugar_swirls | DisplayInterface/LVGL | Shared | P3 | Approved, planned |
| Taffy Pull | Progress indicator and operation progress display | UI | taffy_pull/ | taffy_pull_ | TAFFY_PULL | taffy_pull | DisplayInterface | Shared | P2 | Approved, planned |

### Reserved identities

| Candy identity | Technical responsibility | Reason reserved |
|---|---|---|
| Sugar Cube | OLED display | No OLED hardware on CYD2USB or C5-35TFT |
| Fizzy Pop | Buzzer | No buzzer hardware defined |
| Sugar Sparkle | LED | LED control disabled in source (implementation retire-candidate; identity retained) |

### Deferred identities (functionality postponed)

| Candy identity | Technical responsibility | Deferred phase |
|---|---|---|
| Air Taffy | Wi-Fi | Radio subsystem (future phase) |
| Blue Raspberry | Bluetooth Classic | Radio subsystem (future phase) |
| Raspberry Drops | Bluetooth Low Energy | Radio subsystem (future phase) |
| Pop Rocks | NRF24L01 | Radio subsystem (future phase) |
| Licorice | CC1101 | Radio subsystem (future phase) |
| Long Taffy | LoRa | Radio subsystem (future phase) |
| Stretchy Taffy | SX1262 | Radio subsystem (future phase) |
| Saltwater Taffy | SX1276 | Radio subsystem (future phase) |
| Candy Hearts | PN532 | Radio subsystem (future phase) |
| Jelly Rings | RFID | Radio subsystem (future phase) |
| Candy Coins | RC522 | Radio subsystem (future phase) |
| Cinnamon Drops | Infrared | Radio subsystem (future phase) |
| Star Candy | GPS/GNSS | P3 optional |

## 4. Naming Conventions

| Element | Convention | Example |
|---|---|---|
| Component directory | candy-themed snake_case | `tic_tacs/` |
| Source file | snake_case.c/.cpp | `tic_tacs.c` |
| Header file | snake_case.h | `tic_tacs.h` |
| Public function | lowerCamelCase with C prefix | `tic_tacs_init()` |
| Private function | lowerCamelCase with C prefix | internals prefixed `tic_tacs_` |
| Structure | PascalCase | `TicTacsState` |
| Enumeration type | PascalCase | `TicTacsMode` |
| Enumeration value | PascalCase | `Running` |
| Constant | UPPER_SNAKE_CASE | `TIC_TACS_MAX_TIMERS` |
| Preprocessor macro | UPPER_SNAKE_CASE | `TIC_TACS_TICK_MS` |
| ESP-IDF component | candy-themed snake_case | `tic_tacs` |
| Kconfig option | candy-themed prefix | `TIC_TACS_ENABLE` |
| FreeRTOS task | descriptive lowerCamelCase | `tic_tacs_timer_task` |
| Event identifier | UPPER_SNAKE_CASE | `SPRINKLE_SHOWER_EVT_BUTTON` |
| Logging tag | UPPER_SNAKE_CASE | `TIC_TACS` |
| NVS namespace | lower_snake_case | `tic_tacs` |
| Error identifier | UPPER_SNAKE_CASE | `SOUR_DROPS_ERR_TIMEOUT` |
| Hardware profile | technical snake_case | `cyd2usb`, `c5_35tft` |
| UI label | technical sentence case | "Battery Level" |

Rules:

- Use descriptive technical verbs for operations: `init`, `start`, `stop`, `get_status`, `register_module`, `navigate`, `load_session`.
- Avoid excessive candy terminology inside parameters, local variables, and low-level implementation details.
- Keep board identifiers, hardware identifiers, protocol names, and external APIs technically descriptive (e.g., `esp32c5`, `sdspi_host`, `ESP_LOGI`, `ILI9341`).
- Do not rename Espressif APIs, third-party APIs, standard protocols, or hardware identifiers.
- Respect ESP-IDF identifier and storage limitations (Kconfig name length, NVS namespace length, tag length).

## 5. Responsibility Boundaries

Resolved conflicts:

- **Candy Factory** — application lifecycle (owns `app_main`, task creation, shutdown).
- **First Batch** — boot and initialization sequence (called by Candy Factory at startup).
- **Candy Wrapper** — hardware abstraction layer (hides board differences).
- **Recipe Cards** — board definitions (per-board GPIO, display, touch, SD data).
- **Candy Pantry** — filesystem and storage management (FatFs, directory/file operations).
- **Candy Jar** — physical microSD interface (sdspi_host, SPI bus, card detection).
- **Recipe Book** — configuration management (NVS key-value preferences).
- **Secret Recipe** — settings interface (UI for theme, language, brightness).
- **Candy Shop** — main menu (menu tiles, top-level navigation entry).
- **Candy Counter** — dashboard (status bar, system info tiles).
- **Candy Compass** — navigation and routing (screen transitions, menu index, navigation events).
- **Sprinkle Shower** — publish/subscribe event distribution (internal event bus via `esp_event`).
- **Sprinkles** — user-facing notifications (on-screen messages, alerts, low-battery warnings).
- **Ingredient Cabinet** — resource ownership (mutexes, single-active-device arbitration).
- **Marshmallow** — memory management (heap capabilities, PSRAM, allocation tracking).
- **Candy Conveyor** — direct component-to-component messaging (queues, task notifications).
- **Tic Tacs** — timing services (elapsed time, software timers via `esp_timer`).
- **Sugar Rush** — task scheduling and execution management (FreeRTOS task creation/priorities).
- **Crumb Trail** — application logging and diagnostic messages (`ESP_LOG` output).
- **Candy Cassette** — session recording, loading, and replay (FatFs-backed session files).
- **Candy Carousel** — general module registration, availability, and lifecycle management (independent of individual module types).

Boundary notes:

- Candy Conveyor vs Sprinkle Shower: Shower is the pub/sub event bus; Conveyor is direct point-to-point messaging.
- Candy Pantry vs Candy Jar: Pantry manages the filesystem; Jar handles the physical microSD interface.
- Candy Wrapper vs Recipe Cards: Wrapper is the abstraction; Recipe Cards hold the per-board data.

## 6. Branding Consistency

Project identity appears as follows:

- Startup messages: `[FIGLICIOUS] Opening the Candy Factory...`
- Serial diagnostics: `[CRUMB TRAIL] ...`, `[TASTE TESTER] ...`
- Firmware identification: `NERDS-{version}-{device}.bin` (e.g., `NERDS-0.1.0-CYD2USB.bin`)
- About screens: FigLicious N.E.R.D.S. version, board identity, mascot (Figgy)
- Settings screen: "Secret Recipe"
- Build artifacts: `NERDS-{version}-{device}.bin`, produced by the CMake post-build step
- Documentation: candy-themed component names in `docs/CANDY_DICTIONARY.md`
- Version information: `FigLicious N.E.R.D.S. v0.1.0` (board-specific)

Error messages preserve technical clarity:

```
[CANDY JAR] Lid stuck. SD mount failed.
[STAR CANDY] Lost in the galaxy. No GPS fix.
[RECIPE BOOK] Missing recipe. Loading defaults.
[CHOCOLATE BAR] Running out of chocolate. Battery low.
[JAWBREAKER] Watchdog timeout.
[SUGAR CRASH] Entering low-power mode.
```

Technical details (error codes, hardware identifiers, failure conditions, recovery
instructions) are preserved in all messages.

## 7. Synchronization with Section 11

Section 11 of `.clinerules/00-figlicious.md` (Established Candy Dictionary) is
synchronized with this document. The following changes were recorded under
DEC-0005:

- NavigationService → **Candy Compass**
- Time/timer service → **Tic Tacs**
- Session recording/replay → **Candy Cassette**
- Candy Carousel reclassified: radio manager → **general module manager**
- Sugar Sparkle remains an approved identity; its inherited implementation remains a retirement candidate

The following Section 11 identities were added as Approved with implementation
pending, deferred, or planned status:

- **Chocolate Bar** — Battery management (implementation pending)
- **Sugar Crash** — Power management (deferred)
- **Candy Nap** — Sleep management (deferred)
- **Candy Land** — Web interface (deferred)
- **Melting Chocolate** — Loading screen (planned)
- **Taffy Pull** — Progress indicator (planned)
- **Frosting** — Themes (planned)
- **Sugar Swirls** — Animations (planned)

Approval status is independent of implementation status and priority. No
conflicting duplicate definitions are maintained. `docs/CANDY_DICTIONARY.md`
is the authoritative permanent reference; `.clinerules/00-figlicious.md`
Section 11 mirrors it.

## 8. Approval Records

- DEC-0005 — Candy naming and branding architecture (Phase 04)
- Identity approval status, implementation status, and implementation priority are tracked as independent fields.
- Approval of a component identity does not authorize implementation or expansion of project scope.

