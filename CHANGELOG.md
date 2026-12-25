# FigLicious Changelog

**Project:** FigLicious N.E.R.D.S.
**Maintained by:** Four Fig Newtons

## [Unreleased]

### Added

- `scripts/version.py` — Semantic Versioning 2.0.0 management utility
- `scripts/build.py` — Reproducible build and packaging helper
- `docs/VERSIONING.md` — Permanent firmware versioning policy
- `docs/BUILDING.md` — Reproducible build instructions for both targets
- `README.md` — Project overview and quick start
- Build artifacts for `0.1.0-dev.2` under `builds/CYD2USB/0.1.0-dev.2/` and `builds/C5-35TFT/0.1.0-dev.2/`

### Changed

- Root `CMakeLists.txt` — Compile-time board selection via `#ifdef` (no runtime string comparison); VERSION integrated with ESP-IDF `PROJECT_VER`; SemVer validation and length rejection
- `VERSION` — Updated from `0.1.0-dev.1` to `0.1.0-dev.2`
- `components/recipe_cards/recipe_cards.cpp` — Board selection uses compile-time `#ifdef` with board headers as authoritative sources; no stringification
- `boards/cyd2usb/board.h` and `boards/c5_35tft/board.h` — Marked as authoritative board definition sources
- `main/main.cpp` — Minimal entry point; delegates all lifecycle to `candy_factory_run()`
- `components/candy_factory/` — Owns First Batch initialization, startup diagnostics, and heartbeat with uptime/heap/readiness reporting

### Fixed

- **Board selection defect**: `FIGLICIOUS_BOARD` was defined as a quoted string via CMake, then double-stringified in `recipe_cards.cpp`, causing `strcmp` comparisons to fail and falling into the unknown-board error path (`sour_drops_abort()`). Fixed by using compile-time `#ifdef` board selection with `FIGLICIOUS_BOARD_CYD2USB` / `FIGLICIOUS_BOARD_C5_35TFT`
- **Version integration**: Custom `FIGLICIOUS_VERSION_STRING` did not establish native ESP-IDF application metadata. Fixed by setting `PROJECT_VER` from VERSION before ESP-IDF project initialization
- **Build configuration isolation**: Both targets referenced the same root `sdkconfig`. Fixed by using independent `build/cyd2usb/sdkconfig` and `build/c5_35tft/sdkconfig`

### Removed

- None

### Deprecated

- None

### Security

- None

## [0.1.0-dev.1] — 2026-12-24

### Added

- Phase 06: Compilable native application foundation
- 9 ESP-IDF components: candy_factory, candy_wrapper, recipe_cards, crumb_trail, sour_drops, sugar_rush, tic_tacs, marshmallow, recipe_book
- Board stubs: boards/cyd2usb/, boards/c5_35tft/
- Root CMakeLists.txt, VERSION (0.1.0-dev.1), sdkconfig defaults
- Build artifacts for 0.1.0-dev.1 under builds/CYD2USB/0.1.0-dev.1/ and builds/C5-35TFT/0.1.0-dev.1/

### Changed

- None

### Fixed

- None

### Removed

- None

### Deprecated

- None

### Security

- None

---

*Previous development artifacts (0.1.0-dev.1) are preserved under their original directories and have not been overwritten.*