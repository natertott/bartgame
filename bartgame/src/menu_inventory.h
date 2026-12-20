#ifndef MENU_INVENTORY_H
#define MENU_INVENTORY_H
#include "area_tools.h"

/* Menu-only IDs. They must never be passed to the legacy grant/save APIs. */
/* Leave the former puzzle group slot unused. */
enum { MI_DRAIN_CAP = LI_COUNT + 1, MI_REGION_FIRST,
       MI_COUNT = MI_REGION_FIRST + TOOL_SLOT_COUNT * AREA_TOOL_COUNT };
typedef struct {
    const char *name, *description;
    u8 equip, frame;
} MenuGear;

bool8 menu_gear_visible(int item);
MenuGear menu_gear(int item);

#endif
