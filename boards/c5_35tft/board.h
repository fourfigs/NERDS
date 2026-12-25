/*
 * board.h — C5-35TFT board profile (Recipe Cards data)
 *
 * Phase 06: Board definitions for C5-35TFT (ESP32-C5).
 *
 * Authoritative source of C5-35TFT board-specific definitions.
 * Consumed by components/recipe_cards/recipe_cards.cpp.
 *
 * No GPIO assignments are made here — all GPIO assignments remain
 * unresolved pending physical hardware verification. Peripheral
 * initialization is deferred to Phase 07+.
 */

#ifndef BOARD_C5_35TFT_H
#define BOARD_C5_35TFT_H

#ifdef __cplusplus
extern "C" {
#endif

#define BOARD_NAME_C5_35TFT        "c5_35tft"
#define BOARD_PROCESSOR_C5_35TFT   "ESP32-C5"
#define BOARD_REVISION_C5_35TFT    "rev 1.2 (observed, unverified)"
#define BOARD_PSRAM_EXPECTED_C5_35TFT false /* 8 MB previously reported, unverified */

/* Display controller: ST7796 (candidate, unverified). */
#define BOARD_DISPLAY_CONTROLLER_C5_35TFT "ST7796 (candidate, unverified)"

/* Touchscreen: capacitive, FT6336U candidate, unconfirmed. */
#define BOARD_TOUCH_CONTROLLER_C5_35TFT "FT6336U (candidate, unverified)"

#ifdef __cplusplus
}
#endif

#endif /* BOARD_C5_35TFT_H */