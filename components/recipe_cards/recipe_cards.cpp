/*
 * recipe_cards.cpp — Board definition implementation
 *
 * Maintained by Four Fig Newtons.
 *
 * Board selection is determined at compile time via FIGLICIOUS_BOARD_CYD2USB
 * or FIGLICIOUS_BOARD_C5_35TFT (set in root CMakeLists.txt based on IDF_TARGET).
 * Board-specific definitions are sourced from boards/cyd2usb/board.h and
 * boards/c5_35tft/board.h as the authoritative board profile definitions.
 * No GPIO assignments are made here — those remain unresolved pending
 * physical verification.
 */

#include "recipe_cards.h"
#include "esp_log.h"

static const char *TAG = "RECIPE_CARDS";

/* Include the authoritative board header for the selected board profile. */
#ifdef FIGLICIOUS_BOARD_CYD2USB
#    include "../../boards/cyd2usb/board.h"
#elif defined(FIGLICIOUS_BOARD_C5_35TFT)
#    include "../../boards/c5_35tft/board.h"
#else
#    error "No board profile defined at compile time. Set FIGLICIOUS_BOARD_CYD2USB or FIGLICIOUS_BOARD_C5_35TFT."
#endif

const recipe_cards_board_t *recipe_cards_get_selected_board(void)
{
#ifdef FIGLICIOUS_BOARD_CYD2USB
    static const recipe_cards_board_t s_board = {
        .name = BOARD_NAME_CYD2USB,
        .processor = BOARD_PROCESSOR_CYD2USB,
        .revision = BOARD_REVISION_CYD2USB,
        .psram_expected = BOARD_PSRAM_EXPECTED_CYD2USB,
    };
    ESP_LOGI(TAG, "[RECIPE_CARDS] Selected board: cyd2usb (ESP32)");
    return &s_board;
#elif defined(FIGLICIOUS_BOARD_C5_35TFT)
    static const recipe_cards_board_t s_board = {
        .name = BOARD_NAME_C5_35TFT,
        .processor = BOARD_PROCESSOR_C5_35TFT,
        .revision = BOARD_REVISION_C5_35TFT,
        .psram_expected = BOARD_PSRAM_EXPECTED_C5_35TFT,
    };
    ESP_LOGI(TAG, "[RECIPE_CARDS] Selected board: c5_35tft (ESP32-C5)");
    return &s_board;
#else
#    error "No board profile defined at compile time."
#endif
}