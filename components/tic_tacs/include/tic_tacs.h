/*
 * tic_tacs.h — Timing services (Tic Tacs)
 *
 * Phase 06: Native esp_timer timing functionality.
 */

#ifndef TIC_TACS_H
#define TIC_TACS_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Initialize timing services. */
void tic_tacs_init(void);

/* Return monotonic elapsed time in milliseconds. */
int64_t tic_tacs_elapsed_ms(void);

#ifdef __cplusplus
}
#endif

#endif /* TIC_TACS_H */