/*
 * sour_drops.cpp — Error handling implementation
 *
 * Maintained by Four Fig Newtons.
 */

#include "sour_drops.h"
#include "esp_log.h"
#include "esp_system.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

static const char *TAG = "SOUR_DROPS";

const char *sour_drops_err_string(esp_err_t err)
{
    switch (err) {
        case ESP_OK: return "OK";
        case ESP_ERR_NO_MEM: return "Out of memory";
        case ESP_ERR_INVALID_ARG: return "Invalid argument";
        case ESP_ERR_INVALID_STATE: return "Invalid state";
        case ESP_ERR_NOT_FOUND: return "Not found";
        case ESP_ERR_TIMEOUT: return "Timeout";
        case ESP_FAIL: return "Generic failure";
        default: return "Unknown error";
    }
}

const char *sour_drops_reset_reason_string(esp_reset_reason_t reason)
{
    switch (reason) {
        case ESP_RST_UNKNOWN:      return "Unknown";
        case ESP_RST_POWERON:      return "Power-on";
        case ESP_RST_EXT:          return "External reset";
        case ESP_RST_SW:           return "Software reset";
        case ESP_RST_PANIC:        return "Exception panic";
        case ESP_RST_INT_WDT:      return "Interrupt watchdog";
        case ESP_RST_TASK_WDT:     return "Task watchdog";
        case ESP_RST_WDT:          return "Watchdog";
        case ESP_RST_DEEPSLEEP:    return "Deep sleep";
        case ESP_RST_BROWNOUT:     return "Brownout";
        case ESP_RST_SDIO:         return "SDIO";
        default:                   return "Undocumented";
    }
}

void sour_drops_abort(sour_drops_err_t err)
{
    ESP_LOGE(TAG, "[SOUR DROPS] Fatal error: %d — aborting initialization", (int)err);
    /* No automatic destructive recovery — halt. Blocking delay instead of
     * architecture-specific instructions (wfi is not available on Xtensa). */
    while (true) {
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}