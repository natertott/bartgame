/* The Drain arcade's field journal. Discovery is a profile fact: a new game,
   run death or run-save migration must not erase something Bloom has seen.
   Run SaveFile v1/v2 and appearance preferences keep their existing formats. */
#include "gba.h"
#include "assets.h"
#include "appearance.h"
#include "player.h"
#include "objects.h"
#include "enemy.h"
#include "journal.h"
#include "legacy_items.h"
#include "legacy_enemies.h"
#include "handoff_events.h"

#define JOURNAL_SRAM ((volatile u8*)(0x0E000000u + JOURNAL_SRAM_OFFSET))
#define JOURNAL_V1_SRAM ((volatile u8*)(0x0E000000u + JOURNAL_V1_SRAM_OFFSET))
#define JOURNAL_MAGIC 0x324E524Au /* JRN2 */
#define JOURNAL_VERSION 2u
#define JOURNAL_V1_MAGIC 0x314E524Au /* JRN1 */
#define JOURNAL_V1_ITEM_MASK 0x00FFFFFFu
#define JOURNAL_V1_ENEMY_MASK 0x01FFu

u32 gJournalItems;
u16 gJournalEnemies, gJournalRevision;
u8 gJournalItemBits[JOURNAL_ITEM_BYTES];
u8 gJournalEnemyBits[JOURNAL_ENEMY_BYTES];
static u32 sGeneration;
static u8 sCurrentSlot;

typedef struct {
    u32 magic;
    u16 version, size;
    u32 generation;
    u8 items[JOURNAL_BASE_ITEM_BYTES], enemies[JOURNAL_ENEMY_BYTES];
    u8 reserved[16];
    u32 sum;
} JournalRecord;
typedef struct {
    u32 magic;
    u16 version, size;
    u32 generation, items;
    u16 enemies, reserved;
    u32 reserved2[2], sum;
} JournalRecordV1;
typedef char JournalRecordIs64[(sizeof(JournalRecord)==JOURNAL_SLOT_BYTES)?1:-1];
typedef char JournalRecordV1Is32[(sizeof(JournalRecordV1)==JOURNAL_V1_SLOT_BYTES)?1:-1];
typedef char JournalBeforeV1[(JOURNAL_SRAM_END<=JOURNAL_V1_SRAM_OFFSET)?1:-1];
typedef char JournalBeforePreferences[(JOURNAL_V1_SRAM_OFFSET+2*JOURNAL_V1_SLOT_BYTES<=APPEARANCE_SRAM_OFFSET)?1:-1];
enum { EXTRA_ITEM_BYTES = JOURNAL_ITEM_BYTES - JOURNAL_BASE_ITEM_BYTES };
_Static_assert(EXTRA_ITEM_BYTES <= sizeof(((JournalRecord*)0)->reserved), "Out of journal space");
_Static_assert(JI_LEGACY_BASE+LI_COUNT==JI_LEGACY_END, "Legacy journal IDs must match inventory");
typedef char JournalEnemiesMatchBuild[(EN_COUNT==JOURNAL_ENEMY_COUNT && EN_EXISTING_COUNT==JOURNAL_BASE_ENEMY_COUNT && EN_COUNT<=8*JOURNAL_ENEMY_BYTES)?1:-1];

#define ENTRY(n,d,s,f,p) { n,d,s,f,p,0,0 }
static const JournalEntry sItems[JI_BASE_COUNT] = {
    [JI_SWORD] = ENTRY("Sword", "Cut bushes and bat seeds back. Red and Blue upgrades raise spin damage to 6 and 8 HP.", SHEET_ICON32,F_ICON32_SWORD,PAL_OBJ_IRON),
    [JI_SHIELD] = ENTRY("Bark Shield", "Hold it toward a threat. Blocks frontal bites and seeds. Your back stays exposed.", SHEET_ICON32,F_ICON32_SHIELD,PAL_OBJ_GEAR),
    [JI_SHIELD_UPGRADED] = ENTRY("Mirror Shield", "The polished shield reflects hostile shots and beams.", SHEET_ICON32,F_ICON32_SHIELD_UPGRADED,PAL_OBJ_GEAR),
    [JI_BOMBS] = ENTRY("Blightseeds", "Tap to drop. Hold two seconds to throw four tiles. Cracks walls. Deals 8 HP to foes and spares you.", SHEET_ICON32,F_ICON32_BOMBS,PAL_OBJ_BLIGHT),
    [JI_LAMP] = ENTRY("Grail Lamp", "Burns webs and thorns; lights censers. Fire strips mummy wrappings and harms susceptible creatures.", SHEET_ICON32,F_ICON32_LAMP,PAL_OBJ_GEAR),
    [JI_CLOAK] = ENTRY("Petal Cloak", "Use while moving to leap a gap. Land on safe ground beyond the hole.", SHEET_ICON32,F_ICON32_CLOAK,PAL_OBJ_BUGS),
    [JI_GAUNTLET] = ENTRY("Root Gauntlet", "Press R to lift boulders or pull heavy levers. Push heavy blocks without a copy.", SHEET_ICON32,F_ICON32_GAUNTLET,PAL_OBJ_GEAR),
    [JI_BOW] = ENTRY("Thorn Bow", "Fires along your facing. Each arrow costs one shot and deals 2 enemy HP.", SHEET_ICON32,F_ICON32_BOW,PAL_OBJ_GEAR),
    [JI_HUBCAP] = ENTRY("Drain Cap", "Equip and use it to return to the Drain. The way home waits beneath your feet.", SHEET_ICON32,F_ICON32_HUBCAP,PAL_OBJ_IRON),
    [JI_MAP] = ENTRY("Forest Map", "Reveals every room of the Blighted Forest. Look for its Astrolabe to see treasures.", SHEET_ICON32,F_ICON32_MAP,PAL_OBJ_GEAR),
    [JI_ASTROLABE] = ENTRY("Forest Astrolabe", "Marks chests, the Heart and barriers in known rooms of the Blighted Forest.", SHEET_ICON32,F_ICON32_ASTROLABE,PAL_OBJ_GEAR),
    [JI_RELIC] = ENTRY("The Relic", "A precious thing from another chamber. Return it to the Weeping Nun.", SHEET_ICON32,F_ICON32_RELIC,PAL_OBJ_GEAR),
    [JI_HEART_PIECE] = ENTRY("Piece of Heart", "Four quarters grow one whole heart. A little life is still worth finding.", SHEET_ICON32,F_ICON32_HEART_PIECE,PAL_OBJ_HERO),
    [JI_HEART_CONTAINER] = ENTRY("Heart Container", "Adds one heart to maximum health. One whole player heart holds 8 HP.", SHEET_ICON32,F_ICON32_HEART_CONTAINER,PAL_OBJ_HERO),
    [JI_KEY] = ENTRY("Small Key", "Walk into a locked door to spend one key. A large keyhole shows its purpose.", SHEET_ICON32,F_ICON32_KEY,PAL_OBJ_GEAR),
    [JI_HEART] = ENTRY("Heart", "A loose heart restores 8 HP: one whole player heart. Gather it by touch or sword.", SHEET_PICK32,F_PICK32_HEART,PAL_OBJ_HERO),
    [JI_GILT] = ENTRY("Gilt", "Find 1, 10, 20, 50, 100 or 200 gilt. Carry up to 999. Spend it at the frog's market.", SHEET_PICK32,F_PICK32_GILT,PAL_OBJ_GEAR),
    [JI_GILT_BIG] = ENTRY("Purse of Gilt", "A dropped purse holds 10 gilt. Larger chest rewards may hold more. Carry up to 999.", SHEET_ICON32,F_ICON32_GILT_BIG,PAL_OBJ_GEAR),
    [JI_BOMB_PICKUP] = ENTRY("Blightseed Refill", "Drops refill 3 seeds. The Peddler sells 5 for 25 gilt. You need a seed bag.", SHEET_PICK32,F_PICK32_BOMB_PICKUP,PAL_OBJ_BLIGHT),
    [JI_ARROW1] = ENTRY("Arrow", "Collect 1, 5 or 10 shots for the Thorn Bow. Upgrade your quiver to carry more.", SHEET_PICK32,F_PICK32_ARROW1,PAL_OBJ_IRON),
    [JI_ARROW5] = ENTRY("5 Arrows", "A small tied bundle adds five shots. A larger quiver holds more.", SHEET_PICK32,F_PICK32_ARROW5,PAL_OBJ_IRON),
    [JI_ARROW10] = ENTRY("10 Arrows", "A full bundle adds ten shots. The frog sells these once you have a bow.", SHEET_PICK32,F_PICK32_ARROW10,PAL_OBJ_IRON),
    [JI_GRAIL] = ENTRY("The Grail", "The Heart releases this when it falls. Claim the Grail to finish the journey.", SHEET_PICK32,F_PICK32_GRAIL,PAL_OBJ_GEAR),
    [JI_HEALING_PETAL] = ENTRY("Healing Petal", "The frog's preserved snack restores two hearts.", SHEET_ITEMS,F_ITEMS_HEART,PAL_OBJ_HERO),
};
/* Additional explorable regions append a Map and an Astrolabe together.
   Their order matches the saved region bits and the pairs in area_tools.h. */
static const JournalEntry sRegionalItems[] = {
    ENTRY("Cream Map", "Reveals every terrace in Curdled Cream. Its Astrolabe marks treasures and trials.", SHEET_ICON32,F_ICON32_MAP,PAL_OBJ_GEAR),
    ENTRY("Cream Astrolabe", "Marks chests, trials and the summit on known terraces of Curdled Cream.", SHEET_ICON32,F_ICON32_ASTROLABE,PAL_OBJ_GEAR),
};
_Static_assert(sizeof(sRegionalItems)/sizeof(sRegionalItems[0]) == JI_COUNT-JI_CREAM_MAP,
               "Every regional tool needs a journal description");
#undef ENTRY

/* Entries follow stable production enemy IDs, including the retained boss. */
static const JournalEntry sEnemies[JOURNAL_BASE_ENEMY_COUNT] = {
    [EN_BEETLE] = { "Coin Toad", "Scuttles toward nearby prey. Keep room to swing; a normal sword hit defeats it.", SHEET_BEETLE,F_BEETLE_WALK_S1,PAL_OBJ_ITEMS,2,2 },
    [EN_BAT] = { "Quill Moth", "Folds its wings, then dives. Step aside, guard from the front or cut it low.", SHEET_BAT,F_BAT_FLY1,PAL_OBJ_ITEMS,2,2 },
    [EN_SPITTER] = { "Trumpet Bellflower", "Pauses and points before spitting. Step out of its lane or bat a seed back.", SHEET_SPITTER,F_SPITTER_IDLE_S,PAL_OBJ_BLIGHT,2,2 },
    [EN_SLIME] = { "Pear Bladder", "Compresses before a hop. Give the landing space, then close in for two sword hits.", SHEET_SLIME,F_SLIME_IDLE,PAL_OBJ_ITEMS,4,2 },
    [EN_KNIGHT] = { "Moth Confessor", "A heavy blade follows a visible windup. Dodge the strike, punish recovery. Five sword hits.", SHEET_KNIGHT,F_KNIGHT_IDLE_S,PAL_OBJ_IRON,10,4 },
    [EN_BOSS] = { "Blight Heart", "A split purple heart. Its pulse becomes spores, minions and lunges as its strength fades.", SHEET_BOSS,F_BOSS_PULSE1,PAL_OBJ_BLIGHT,40,4 },
    [EN_PROTO_ROPE] = { "Gilt Leech", "Compresses, locks a lane, then charges straight. Sidestep the rush and punish its recovery.", SHEET_PROTO_ROPE,F_PROTO_ROPE_IDLE_S,PAL_OBJ_ITEMS,4,2 },
    [EN_PROTO_LEEVER] = { "Root Maw", "A mound announces emergence. Buried and rising bodies reject hits; strike while exposed.", SHEET_PROTO_LEEVER,F_PROTO_LEEVER_IDLE_S,PAL_OBJ_BLIGHT,6,2 },
    [EN_PROTO_HELMASAUR] = { "Reliquary Snout", "Its brass front blocks hits. Dodge the committed rush and strike a soft side or rear.", SHEET_PROTO_HELMASAUR,F_PROTO_HELMASAUR_IDLE_S,PAL_OBJ_FX,4,2 },
};

static const JournalEntry sGoldHalves[4] = {
    {"Flow Gold Half","A golden fusion half. Bring it to a Flow seal in a regional chamber to open the gate.",SHEET_HANDOFF_ITEMS,118,PAL_OBJ_GEAR,0,0},
    {"Left Gold Half","The left half of the golden statue seal. Bring left, middle and right halves together at the statue seal.",SHEET_HANDOFF_ITEMS,119,PAL_OBJ_GEAR,0,0},
    {"Middle Gold Half","The middle half of the golden statue seal. All three statue halves are needed for the final cache.",SHEET_HANDOFF_ITEMS,120,PAL_OBJ_GEAR,0,0},
    {"Right Gold Half","The right half of the golden statue seal. Fuse it with its left and middle companions at the annex.",SHEET_HANDOFF_ITEMS,121,PAL_OBJ_GEAR,0,0}
};

static u32 checksum_bytes(const void* record,int size) {
    const u8* data=record;
    u32 value=2166136261u;
    int i;
    for (i=0;i<size-4;i++) value=(value^data[i])*16777619u;
    return value;
}
static u32 journal_checksum(const JournalRecord* r) {
    return checksum_bytes(r,sizeof(*r));
}
static void read_bytes(void* out,volatile const u8* source,int size) {
    u8* bytes=out;
    int i;
    for (i=0;i<size;i++) bytes[i]=source[i];
}
static void read_slot(JournalRecord* r,int slot) {
    read_bytes(r,JOURNAL_SRAM+slot*JOURNAL_SLOT_BYTES,sizeof(*r));
}
static bool8 tail_zero(const u8* bits,int count,int bytes) {
    int i;
    for (i=count;i<bytes*8;i++) if (bits[i>>3]&(1u<<(i&7))) return FALSE;
    return TRUE;
}
static bool8 valid_slot(const JournalRecord* r) {
    int i;
    if (r->magic!=JOURNAL_MAGIC || r->version!=JOURNAL_VERSION ||
        r->size!=sizeof(*r) || !tail_zero(r->items,JI_COUNT,JOURNAL_BASE_ITEM_BYTES) ||
        (EXTRA_ITEM_BYTES && !tail_zero(r->reserved,JI_COUNT-8*(int)JOURNAL_BASE_ITEM_BYTES,EXTRA_ITEM_BYTES)) ||
        !tail_zero(r->enemies,JOURNAL_ENEMY_COUNT,JOURNAL_ENEMY_BYTES) ||
        r->sum!=journal_checksum(r)) return FALSE;
    for (i=EXTRA_ITEM_BYTES;i<(int)sizeof(r->reserved);i++) if (r->reserved[i]) return FALSE;
    return TRUE;
}
static bool8 valid_v1(const JournalRecordV1* r) {
    return r->magic==JOURNAL_V1_MAGIC && r->version==1 &&
           r->size==sizeof(*r) && !(r->items&~JOURNAL_V1_ITEM_MASK) &&
           !(r->enemies&~JOURNAL_V1_ENEMY_MASK) && !r->reserved &&
           !r->reserved2[0] && !r->reserved2[1] &&
           r->sum==checksum_bytes(r,sizeof(*r));
}
/* Save each discovery separately. A page can be earned through any of
   its sources, including sources present only in an old journal. Zero is
   the identity mapping, 255 is retired, all other values are page ID + 1. */
_Static_assert(JI_COUNT < 255, "Journal page links must fit a byte");
static const u8 sItemPage[JI_COUNT] = {
#define MERGE_ITEM(source, target) [source] = (target) + 1,
#define RETIRE_ITEM(source) [source] = 255,
#include "item_catalog.inc"
#undef RETIRE_ITEM
#undef MERGE_ITEM
};
static u8 sPageBits[JOURNAL_ITEM_BYTES];

static bool8 item_listed(int raw) {
    if ((unsigned)raw >= JI_COUNT || sItemPage[raw]) return FALSE;
    if (raw < JI_LEGACY_BASE || raw >= JI_LEGACY_END) return TRUE;
    return !(gLegacyItemDefs[raw-JI_LEGACY_BASE].flags & (LIF_HIDDEN | LIF_ARCHIVE));
}

static void mark_page(int raw) {
    int id = sItemPage[raw] ? sItemPage[raw] - 1 : raw;
    if (item_listed(id)) sPageBits[id>>3] |= 1u << (id&7);
}

bool8 journal_page_seen(int id) {
    return (unsigned)id < JI_COUNT && (sPageBits[id>>3] & (1u << (id&7))) != 0;
}

static void sync_low_masks(void) {
    gJournalItems=(u32)gJournalItemBits[0] | (u32)gJournalItemBits[1]<<8 |
                  (u32)gJournalItemBits[2]<<16 | (u32)gJournalItemBits[3]<<24;
    gJournalEnemies=(u16)(gJournalEnemyBits[0] | (u16)gJournalEnemyBits[1]<<8);
}
static void journal_store(void) {
#if !BART_ENEMY_LAB
    JournalRecord r;
    volatile u8* target;
    const u8* data=(const u8*)&r;
    int i,slot=sCurrentSlot^1;
    r.magic=JOURNAL_MAGIC;r.version=JOURNAL_VERSION;r.size=sizeof(r);
    r.generation=sGeneration+1;
    for (i=0;i<(int)JOURNAL_BASE_ITEM_BYTES;i++) r.items[i]=gJournalItemBits[i];
    for (i=0;i<(int)JOURNAL_ENEMY_BYTES;i++) r.enemies[i]=gJournalEnemyBits[i];
    for (i=0;i<EXTRA_ITEM_BYTES;i++) r.reserved[i]=gJournalItemBits[JOURNAL_BASE_ITEM_BYTES+i];
    for (i=EXTRA_ITEM_BYTES;i<(int)sizeof(r.reserved);i++) r.reserved[i]=0;
    r.sum=journal_checksum(&r);
    target=JOURNAL_SRAM+slot*JOURNAL_SLOT_BYTES;
    /* The alternate complete generation and both original v1 generations
       survive until the new checksum and final magic have been published. */
    for (i=0;i<4;i++) target[i]=0;
    for (i=4;i<(int)sizeof(r);i++) target[i]=data[i];
    for (i=0;i<4;i++) target[i]=data[i];
    sCurrentSlot=slot;sGeneration=r.generation;
#endif
}
void journal_init(void) {
    JournalRecord a,b;
    bool8 av,bv;
    int i;
    read_slot(&a,0);read_slot(&b,1);av=valid_slot(&a);bv=valid_slot(&b);
    for (i=0;i<(int)JOURNAL_ITEM_BYTES;i++) gJournalItemBits[i]=0;
    for (i=0;i<(int)JOURNAL_ENEMY_BYTES;i++) gJournalEnemyBits[i]=0;
    sGeneration=0;sCurrentSlot=1;
    if (av || bv) {
        const JournalRecord* chosen;
        if (bv && (!av || (s32)(b.generation-a.generation)>0)) {
            chosen=&b;sCurrentSlot=1;
        } else {chosen=&a;sCurrentSlot=0;}
        for (i=0;i<(int)JOURNAL_BASE_ITEM_BYTES;i++) gJournalItemBits[i]=chosen->items[i];
        for (i=0;i<EXTRA_ITEM_BYTES;i++) gJournalItemBits[JOURNAL_BASE_ITEM_BYTES+i]=chosen->reserved[i];
        for (i=0;i<(int)JOURNAL_ENEMY_BYTES;i++) gJournalEnemyBits[i]=chosen->enemies[i];
        sGeneration=chosen->generation;
    } else {
        JournalRecordV1 olda,oldb;
        read_bytes(&olda,JOURNAL_V1_SRAM,sizeof(olda));
        read_bytes(&oldb,JOURNAL_V1_SRAM+JOURNAL_V1_SLOT_BYTES,sizeof(oldb));
        av=valid_v1(&olda);bv=valid_v1(&oldb);
        if (av || bv) {
            const JournalRecordV1* old=&olda;
            if (bv && (!av || (s32)(oldb.generation-olda.generation)>0)) old=&oldb;
            for (i=0;i<4;i++) gJournalItemBits[i]=(u8)(old->items>>(8*i));
            for (i=0;i<2;i++) gJournalEnemyBits[i]=(u8)(old->enemies>>(8*i));
            sGeneration=old->generation;
            journal_store();
        }
    }
    for (i=0;i<(int)JOURNAL_ITEM_BYTES;i++) sPageBits[i]=0;
    for (i=0;i<JI_COUNT;i++) if (journal_item_seen(i)) mark_page(i);
    sync_low_masks();gJournalRevision++;
}
void journal_note_item(int item) {
    u8 bit;
    if (item<0 || item>=JI_COUNT) return;
    bit=(u8)(1u<<(item&7));
    if (gJournalItemBits[item>>3]&bit) return;
    gJournalItemBits[item>>3]|=bit;
    mark_page(item);
    sync_low_masks();gJournalRevision++;journal_store();
}
void journal_note_legacy_item(int legacy_id) {
    if (legacy_id>LI_NONE && legacy_id<LI_COUNT)
        journal_note_item(JI_LEGACY_BASE+legacy_id);
}
void journal_note_gold_half(int index) {
    if(index>=0&&index<4)journal_note_item(JI_GOLD_FLOW+index);
}
void journal_note_enemy(int type) {
    u8 bit;
    if (type<0 || type>=JOURNAL_ENEMY_COUNT) return;
    bit=(u8)(1u<<(type&7));
    if (gJournalEnemyBits[type>>3]&bit) return;
    gJournalEnemyBits[type>>3]|=bit;
    sync_low_masks();gJournalRevision++;journal_store();
}

void journal_note_owned(void) {
    int i;
    static const u8 bits[]={ITEM_SWORD,ITEM_SHIELD,ITEM_BOMBS,ITEM_LAMP,ITEM_CLOAK,ITEM_GAUNTLET,ITEM_RELIC};
    static const u8 ids[]={JI_SWORD,JI_SHIELD,JI_BOMBS,JI_LAMP,JI_CLOAK,JI_GAUNTLET,JI_RELIC};
    for (i=0;i<7;i++) if (gPl.items&bits[i]) journal_note_item(ids[i]);
    if (gPl.items2&ITEM2_BOW) journal_note_item(JI_BOW);
    if (gPl.items2&ITEM2_HUBCAP) journal_note_item(JI_HUBCAP);
    if (gPl.items2&ITEM2_MAP) journal_note_item(JI_MAP);
    if (gPl.items2&ITEM2_ASTROLABE) journal_note_item(JI_ASTROLABE);
    for (i=0;i<JI_COUNT-JI_CREAM_MAP;i++)
        if (gLegacyInventory.region_tools[i%2] & (1u<<(i/2))) journal_note_item(JI_CREAM_MAP+i);
    if (gPl.items2&ITEM2_SHIELD_UPGRADE) journal_note_item(JI_SHIELD_UPGRADED);
    if (gPl.keys) journal_note_item(JI_KEY);
    if (gPl.gilt) journal_note_item(JI_GILT);
    if (gPl.bombs) journal_note_item(JI_BOMBS);
    if (gPl.arrows) journal_note_item(JI_ARROW1);
    if (gPl.hearts_pieces) journal_note_item(JI_HEART_PIECE);
    /* A larger maximum may come from four quarters, so it cannot establish
       that a standalone Heart Container has ever been encountered. */
    for (i=1;i<LI_COUNT;i++)
        if (legacy_item_seen(i) || legacy_item_owned(i)) journal_note_legacy_item(i);
    for (i=0;i<4;i++) {
        int contents = gLegacyInventory.bottles[i];
        if (contents >= LI_BOTTLE_MILK && contents <= LI_CHARM_DIN && contents != LI_BOTTLE_BLUE_POTION)
            journal_note_legacy_item(contents);
    }
    for(i=0;i<4;i++)if(gHandoffState.gold_owned&(1u<<i))journal_note_gold_half(i);
}

void journal_note_pickup(int pickup) {
    static const u8 ids[]={JI_HEART,JI_GILT,JI_BOMB_PICKUP,JI_GILT_BIG,JI_KEY,JI_RELIC,JI_GRAIL,JI_ARROW1,JI_ARROW5,JI_ARROW10};
    if (pickup>=0 && pickup<(int)(sizeof(ids)/sizeof(ids[0]))) journal_note_item(ids[pickup]);
}

void journal_note_icon(int icon) {
    /* Map icons are shared between regions. Only actual ownership can
       establish which item was earned, via journal_note_owned. */
    static const s8 ids[]={-1,JI_BOMBS,JI_LAMP,JI_CLOAK,JI_KEY,JI_HEART_PIECE,JI_HEART_CONTAINER,
                          JI_GILT_BIG,JI_RELIC,JI_GAUNTLET,JI_BOW,JI_HUBCAP,-1,-1,
                          JI_SWORD,JI_SHIELD,JI_SHIELD_UPGRADED};
    if (icon>=0 && icon<(int)(sizeof(ids)/sizeof(ids[0])) && ids[icon]>=0) journal_note_item(ids[icon]);
}

void journal_note_shop_icon(int icon) {
    if (icon==F_ITEMS_HEART) journal_note_item(JI_HEALING_PETAL);
    else if (icon==F_ITEMS_BOMBS) journal_note_item(JI_BOMBS);
    else if (icon==F_ITEMS_ARROW10) journal_note_item(JI_ARROW10);
}

bool8 journal_item_seen(int item) {
    return item>=0 && item<JI_COUNT && (gJournalItemBits[item>>3]&(1u<<(item&7)))!=0;
}
bool8 journal_enemy_seen(int type) {
    return type>=0 && type<JOURNAL_ENEMY_COUNT && (gJournalEnemyBits[type>>3]&(1u<<(type&7)))!=0;
}
int journal_item_count(void) {return JI_COUNT;}
int journal_enemy_count(void) {return JOURNAL_ENEMY_COUNT;}
static int bits_found(const u8* bits,int bytes) {
    int i,n=0;
    for (i=0;i<bytes;i++) {
        u8 value=bits[i];
        while (value) {value&=(u8)(value-1);n++;}
    }
    return n;
}
int journal_items_found(void) {return bits_found(gJournalItemBits,JOURNAL_ITEM_BYTES);}
int journal_enemies_found(void) {return bits_found(gJournalEnemyBits,JOURNAL_ENEMY_BYTES);}
int journal_list_count(int page) {
    int raw,n=0;
    if(page==1)return JOURNAL_ENEMY_COUNT;
    if(page!=0)return 0;
    for(raw=0;raw<JI_COUNT;raw++)if(item_listed(raw))n++;
    return n;
}
int journal_list_id(int page,int index) {
    int raw;
    if(index<0)return -1;
    if(page==1)return index<JOURNAL_ENEMY_COUNT?index:-1;
    if(page!=0)return -1;
    for(raw=0;raw<JI_COUNT;raw++)if(item_listed(raw)&&!index--)return raw;
    return -1;
}
int journal_list_found(int page) {
    if(page==1)return journal_enemies_found();
    if(page!=0)return 0;
    return bits_found(sPageBits, JOURNAL_ITEM_BYTES);
}
const JournalEntry* journal_item_entry(int item) {
    return item>=0 && item<JI_BASE_COUNT?&sItems[item]:NULL;
}
const JournalEntry* journal_enemy_entry(int type) {
    return type>=0 && type<JOURNAL_BASE_ENEMY_COUNT?&sEnemies[type]:NULL;
}
bool8 journal_entry(int page,int id,JournalEntry* out) {
    if (!out || page<0 || page>1 || id<0) return FALSE;
    if (!page) {
        const LegacyItemDef* d;
        if (id>=JI_COUNT) return FALSE;
        if (id<JI_BASE_COUNT) {*out=sItems[id];return TRUE;}
        if (id>=JI_CREAM_MAP) {*out=sRegionalItems[id-JI_CREAM_MAP];return TRUE;}
        if (id>=JI_GOLD_FLOW) {*out=sGoldHalves[id-JI_GOLD_FLOW];return TRUE;}
        d=&gLegacyItemDefs[id-JI_LEGACY_BASE];
        out->name=d->name;out->description=d->description;
        out->sheet=SHEET_HANDOFF_ITEMS;out->frame=d->frame;
        out->palette=sheets[SHEET_HANDOFF_ITEMS].pal;
        out->hp=out->damage=0;
    } else {
        const LegacyEnemyDef* d;
        if (id>=JOURNAL_ENEMY_COUNT) return FALSE;
        if (id<JOURNAL_BASE_ENEMY_COUNT) {*out=sEnemies[id];return TRUE;}
        d=legacy_enemy_def(id);
        if (!d) return FALSE;
        out->name=d->name;out->description=d->notes;
        out->sheet=d->base.sheet;out->frame=2; /* native idle_s */
        out->palette=sheets[out->sheet].pal;
        out->hp=d->family==LF_MADDERPILLAR?32:d->family==LF_BIG_OCTOROK?15:d->base.hp;
        out->damage=d->base.damage;
    }
    return TRUE;
}


/* Each of these two sets has four consecutive saved IDs. A partial set
   previews its first discovered piece, never an unearned final seal. */
static const char* const sItemGroups[2][2] = {
    {"Four Seals","Earn all four proofs to finish the Four-Seal contract."},
    {"Golden Fusion","Use Flow at a gate. Bring the other three pieces to the statue seal."}
};

bool8 journal_page_entry(int id, JournalEntry* out) {
    if (!item_listed(id)) return FALSE;
    if (id != JI_LEGACY_BASE + LI_EARTH_ELEMENT && id != JI_GOLD_FLOW)
        return journal_entry(0, id, out);
    int group = id == JI_GOLD_FLOW;
    int piece = id;
    if (journal_page_seen(id))
        while (piece < id + 3 && !journal_item_seen(piece)) piece++;
    if (!journal_entry(0, piece, out)) return FALSE;
    out->name = sItemGroups[group][0];
    out->description = sItemGroups[group][1];
    return TRUE;
}
