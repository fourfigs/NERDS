/*
 * recipe_cards.h — Board definitions (Recipe Cards)
 *
 * Phase 06: Board definitions, expected hardware capabilities,
 * board identification.
 */

#ifndef RECIPE_CARDS_H
#define RECIPE_CARDS_H

#ifdef __cplusplus
extern "C" {
#endif

typedef struct {
    const char *name;        /* "cyd2usb" or "c5_35tft" */
    const char *processor;   /* "ESP32" or "ESP32-C5" */
    const char *revision;    /* SoC revision string */
    bool psram_expected;     /* Whether PSRAM is expected on this board */
} recipe_cards_board_t;

/* Return the currently selected board profile. */
const recipe_cards_board_t *recipe_cards_get_selected_board(void);

#ifdef __cplusplus
}
#endif

#endif /* RECIPE_CARDS_H */