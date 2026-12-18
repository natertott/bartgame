#ifndef CHAMBERS_H
#define CHAMBERS_H
#include "gba.h"

/* A display pass over the shared mystery tileset. The three woodland
   materials have the MY_* indices. The upper mountain uses a fourth bank. */
enum { CH_CLOISTER=3 };
enum { CH_ALTAR, CH_POOL, CH_ARENA, CH_MEMORY, CH_BOARD, CH_WORKS,
       CH_SEALS, CH_CREAM_PLATES, CH_CREAM_BATTLE, CH_POTS, CH_CENSERS };
void chamber_begin(int material, int layout, u32 seed);
void chamber_inlay(int x, int y, bool8 reward);
u16 chamber_picture(int x, int y, u16 ground);
#endif
