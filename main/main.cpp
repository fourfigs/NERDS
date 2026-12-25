/*
 * FigLicious N.E.R.D.S. — Application entry point
 *
 * Maintained by Four Fig Newtons.
 *
 * Phase 06A: Compilable native application foundation.
 *
 * Exactly one application entry point: app_main().
 * Delegates all initialization sequencing, lifecycle ownership,
 * and heartbeat execution to Candy Factory.
 * Uses the existing ESP-IDF main task — no additional permanent task created.
 */

#include "candy_factory.h"

extern "C" void app_main(void)
{
    /* Candy Factory owns the application lifecycle. */
    candy_factory_run();
}