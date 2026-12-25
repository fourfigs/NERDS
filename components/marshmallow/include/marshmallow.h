/*
 * marshmallow.h — Memory management (Marshmallow)
 *
 * Phase 06: Native heap_caps memory inspection.
 */

#ifndef MARSHMALLOW_H
#define MARSHMALLOW_H

#ifdef __cplusplus
extern "C" {
#endif

/* Report all available memory diagnostics to the serial log. */
void marshmallow_report(void);

#ifdef __cplusplus
}
#endif

#endif /* MARSHMALLOW_H */