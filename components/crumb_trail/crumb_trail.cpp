/*
 * crumb_trail.cpp — Logging wrapper implementation
 *
 * Maintained by Four Fig Newtons.
 *
 * Wrapper around native ESP_LOG. Header-only consolidation was considered
 * per ARCH §5.3, but a small source file keeps initialization explicit.
 */

#include "crumb_trail.h"
#include "esp_log.h"

static const char *TAG = "CRUMB_TRAIL";

void crumb_trail_init(void)
{
    /* ESP_LOG is available immediately; this call marks the logging
     * stage as initialized for the First Batch sequence. */
    ESP_LOGI(TAG, "[CRUMB TRAIL] Logging initialized");
}