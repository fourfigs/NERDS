/*
 * candy_factory.cpp — Application lifecycle implementation
 *
 * Maintained by Four Fig Newtons.
 *
 * Candy Factory owns the application lifecycle: First Batch initialization
 * sequencing, lifecycle ownership, and periodic heartbeat.
 */

#include "candy_factory.h"
#include "candy_wrapper.h"
#include "crumb_trail.h"
#include "marshmallow.h"
#include "recipe_book.h"
#include "recipe_cards.h"
#include "sour_drops.h"
#include "sugar_rush.h"
#include "tic_tacs.h"

#include "esp_app_desc.h"
#include "esp_chip_info.h"
#include "esp_flash.h"
#include "esp_heap_caps.h"
#include "esp_log.h"
#include "esp_system.h"

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

static const char *TAG = "CANDY_FACTORY";
static bool s_factory_ready = false;
static int64_t s_start_time_ms = 0;

/* Heartbeat interval: 10 seconds. Blocking delay — no busy waiting. */
#define HEARTBEAT_INTERVAL_MS (10000)

void candy_factory_run(void)
{
    /* Record start time for uptime reporting. */
    s_start_time_ms = tic_tacs_elapsed_ms();

    /* Stage 1: Early logging (Crumb Trail). */
    crumb_trail_init();

    ESP_LOGI(TAG, "[FIGLICIOUS] Opening the Candy Factory...");
    ESP_LOGI(TAG, "[FIGLICIOUS] N.E.R.D.S.");

    /* Report firmware version from native ESP-IDF application descriptor.
     * This is the authoritative embedded version, cross-checked against the
     * compile-time VERSION string. */
    const esp_app_desc_t *app_desc = esp_app_get_description();
    if (app_desc != NULL) {
        ESP_LOGI(TAG, "[FIGLICIOUS] Firmware: %s", app_desc->version);
        ESP_LOGI(TAG, "[FIGLICIOUS] Project: %s", app_desc->project_name);
        ESP_LOGI(TAG, "[FIGLICIOUS] Compile time: %s %s", app_desc->date, app_desc->time);
        ESP_LOGI(TAG, "[FIGLICIOUS] IDF version: %s", app_desc->idf_ver);
    } else {
        ESP_LOGW(TAG, "[FIGLICIOUS] Application descriptor unavailable");
    }
    ESP_LOGI(TAG, "[FIGLICIOUS] Developer: Four Fig Newtons");

    /* Stage 2: First Batch — ordered initialization sequence. */
    ESP_LOGI(TAG, "[FIRST_BATCH] Initializing application");

    /* Stage 3: Board identification (Recipe Cards / Candy Wrapper). */
    const candy_wrapper_board_info_t *board = candy_wrapper_get_board_info();
    if (board != NULL) {
        ESP_LOGI(TAG, "[RECIPE_CARDS] Board: %s", board->name);
        ESP_LOGI(TAG, "[RECIPE_CARDS] Processor: %s", board->processor);
        ESP_LOGI(TAG, "[RECIPE_CARDS] Revision: %s", board->revision);
    } else {
        ESP_LOGE(TAG, "[RECIPE_CARDS] Board identification unavailable");
        sour_drops_abort(SOUR_DROPS_ERR_BOARD_UNKNOWN);
    }

    /* Stage 3b: Processor identification from Candy Wrapper (detected, not expected). */
    candy_wrapper_report_processor();

    /* Stage 4: Reset reason identification. */
    esp_reset_reason_t reset_reason = esp_reset_reason();
    const char *reset_reason_str = sour_drops_reset_reason_string(reset_reason);
    ESP_LOGI(TAG, "[RECIPE_CARDS] Reset reason: %s (%d)",
             reset_reason_str, (int)reset_reason);

    /* Stage 5: Memory inspection (Marshmallow). */
    marshmallow_report();

    /* Stage 6: Configuration loading (Recipe Book — compile-time defaults, read-only). */
    recipe_book_load_defaults();

    /* Stage 7: Sugar Rush — report FreeRTOS execution context. */
    sugar_rush_report_context();

    /* Factory is ready after the First Batch sequence completes. */
    s_factory_ready = true;

    ESP_LOGI(TAG, "[CANDY_FACTORY] Initialization complete");
    ESP_LOGI(TAG, "[CANDY_FACTORY] Application ready");

    /* Stage 8: Periodic heartbeat — 10 second blocking delay.
     * Runs in the existing ESP-IDF main task context.
     * Reports uptime, available heap, minimum free heap, readiness.
     * No busy waiting, no additional permanent task, no core affinity. */
    while (true) {
        size_t free_heap = heap_caps_get_free_size(MALLOC_CAP_DEFAULT);
        size_t min_free_heap = heap_caps_get_minimum_free_size(MALLOC_CAP_DEFAULT);
        int64_t uptime = tic_tacs_elapsed_ms() - s_start_time_ms;

        ESP_LOGI(TAG, "[CANDY_FACTORY] Heartbeat: OK "
                     "uptime=%lldms free_heap=%zu min_free_heap=%zu ready=%d",
                 (long long)uptime, free_heap, min_free_heap,
                 s_factory_ready ? 1 : 0);
        vTaskDelay(pdMS_TO_TICKS(HEARTBEAT_INTERVAL_MS));
    }
}

bool candy_factory_is_ready(void)
{
    return s_factory_ready;
}

int64_t candy_factory_uptime_ms(void)
{
    if (s_start_time_ms == 0) {
        return 0;
    }
    return tic_tacs_elapsed_ms() - s_start_time_ms;
}