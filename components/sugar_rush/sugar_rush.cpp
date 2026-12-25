/*
 * sugar_rush.cpp — FreeRTOS execution context
 *
 * Maintained by Four Fig Newtons.
 *
 * Phase 06 uses the existing ESP-IDF main task. No additional permanent
 * task is created merely to duplicate the main execution context.
 */

#include "sugar_rush.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_log.h"

static const char *TAG = "SUGAR_RUSH";

void sugar_rush_report_context(void)
{
    TaskHandle_t current = xTaskGetCurrentTaskHandle();
    if (current != NULL) {
        ESP_LOGI(TAG, "[SUGAR_RUSH] Execution context: main task (priority %d)",
                 uxTaskPriorityGet(current));
    } else {
        ESP_LOGW(TAG, "[SUGAR_RUSH] Execution context: unknown");
    }
}