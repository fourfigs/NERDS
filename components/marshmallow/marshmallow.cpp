/*
 * marshmallow.cpp — heap_caps memory inspection
 *
 * Maintained by Four Fig Newtons.
 *
 * Reports total internal heap, available internal heap, minimum free
 * internal heap, largest contiguous free allocation, DMA-capable memory,
 * and PSRAM status. Capability pools are not double-counted.
 */

#include "marshmallow.h"
#include "esp_heap_caps.h"
#include "esp_chip_info.h"
#include "esp_flash.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

static const char *TAG = "MARSHMALLOW";

static void report_psram_status(void)
{
#if CONFIG_ESP32_SPIRAM_SUPPORT || CONFIG_ESP32C5_SPIRAM_SUPPORT
    size_t total = heap_caps_get_total_size(MALLOC_CAP_SPIRAM);
    size_t free = heap_caps_get_free_size(MALLOC_CAP_SPIRAM);
    if (total > 0) {
        ESP_LOGI(TAG, "[MARSHMALLOW] PSRAM: initialized — total %u bytes, free %u bytes",
                 (unsigned)total, (unsigned)free);
    } else {
        ESP_LOGW(TAG, "[MARSHMALLOW] PSRAM: enabled but unavailable");
    }
#else
    ESP_LOGI(TAG, "[MARSHMALLOW] PSRAM: not expected / disabled");
#endif
}

void marshmallow_report(void)
{
    /* Internal heap (default capabilities) — not double-counted with DMA pool. */
    size_t total_internal = heap_caps_get_total_size(MALLOC_CAP_DEFAULT);
    size_t free_internal = heap_caps_get_free_size(MALLOC_CAP_DEFAULT);
    size_t min_free_internal = heap_caps_get_minimum_free_size(MALLOC_CAP_DEFAULT);
    size_t largest_free = heap_caps_get_largest_free_block(MALLOC_CAP_DEFAULT);

    ESP_LOGI(TAG, "[MARSHMALLOW] Total internal heap: %u bytes",
             (unsigned)total_internal);
    ESP_LOGI(TAG, "[MARSHMALLOW] Available internal heap: %u bytes",
             (unsigned)free_internal);
    ESP_LOGI(TAG, "[MARSHMALLOW] Minimum free internal heap: %u bytes",
             (unsigned)min_free_internal);
    ESP_LOGI(TAG, "[MARSHMALLOW] Largest contiguous free allocation: %u bytes",
             (unsigned)largest_free);

    /* DMA-capable memory (separate capability pool — not double-counted). */
    size_t total_dma = heap_caps_get_total_size(MALLOC_CAP_DMA);
    size_t free_dma = heap_caps_get_free_size(MALLOC_CAP_DMA);
    ESP_LOGI(TAG, "[MARSHMALLOW] DMA-capable memory: total %u bytes, free %u bytes",
             (unsigned)total_dma, (unsigned)free_dma);

    report_psram_status();

    /* Current task stack high-water mark. */
    UBaseType_t stack_hwm = uxTaskGetStackHighWaterMark(NULL);
    ESP_LOGI(TAG, "[MARSHMALLOW] Current task stack high-water mark: %u bytes",
             (unsigned)stack_hwm);
}