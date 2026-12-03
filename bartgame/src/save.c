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
#include "appearance.h"
#include "journal.h"
#include "run_extension.h"
#include "cream_runtime.h"
#include "legacy_items.h"

#define SRAM ((volatile u8*)0x0E000000)
#define SAVE_MAGIC 0x54524142u /* "BART" */
#define SAVE_VERSION 3
#define SAVE_FIELD_GUIDE_VERSION 2
#define SAVE_LEGACY_VERSION 1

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

/* A future larger run must not silently grow into the independent settings
   record. This adds no field and changes neither existing save version. */
typedef char SaveFitsBeforeAppearance[(sizeof(SaveFile) <= APPEARANCE_SRAM_OFFSET) ? 1 : -1];
typedef char SaveFitsBeforeJournal[(sizeof(SaveFile) <= JOURNAL_SRAM_OFFSET) ? 1 : -1];
typedef char SaveFitsBeforeExtension[(sizeof(SaveFile) <= RUN_EXTENSION_SRAM_BASE) ? 1 : -1];

static SaveFile sFile EWRAM_BSS;

static u32 checksum(const u8* p, int n) {
    u32 s = 0x9E3779B9u;
    int i;
    for (i = 0; i < n; i++)
        s = (s ^ p[i]) * 16777619u;
    return s;
}

static void sram_write(const void* src, int n) {
    const u8* p = src;
    int i;
    for (i = 0; i < n; i++)
        SRAM[i] = p[i];
}

static void sram_read(void* dst, int n) {
    u8* p = dst;
    int i;
    for (i = 0; i < n; i++)
        p[i] = SRAM[i];
}

static bool8 file_valid(void) {
    return sFile.magic == SAVE_MAGIC && sFile.version >= SAVE_LEGACY_VERSION &&
           sFile.version <= SAVE_VERSION && sFile.size == sizeof(SaveFile) &&
           sFile.sum == checksum((const u8*)&sFile, sizeof(SaveFile) - 4);
}

/* Earlier versions saved victories with the Heart already gone. Such a
   world has no remaining ending to play; only unfinished runs can continue.
   Check the goal index before looking into a serialized world. */
static bool8 file_continuable(void) {
    int cells = sFile.version == SAVE_VERSION ? CELLS : WORLD_SAVE_CELLS;
    return file_valid() && sFile.world.entry < cells && sFile.world.goal < cells &&
           !(sFile.world.cells[sFile.world.goal].flags & CF_CLEARED) && !run_extension_finished(sFile.sum);
}

void save_write(void) {
#if BART_ENEMY_LAB
    return; /* Review encounters never persist granted tools or run progress. */
#endif
    if (gCreamProgress.boss_dead || (gWorld.goal < CELLS && (gWorld.cells[gWorld.goal].flags & CF_CLEARED))) {
        save_erase(); /* Death/manual saves after the Heart cannot revive it. */
        return;
    }
    volatile const char* id = gSramId;
    (void)*id;
    sFile.magic = SAVE_MAGIC;
    sFile.version = SAVE_VERSION;
    sFile.size = sizeof(SaveFile);
    sFile.world = gWorld;
    sFile.pl = gPl;
    sFile.deaths = gGame.deaths;
    sFile.kills = gGame.kills;
    sFile.run_frames = gGame.run_frames;
    sFile.sum = checksum((const u8*)&sFile, sizeof(SaveFile) - 4);
    run_extension_write(sFile.sum);
    sram_write(&sFile, sizeof(SaveFile));
}

bool8 save_exists(void) {
#if BART_ENEMY_LAB
    return FALSE;
#endif
    sram_read(&sFile, sizeof(SaveFile));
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
    sram_read(&sFile, sizeof(SaveFile));
    if (!file_continuable())
        return FALSE;
    gPl = sFile.pl;
    bool8 migrate = sFile.version != SAVE_VERSION;
    if (migrate)
        migrate_forest();
    else
        gWorld = sFile.world;
    gGame.deaths = sFile.deaths;
    gGame.kills = sFile.kills;
    gGame.run_frames = sFile.run_frames;
    gGame.seed = gWorld.seed;
    run_extension_load(sFile.sum,gWorld.seed);
    /* A missing/corrupt optional extension must not leave an equipped tool
       whose ownership record could not be recovered. Original IDs keep
       their original save interpretation. */
    {int slot;for(slot=0;slot<SLOT_COUNT;slot++)if(gPl.equip[slot]>=EQ_COUNT && !legacy_equip_owned(gPl.equip[slot]))gPl.equip[slot]=EQ_NONE;}
    journal_note_owned();
    if (migrate)
        save_write();
    return TRUE;
}

void save_erase(void) {
#if BART_ENEMY_LAB
    return;
#endif
    /* Publish the earned route and win record before retiring the checkpoint. */
    run_profile_write();
    int i;
    for (i = 0; i < 8; i++)
        SRAM[i] = 0;
    run_extension_erase();
}
