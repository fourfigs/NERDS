/*
 * recipe_book.h — Configuration management (Recipe Book)
 *
 * Phase 06: Compile-time defaults only — read-only. No NVS initialization,
 * no reads, no writes, no erasure.
 */

#ifndef RECIPE_BOOK_H
#define RECIPE_BOOK_H

#ifdef __cplusplus
extern "C" {
#endif

/* Load compile-time configuration defaults (Phase 06, read-only). */
void recipe_book_load_defaults(void);

#ifdef __cplusplus
}
#endif

#endif /* RECIPE_BOOK_H */