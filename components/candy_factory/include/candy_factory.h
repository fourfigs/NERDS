/*
 * candy_factory.h — Application lifecycle (Candy Factory)
 *
 * Phase 06A: Application lifecycle, First Batch initialization,
 * startup diagnostics, application readiness, periodic heartbeat.
 *
 * Candy Factory owns the application lifecycle: initialization sequencing,
 * lifecycle ownership, and heartbeat execution. main/main.cpp contains
 * exactly one app_main() which delegates to candy_factory_run().
 */

#ifndef CANDY_FACTORY_H
#define CANDY_FACTORY_H

#ifdef __cplusplus
extern "C" {
#endif

#include <stdbool.h>
#include <stdint.h>

/* Run the complete Candy Factory lifecycle.
 *
 * Performs ordered First Batch initialization (logging, board
 * identification, processor reporting, reset reason, memory inspection,
 * configuration defaults) and then enters the periodic heartbeat loop.
 * This function does not return under normal operation.
 */
void candy_factory_run(void);

/* Return application readiness status (true after initialization completes). */
bool candy_factory_is_ready(void);

/* Return monotonic uptime in milliseconds since factory start. */
int64_t candy_factory_uptime_ms(void);

#ifdef __cplusplus
}
#endif

#endif /* CANDY_FACTORY_H */