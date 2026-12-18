#ifndef SAVE_H
#define SAVE_H
#include "gba.h"

/* One save file in SRAM: the wood as generated and as the run has
   changed it, the hero's state and the run's counts. A continued run
   wakes in the drain. Winning retires the active run. Completed saves from
   earlier builds cannot continue; journal and appearance records are separate. */
void save_write(void);
bool8 save_exists(void);
bool8 save_load(void);
bool8 save_recovered(void); /* Most recent Continue used a backup or lost extended data. */
void save_erase(void);

#endif
