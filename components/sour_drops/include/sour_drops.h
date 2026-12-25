/*
 * sour_drops.h — Error code mapping (Sour Drops)
 *
 * Phase 06: Native esp_err_t handling, meaningful error reporting.
 */

#ifndef SOUR_DROPS_H
#define SOUR_DROPS_H

#ifdef __cplusplus
extern "C" {
#endif

#include <stdbool.h>
#include "esp_err.h"
#include "esp_system.h"

/* Error identifiers for Phase 06. */
typedef enum {
    SOUR_DROPS_ERR_OK = 0,
    SOUR_DROPS_ERR_BOARD_UNKNOWN,
    SOUR_DROPS_ERR_MEMORY_INSUFFICIENT,
    SOUR_DROPS_ERR_INIT_FAILED,
} sour_drops_err_t;

/* Convert an esp_err_t to a human-readable string. */
const char *sour_drops_err_string(esp_err_t err);

/* Convert a reset reason to a human-readable string. */
const char *sour_drops_reset_reason_string(esp_reset_reason_t reason);

/* Log a fatal error and abort initialization. */
void sour_drops_abort(sour_drops_err_t err);

#ifdef __cplusplus
}
#endif

#endif /* SOUR_DROPS_H */