/* BARTGAME: the save file, one, in SRAM. Byte writes of a checksummed
   record: the whole World (gates, roles, flags, the map's marks), the
   PlayerState and the run's counts. */
#include "gba.h"
#include "util.h"
#include "world.h"
#include "player.h"
#include "game.h"
#include "save.h"
#include "myst.h"
#include "journal.h"
#include "run_extension.h"
#include "cream_runtime.h"
#include "legacy_items.h"

#define SRAM ((volatile u8*)0x0E000000)
#define SAVE_MAGIC 0x54524142u /* "BART" */
#define SAVE_COMPACT_VERSION 3
#define SAVE_GRAIL_VERSION 4 /* Same compact layout, Heart down and prize unclaimed. */
#define SAVE_FIELD_GUIDE_VERSION 2
#define SAVE_LEGACY_VERSION 1
#define SAVE_BACKUP_OFFSET 0x1000u

/* the string emulators and flash carts look for to give the ROM SRAM */
const char gSramId[] __attribute__((used)) = "SRAM_V113";

typedef struct {
    u32 magic;
    u16 version, size;
    World world;
    PlayerState pl;
    u16 deaths, kills;
    u32 run_frames;
    u32 sum;
} SaveFile;

typedef char SaveFitsBeforeBackup[(sizeof(SaveFile) <= SAVE_BACKUP_OFFSET) ? 1 : -1];
typedef char BackupFitsBeforeExtension[(SAVE_BACKUP_OFFSET + sizeof(SaveFile) <= RUN_EXTENSION_SRAM_BASE) ? 1 : -1];

static SaveFile sFile EWRAM_BSS;
static bool8 sUsingBackup, sRecovered;

static u32 checksum(const u8* p, int n) {
    u32 s = 0x9E3779B9u;
    int i;
    for (i = 0; i < n; i++)
        s = (s ^ p[i]) * 16777619u;
    return s;
}

/* Publish the magic last. At every step the other base has an intact
   checksum-matched extension in one of the two independent slots. */
static void write_base(int offset) {
    const u8* p = (const u8*)&sFile;
    int i;
    for (i = 0; i < 4; i++)
        SRAM[offset+i] = 0;
    for (i = 4; i < sizeof(sFile); i++)
        SRAM[offset+i] = p[i];
    for (i = 0; i < 4; i++)
        SRAM[offset+i] = p[i];
}

static bool8 read_base(int offset) {
    u8* p = (u8*)&sFile;
    int i;
    for (i = 0; i < sizeof(sFile); i++)
        p[i] = SRAM[offset+i];
    return sFile.magic == SAVE_MAGIC && sFile.version >= SAVE_LEGACY_VERSION &&
           sFile.version <= SAVE_GRAIL_VERSION && sFile.size == sizeof(SaveFile) &&
           sFile.sum == checksum((const u8*)&sFile, sizeof(SaveFile) - 4);
}

/* V1-3 with a cleared goal are old retired runs. V4 is an explicit
   pending Grail. Loading that clearing respawns the prize at its center. */
static bool8 file_continuable(void) {
    int cells;
    sUsingBackup = !read_base(0);
    if (sUsingBackup && (!read_base(SAVE_BACKUP_OFFSET) ||
                         !run_extension_matches(sFile.sum, sFile.world.seed)))
        return FALSE;
    cells = sFile.version >= SAVE_COMPACT_VERSION ? CELLS : WORLD_SAVE_CELLS;
    if (sFile.world.entry >= cells || sFile.world.goal >= cells)
        return FALSE;
    bool8 cleared = (sFile.world.cells[sFile.world.goal].flags & CF_CLEARED) != 0;
    if (cleared != (sFile.version == SAVE_GRAIL_VERSION))
        return FALSE;
    return !run_extension_finished(sFile.sum);
}

void save_write(void) {
#if BART_ENEMY_LAB
    return; /* Review encounters never persist granted tools or run progress. */
#endif
    if (gGame.state == GS_WIN || gCreamProgress.boss_dead || gWorld.goal >= CELLS)
        return;
    volatile const char* id = gSramId;
    (void)*id;
    sFile.magic = SAVE_MAGIC;
    sFile.version = (gWorld.cells[gWorld.goal].flags & CF_CLEARED)
                    ? SAVE_GRAIL_VERSION : SAVE_COMPACT_VERSION;
    sFile.size = sizeof(SaveFile);
    sFile.world = gWorld;
    sFile.pl = gPl;
    sFile.deaths = gGame.deaths;
    sFile.kills = gGame.kills;
    sFile.run_frames = gGame.run_frames;
    sFile.sum = checksum((const u8*)&sFile, sizeof(SaveFile) - 4);
    /* Stage a new extension without touching the active slot. Write the
       inactive base first, then its twin. Only now may the older extension
       be overwritten with the new one, including on the very first save. */
    run_extension_write(sFile.sum);
    write_base(sUsingBackup ? 0 : SAVE_BACKUP_OFFSET);
    write_base(sUsingBackup ? SAVE_BACKUP_OFFSET : 0);
    run_extension_mirror();
    sUsingBackup = FALSE;
}

bool8 save_exists(void) {
#if BART_ENEMY_LAB
    return FALSE;
#endif
    if (!file_continuable())
        return FALSE;
    run_extension_recover_trophies(sFile.sum,sFile.world.seed);
    return TRUE;
}

/* Earlier 5x5 cell indices describe different rooms. Rebuild from the same
   seed, carrying earned milestone rewards rather than their old addresses. */
static void migrate_forest(void) {
    static const u8 items[3] = { ITEM_BOMBS, ITEM_LAMP, ITEM_CLOAK };
    const World* old = &sFile.world;
    int i;
    world_generate_tuned(old->seed, &world_profiles[WORLD_FOCUSED]);
    for (i = 0; i < 3; i++) {
        int previous = old->key_cell[i];
        if (previous >= WORLD_SAVE_CELLS || old->cells[previous].role != ROLE_KEYITEM ||
            old->cells[previous].role_arg != i + 1 || !(gPl.items & items[i]))
            continue;
        /* v1 awarded the tool in a separate overworld chest. */
        if (!(old->cells[previous].flags & CF_ITEM_TAKEN) ||
            (sFile.version >= SAVE_FIELD_GUIDE_VERSION && !(old->myst_flags[previous] & MF_WON)))
            continue;
        int cell = gWorld.key_cell[i];
        gWorld.cells[cell].flags |= CF_ITEM_TAKEN | CF_CHEST_OPEN;
        gWorld.myst_flags[cell] = MF_DONE | MF_WON;
    }
    /* The Nun's parcel belongs to the placement just rerolled. */
    gPl.items &= ~ITEM_RELIC;
}

bool8 save_load(void) {
#if BART_ENEMY_LAB
    return FALSE;
#endif
    if (!file_continuable())
        return FALSE;
    sRecovered = sUsingBackup;
    gPl = sFile.pl;
    bool8 migrate = sFile.version < SAVE_COMPACT_VERSION;
    if (migrate)
        migrate_forest();
    else
        gWorld = sFile.world;
    gGame.deaths = sFile.deaths;
    gGame.kills = sFile.kills;
    gGame.run_frames = sFile.run_frames;
    gGame.seed = gWorld.seed;
    if (!run_extension_load(sFile.sum,gWorld.seed) && !migrate)
        sRecovered = TRUE;
    legacy_items_restore_equipment();
    journal_note_owned();
    if (migrate)
        save_write();
    return TRUE;
}

bool8 save_recovered(void) {
    return sRecovered;
}

void save_erase(void) {
#if BART_ENEMY_LAB
    return;
#endif
    /* Publish the earned route and win record before retiring the checkpoint. */
    run_profile_write();
    int i;
    for (i = 0; i < 8; i++) {
        SRAM[SAVE_BACKUP_OFFSET+i] = 0;
        SRAM[i] = 0;
    }
    sUsingBackup = FALSE;
    run_extension_erase();
}
