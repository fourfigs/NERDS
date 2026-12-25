/*
 * candy_wrapper.h — Hardware abstraction (Candy Wrapper)
 *
 * Phase 06: Selected board profile access, processor identification,
 * hardware capability reporting, board-specific configuration isolation.
 */

#ifndef CANDY_WRAPPER_H
#define CANDY_WRAPPER_H

#ifdef __cplusplus
extern "C" {
#endif

/* Board profile information exposed by Candy Wrapper. */
typedef struct {
    const char *name;         /* e.g., "cyd2usb" or "c5_35tft" */
    const char *processor;    /* e.g., "ESP32" or "ESP32-C5" */
    const char *revision;     /* SoC revision string */
} candy_wrapper_board_info_t;

/* Return pointer to the selected board profile. */
const candy_wrapper_board_info_t *candy_wrapper_get_board_info(void);

/* Report processor model, revision, and core count. */
void candy_wrapper_report_processor(void);

/* Report hardware capabilities (DMA-capable memory, PSRAM status, etc.). */
void candy_wrapper_report_capabilities(void);

#ifdef __cplusplus
}
#endif

#endif /* CANDY_WRAPPER_H */