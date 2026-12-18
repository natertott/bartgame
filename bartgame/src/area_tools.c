#include "area_tools.h"
#include "text.h"
#include "vwf.h"

bool8 area_tool_collect(int area, int kind) {
    if (area != gGame.area || (unsigned)kind >= AREA_TOOL_COUNT ||
        area_tool_owned(area, kind)) return FALSE;
    int first;
    if (area == AREA_FOREST) {
        gPl.items2 |= kind == AREA_TOOL_MAP ? ITEM2_MAP : ITEM2_ASTROLABE;
        first = JI_MAP;
    } else {
        u8 mask = area_tool_mask(area);
        if (!mask) return FALSE;
        gLegacyInventory.region_tools[kind] |= mask;
        first = JI_CREAM_MAP;
        while (mask > 1) {first += AREA_TOOL_COUNT; mask >>= 1;}
    }
    JournalEntry entry;
    journal_entry(0, first + kind, &entry);
    player_item_get(0, entry.frame);
    char message[160], *p = message;
    const char* parts[] = {"You found the " INK_HIGH, entry.name, INK_BASE "!|", entry.description};
    for (int i=0;i<4;i++) {
        const char* s = parts[i];
        while (*s && p < message + sizeof(message)-1) *p++ = *s++;
    }
    *p = 0;
    textbox_open(message);
    return TRUE;
}
