#ifndef AREA_TOOLS_H
#define AREA_TOOLS_H

#include "game.h"
#include "journal.h"
#include "legacy_items.h"
#include "player.h"

/* The original Forest pair retains its two PlayerState flags. Append other
   regions in save order, never by the numeric value of an AREA_* constant.
   Every registered region gets two independent bits and two Pack entries.
   Also append its adjacent journal IDs and place its two local chests. */
#define REGIONAL_TOOL_PAIRS(X) \
    X(CREAM, "Cream")

enum { AREA_TOOL_MAP, AREA_TOOL_ASTROLABE, AREA_TOOL_COUNT };
enum {
#define AREA_SLOT(region, name) TOOL_SLOT_##region,
    REGIONAL_TOOL_PAIRS(AREA_SLOT)
#undef AREA_SLOT
    TOOL_SLOT_COUNT
};
#define CHECK_PAIR(region, name) \
    _Static_assert(JI_##region##_MAP == JI_CREAM_MAP + TOOL_SLOT_##region * 2 && \
                   JI_##region##_ASTROLABE == JI_##region##_MAP + 1, "Regional item ID order");
REGIONAL_TOOL_PAIRS(CHECK_PAIR)
#undef CHECK_PAIR
_Static_assert(TOOL_SLOT_COUNT <= 8 && JI_COUNT == JI_CREAM_MAP + TOOL_SLOT_COUNT * 2,
               "Allocate a save bit and journal pair per region");

static inline u8 area_tool_mask(int area) {
    switch (area) {
#define AREA_MASK(region, name) case AREA_##region: return 1u << TOOL_SLOT_##region;
        REGIONAL_TOOL_PAIRS(AREA_MASK)
#undef AREA_MASK
        default: return 0;
    }
}

static inline bool8 area_tool_owned(int area, int kind) {
    if ((unsigned)kind >= AREA_TOOL_COUNT) return FALSE;
    if (area == AREA_FOREST)
        return (gPl.items2 & (kind == AREA_TOOL_MAP ? ITEM2_MAP : ITEM2_ASTROLABE)) != 0;
    return (gLegacyInventory.region_tools[kind] & area_tool_mask(area)) != 0;
}

/* Called by the area's own chest interaction, never by the common pool. */
bool8 area_tool_collect(int area, int kind);
#endif
