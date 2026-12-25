/*
 * tic_tacs.cpp — esp_timer timing implementation
 *
 * Maintained by Four Fig Newtons.
 */

#include "tic_tacs.h"
#include "esp_timer.h"
#include "esp_log.h"

static const char *TAG = "TIC_TACS";
static int64_t s_start_time_us = 0;

void tic_tacs_init(void)
{
    s_start_time_us = esp_timer_get_time();
    ESP_LOGI(TAG, "[TIC_TACS] Timing services initialized");
}

int64_t tic_tacs_elapsed_ms(void)
{
    if (s_start_time_us == 0) {
        return 0;
    }
    return (esp_timer_get_time() - s_start_time_us) / 1000LL;
}