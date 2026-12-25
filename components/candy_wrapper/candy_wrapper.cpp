/*
 * candy_wrapper.cpp — Hardware abstraction implementation
 *
 * Maintained by Four Fig Newtons.
 */

#include "candy_wrapper.h"
#include "recipe_cards.h"
#include "esp_chip_info.h"
#include "esp_log.h"

static const char *TAG = "CANDY_WRAPPER";

static candy_wrapper_board_info_t s_board_info;

const candy_wrapper_board_info_t *candy_wrapper_get_board_info(void)
{
    if (s_board_info.name == NULL) {
        const recipe_cards_board_t *rc = recipe_cards_get_selected_board();
        if (rc != NULL) {
            s_board_info.name = rc->name;
            s_board_info.processor = rc->processor;
            s_board_info.revision = rc->revision;
        }
    }
    return (s_board_info.name != NULL) ? &s_board_info : NULL;
}

void candy_wrapper_report_processor(void)
{
    esp_chip_info_t chip_info;
    esp_chip_info(&chip_info);

    ESP_LOGI(TAG, "[CANDY_WRAPPER] Processor model: %s",
             (chip_info.model == CHIP_ESP32) ? "ESP32" :
             (chip_info.model == CHIP_ESP32C5) ? "ESP32-C5" : "unknown");
    ESP_LOGI(TAG, "[CANDY_WRAPPER] Processor revision: %d", chip_info.revision);
    ESP_LOGI(TAG, "[CANDY_WRAPPER] Core count: %d", chip_info.cores);
}

void candy_wrapper_report_capabilities(void)
{
    ESP_LOGI(TAG, "[CANDY_WRAPPER] Hardware capability report");
    /* Detailed memory reporting is handled by Marshmallow. */
}