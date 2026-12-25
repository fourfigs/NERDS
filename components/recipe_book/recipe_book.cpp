/*
 * recipe_book.cpp — Compile-time configuration defaults
 *
 * Maintained by Four Fig Newtons.
 *
 * Phase 06 does not initialize NVS. This function records the compile-time
 * defaults and makes no NVS reads or writes.
 */

#include "recipe_book.h"
#include "esp_log.h"

static const char *TAG = "RECIPE_BOOK";

void recipe_book_load_defaults(void)
{
    ESP_LOGI(TAG, "[RECIPE BOOK] Configuration loaded (compile-time defaults, read-only)");
    ESP_LOGI(TAG, "[RECIPE BOOK] NVS initialization deferred — not required in Phase 06");
}