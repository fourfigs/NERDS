/*
 * sugar_rush.h — Task scheduling (Sugar Rush)
 *
 * Phase 06: Existing FreeRTOS execution context — no unnecessary task table.
 * The ESP-IDF main task serves as the service execution context.
 */

#ifndef SUGAR_RUSH_H
#define SUGAR_RUSH_H

#ifdef __cplusplus
extern "C" {
#endif

/* Report the current FreeRTOS execution context (main task). */
void sugar_rush_report_context(void);

#ifdef __cplusplus
}
#endif

#endif /* SUGAR_RUSH_H */