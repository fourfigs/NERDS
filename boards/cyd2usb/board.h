/*
 * board.h — CYD2USB board profile (Recipe Cards data)
 *
 * Phase 06: Board definitions for CYD2USB (ESP32).
 *
 * Authoritative source of CYD2USB board-specific definitions.
 * Consumed by components/recipe_cards/recipe_cards.cpp.
 *
 * No GPIO assignments are made here — all GPIO assignments remain
 * unresolved pending physical hardware verification. Peripheral
 * initialization is deferred to Phase 07+.
 */

#ifndef BOARD_CYD2USB_H
#define BOARD_CYD2USB_H

#ifdef __cplusplus
extern "C" {
#endif

#define BOARD_NAME_CYD2USB        "cyd2usb"
#define BOARD_PROCESSOR_CYD2USB   "ESP32"
#define BOARD_REVISION_CYD2USB    "unspecified"
#define BOARD_PSRAM_EXPECTED_CYD2USB false

/* Display controller: unresolved (ILI9341 vs ST7789 conflict). */
#define BOARD_DISPLAY_CONTROLLER_CYD2USB "unresolved"

/* Touchscreen: resistive, controller unconfirmed. */
#define BOARD_TOUCH_CONTROLLER_CYD2USB "unresolved"

#ifdef __cplusplus
}
#endif

#endif /* BOARD_CYD2USB_H */