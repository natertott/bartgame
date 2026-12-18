/* Versioned records outside the Forest checkpoint. Two
   checksummed slots keep interruption during an SRAM write recoverable. */
#include "area_tools.h"
#include "run_extension.h"
#include "legacy_items.h"
#include "handoff_events.h"
#include "cream_runtime.h"
#include "cream_room.h"
#include "regional_content.h"
#include "game.h"
#include "world.h"
#include "util.h"
#include "journal.h"
#include "trading_cards.h"
#include "card_traders.h"
#include "trophy_data.h"
#include <stddef.h>
#define SRAM_BYTES ((volatile u8*)0x0e000000)
#define EX_MAGIC 0x58455243u
#define EX_VERSION RUN_EXTENSION_VERSION
#define EX_CARD_VERSION RUN_EXTENSION_CARD_VERSION
#define EX_DISCOVERY_VERSION RUN_EXTENSION_DISCOVERY_VERSION
#define EX_LEGACY_VERSION RUN_EXTENSION_LEGACY_VERSION
#define EX_LEGACY_CREAM_NODES (RC_FIELD_STRIDE * CC_TERRACES)
#define PROFILE_MAGIC 0x50485242u
#define EX_SLOT_BYTES RUN_EXTENSION_SLOT_BYTES
#define EX_BASE RUN_EXTENSION_SRAM_BASE
#define PROFILE_BASE RUN_PROFILE_SRAM_BASE
#define PROFILE_BYTES RUN_PROFILE_SLOT_BYTES
#define META_BYTES offsetof(HandoffState,food_mask)
#define PROFILE_LEGACY_SIZE (offsetof(MetaRecord,trophies)+sizeof(u32))
typedef struct {
    u32 magic,generation,base_sum;
    u16 version,size;
    LegacyInventory inventory;
    CreamProgress cream;
    u8 gates[EX_LEGACY_CREAM_NODES]; /* retain the published record offsets */
    HandoffState handoff;
    RegionalContentDiscovery discovery[RC_ROOMS];
    u8 quest_area,reserved[3];
    TradingCardProgress cards;
    u32 sum;
} ExtraRun;
#define EX_LEGACY_BYTES (offsetof(ExtraRun,discovery)+sizeof(u32))
#define EX_DISCOVERY_BYTES (offsetof(ExtraRun,cards)+sizeof(u32))
typedef struct {
    u32 magic,generation;
    u16 version,size;
    u8 meta[META_BYTES];
    TrophyProgress trophies;
    u32 sum;
} MetaRecord;
typedef char ExtraFitsSlot[(sizeof(ExtraRun)<=EX_SLOT_BYTES)?1:-1];
typedef char ProfileFitsSlot[(sizeof(MetaRecord)<=PROFILE_BYTES)?1:-1];
typedef char ExtensionBeforeProfile[(EX_BASE+2*EX_SLOT_BYTES<=PROFILE_BASE)?1:-1];
typedef char ProfileBeforeJournal[(PROFILE_BASE+2*PROFILE_BYTES<=JOURNAL_SRAM_OFFSET)?1:-1];
typedef char StableMetaPrefix[(META_BYTES==16)?1:-1];
typedef char StableProfileV1[(PROFILE_LEGACY_SIZE==32)?1:-1];
typedef char StableProfileV2[(sizeof(MetaRecord)==40)?1:-1];
typedef char StablePublishedV2[(EX_LEGACY_BYTES==RUN_EXTENSION_LEGACY_BYTES)?1:-1];
typedef char CardTradeSlotsMatch[(CARD_TRADE_SLOTS==CARD_TRADER_RED+1)?1:-1];
static ExtraRun sExtra EWRAM_BSS;
static u32 sGeneration,sProfileGeneration;
static u8 sSlot,sProfileSlot,sProfileLoaded;
static u32 sum_bytes(const void* src,int n) {
    const u8* b=src;u32 sum=0x9e3779b9;int i;
    for(i=0;i<n;i++)sum=(sum^b[i])*16777619u;
    return sum;
}
static void read_record(void* dst,int offset,int n) {u8* p=dst;int i;for(i=0;i<n;i++)p[i]=SRAM_BYTES[offset+i];}
static void write_record(const void* src,int offset,int n) {const u8* p=src;int i;for(i=0;i<4;i++)SRAM_BYTES[offset+i]=0;for(i=4;i<n;i++)SRAM_BYTES[offset+i]=p[i];for(i=0;i<4;i++)SRAM_BYTES[offset+i]=p[i];}
/* Checksums protect accidental damage; these bounds also keep a valid but
   unsupported record away from actor, catalogue and puzzle array indices. */
static bool8 meta_valid(const u8* meta) {
    return meta[10]<=12 && meta[11]<=12 && meta[12]<=1 && meta[13]<=4;
}
static bool8 inventory_valid(const LegacyInventory* p) {
    int i;
    u32 tail=(1u<<(LI_COUNT-96))-1u;
    if ((p->owned[3]&~tail) || (p->seen[3]&~tail) || (p->skills&~0x0FFFu) ||
        p->sword_level>4 || p->bomb_bag>3 || p->quiver>3 ||
        p->dig_upgrade>1 || p->swim_upgrade>1 || p->bottle_charm>1) return FALSE;
    for (i=0;i<4;i++)
        if (p->bottles[i] && (p->bottles[i]<LI_BOTTLE_BUTTER || p->bottles[i]>LI_CHARM_DIN)) return FALSE;
    return TRUE;
}
static bool8 discovery_spot_valid(Spot p) {
    return (p.x==255&&p.y==255) || (p.x<32&&p.y<24);
}
static int saved_room_count(int area,bool8 old_maps) {
    return old_maps?RC_FIELD_STRIDE:area==AREA_CREAM?CC_ROOMS:CELLS;
}
static bool8 handoff_valid(const HandoffState* p,bool8 legacy,bool8 old_maps) {
    int i;
    if (!meta_valid((const u8*)p) || (p->food_mask>>HF_COUNT) ||
        (p->charm_mask&~7u) || p->draft_round>3 || p->draft_state>HDRAFT_DONE ||
        (p->gold_owned&~15u) || (p->gold_fused&~15u) || (p->fusion_flags&~7u) ||
        p->contract_step>4 || p->contract_kind>HC_ITEM || p->contract_state>2 ||
        p->memory_length>6 || p->memory_known>1 ||
        p->quest.kind>HQ_BLOCKS || p->quest.state>4) return FALSE;
    if(legacy) {
        if(p->contract_target>=HS_COUNT)return FALSE;
    } else if(p->contract_state==1) {
        if(!p->contract_kind || p->contract_target<RC_FIELD_BASE ||
           p->contract_target>=RC_INTERIOR_END)return FALSE;
        if((p->contract_kind==HC_WAVE || p->contract_kind==HC_QUEST) &&
           p->contract_target>=RC_INTERIOR_BASE)return FALSE;
    } else if(p->contract_target && (p->contract_target<RC_FIELD_BASE ||
               p->contract_target>=RC_INTERIOR_END))return FALSE;
    if(p->quest.state==2) {
        const HandoffQuest* q=&p->quest;
        if(q->kind==HQ_NONE)return FALSE;
        if((q->origin_area==AREA_FOREST || q->origin_area==AREA_CREAM) &&
           q->origin_cell>=saved_room_count(q->origin_area,old_maps))return FALSE;
        if(q->origin_area!=AREA_FOREST && q->origin_area!=AREA_CREAM && q->origin_area!=AREA_HANDOFF)return FALSE;
        if(q->kind==HQ_COURIER && ((q->target_area!=AREA_FOREST && q->target_area!=AREA_CREAM) ||
           q->target_cell>=saved_room_count(q->target_area,old_maps)))return FALSE;
    }
    for (i=0;i<6;i++) if (p->memory_code[i]>3) return FALSE;
    for (i=0;i<3;i++) if (p->fuser_cell[i]>=saved_room_count(i==2?AREA_CREAM:AREA_FOREST,old_maps) ||
                         p->fuser_shape[i]>=3) return FALSE;
    return TRUE;
}
static bool8 extra_valid(void) {
    int i,nodes;
    bool8 legacy=sExtra.version==EX_LEGACY_VERSION;
    bool8 old_maps=sExtra.version<EX_VERSION;
    const CreamProgress* c=&sExtra.cream;
    if(sExtra.magic!=EX_MAGIC)return FALSE;
    if(legacy) {
        u32 old_sum;
        /* The old footer occupies the first four appended bytes. Reading
           through the existing EWRAM buffer avoids a second 1.4KB stack copy. */
        memcpy(&old_sum,sExtra.discovery,sizeof(old_sum));
        if(sExtra.size!=EX_LEGACY_BYTES || old_sum!=sum_bytes(&sExtra,offsetof(ExtraRun,discovery)))return FALSE;
    } else if(sExtra.version==EX_DISCOVERY_VERSION) {
        u32 old_sum;
        memcpy(&old_sum,&sExtra.cards,sizeof(old_sum));
        if(sExtra.size!=EX_DISCOVERY_BYTES || old_sum!=sum_bytes(&sExtra,offsetof(ExtraRun,cards)))return FALSE;
    } else if((sExtra.version!=EX_VERSION && sExtra.version!=EX_CARD_VERSION) || sExtra.size!=sizeof(sExtra) ||
              sExtra.sum!=sum_bytes(&sExtra,offsetof(ExtraRun,sum)))return FALSE;
    nodes=old_maps?EX_LEGACY_CREAM_NODES:CC_NODES;
    if (!inventory_valid(&sExtra.inventory) || !handoff_valid(&sExtra.handoff,legacy,old_maps) ||
        c->node>=nodes || (c->rewards&~CC_TOKEN_ALL) || c->boss_dead>1 || c->reserved ||
        (c->visited>>(nodes/CC_TERRACES)) ||
        ((c->chests[1]|c->cleared[1]|c->healed[1])>>(nodes-32))) return FALSE;
    for (i=0;i<EX_LEGACY_CREAM_NODES;i++)
        if (sExtra.gates[i]&~(i<nodes?(1u<<CC_EDGE_MAX)-1u:0u)) return FALSE;
    if(!legacy && ((sExtra.quest_area!=AREA_FOREST && sExtra.quest_area!=AREA_CREAM) ||
       sExtra.reserved[0] || sExtra.reserved[1] || sExtra.reserved[2]))return FALSE;
    if(!legacy)for(i=0;i<RC_ROOMS;i++) {
        const RegionalContentDiscovery* d=&sExtra.discovery[i];
        if((d->marks&~127u) || d->terrace>1)return FALSE;
        if(!discovery_spot_valid(d->door) || !discovery_spot_valid(d->npc) ||
           !discovery_spot_valid(d->mechanism) || !discovery_spot_valid(d->cache))return FALSE;
    }
    if(sExtra.version>=EX_CARD_VERSION) {
        const TradingCardProgress* cards=&sExtra.cards;
        if((cards->completed >> CARD_TRADE_SLOTS) || (cards->golden_defeated & ~cards->completed) ||
           cards->reserved[0] || cards->reserved[1])return FALSE;
        for(i=0;i<CARD_COUNT;i++)if(cards->counts[i]>CARD_STACK_MAX)return FALSE;
    }
    return TRUE;
}
static bool8 profile_valid(const MetaRecord* p) {
    if (p->magic!=PROFILE_MAGIC || !meta_valid(p->meta))
        return FALSE;
    if (p->version==RUN_PROFILE_LEGACY_VERSION) {
        u32 old_sum;
        memcpy(&old_sum,&p->trophies,sizeof(old_sum));
        return p->size==PROFILE_LEGACY_SIZE && old_sum==sum_bytes(p,offsetof(MetaRecord,trophies));
    }
    return p->version==RUN_PROFILE_VERSION && p->size==sizeof(*p) &&
           trophy_progress_valid(&p->trophies) && p->sum==sum_bytes(p,offsetof(MetaRecord,sum));
}
static bool8 find_extra(u32 base_sum) {
    int i,best=-1;u32 generation=0;
    for(i=0;i<2;i++) {read_record(&sExtra,EX_BASE+i*EX_SLOT_BYTES,sizeof(sExtra));if(extra_valid()&&sExtra.base_sum==base_sum&&(best<0||(s32)(sExtra.generation-generation)>0)){best=i;generation=sExtra.generation;}}
    if(best<0)return FALSE;
    read_record(&sExtra,EX_BASE+best*EX_SLOT_BYTES,sizeof(sExtra));sGeneration=generation;sSlot=best;return TRUE;
}
void run_extension_init(void) {
    MetaRecord record,best;
    int i;
    sGeneration=sProfileGeneration=0;sSlot=sProfileSlot=1;sProfileLoaded=FALSE;
    for(i=0;i<2;i++) {
        read_record(&record,PROFILE_BASE+i*PROFILE_BYTES,sizeof(record));
        if (profile_valid(&record) && (!sProfileLoaded || (s32)(record.generation-best.generation)>0)) {
            best=record;sProfileLoaded=TRUE;sProfileSlot=i;
        }
    }
    memset(&gHandoffState,0,META_BYTES);
    memset(&gTrophyProgress,0,sizeof(gTrophyProgress));
    if (sProfileLoaded) {
        memcpy(&gHandoffState,best.meta,META_BYTES);
        sProfileGeneration=best.generation;
        if (best.version==RUN_PROFILE_VERSION) gTrophyProgress=best.trophies;
    }
}
void run_profile_write(void) {
#if !BART_ENEMY_LAB
    MetaRecord record;
    memset(&record,0,sizeof(record));record.magic=PROFILE_MAGIC;
    record.generation=sProfileGeneration+1;record.version=RUN_PROFILE_VERSION;record.size=sizeof(record);
    memcpy(record.meta,&gHandoffState,META_BYTES);
    record.trophies=gTrophyProgress;
    record.sum=sum_bytes(&record,offsetof(MetaRecord,sum));
    write_record(&record,PROFILE_BASE+(sProfileSlot^1)*PROFILE_BYTES,sizeof(record));
    sProfileSlot^=1;sProfileGeneration=record.generation;sProfileLoaded=TRUE;
#endif
}
void run_extension_write(u32 base_sum) {
#if !BART_ENEMY_LAB
    memset(&sExtra,0,sizeof(sExtra));sExtra.magic=EX_MAGIC;
    sExtra.generation=sGeneration+1;sExtra.base_sum=base_sum;
    sExtra.version=EX_VERSION;sExtra.size=sizeof(sExtra);sExtra.inventory=gLegacyInventory;
    sExtra.cream=gCreamProgress;memcpy(sExtra.gates,gCreamOpenEdges,sizeof(gCreamOpenEdges));
    sExtra.handoff=gHandoffState;memcpy(sExtra.discovery,gRegionalDiscovery,sizeof(sExtra.discovery));
    sExtra.quest_area=gRegionalQuestArea;
    sExtra.cards=gTradingCardProgress;
    sExtra.sum=sum_bytes(&sExtra,offsetof(ExtraRun,sum));
    write_record(&sExtra,EX_BASE+(sSlot^1)*EX_SLOT_BYTES,sizeof(sExtra));
    sSlot^=1;sGeneration=sExtra.generation;run_profile_write();
#else
    (void)base_sum;
#endif
}
/* Only call after both base records have committed. Until then the other
   slot is the extension for the last complete checkpoint. */
void run_extension_mirror(void) {
#if !BART_ENEMY_LAB
    write_record(&sExtra,EX_BASE+(sSlot^1)*EX_SLOT_BYTES,sizeof(sExtra));
#endif
}
bool8 run_extension_matches(u32 base_sum,u32 seed) {
    return find_extra(base_sum) && sExtra.cream.seed==hash32(seed,0x43524541u);
}
bool8 run_extension_finished(u32 base_sum) {return find_extra(base_sum)&&sExtra.cream.boss_dead;}
static void recover_checkpoint_profile(const TradingCardProgress* cards) {
    /* A complete checkpoint can also restore a lost cross-run profile.
       Never replace a valid profile's later score or preferences. */
    bool8 changed=trophy_recover_cards(cards);
    if (!sProfileLoaded) {
        memcpy(&gHandoffState,&sExtra.handoff,META_BYTES);
        changed=TRUE;
    }
    if (changed) run_profile_write();
}
void run_extension_recover_trophies(u32 base_sum,u32 seed) {
    /* Salvage proven discoveries before the player can choose New Game. */
    if (run_extension_matches(base_sum,seed) && sExtra.version>=EX_CARD_VERSION)
        recover_checkpoint_profile(&sExtra.cards);
}
static void seed_extension(u32 seed) {
    u16 runs = gHandoffState.runs;
    legacy_items_new_run();legacy_items_seed_owned();handoff_new_run(seed);cream_runtime_new_run(seed);
    /* Rebuilding optional data on Continue is not a new expedition. */
    if (sProfileLoaded) gHandoffState.runs = runs;
    regional_content_new_run();
    handoff_resume_regional(FALSE);
}
static void migrate_map_progress(void) {
    int site;
    /* Graph indices cannot name the same places on the compact maps.
       Retain abilities, earned reward levels and trade unlocks. */
    gCreamProgress=(CreamProgress){.seed=sExtra.cream.seed,.rewards=sExtra.cream.rewards,
                                   .node=gCreamWorld.entry_node};
    gCreamNode=gCreamProgress.node;
    cream_room_reset_progress();
    for(site=RC_FIELD_BASE;site<HANDOFF_CONTRACT_BASE+4;site++) {
        u8 mask=~(1u<<(site&7));
        gHandoffState.completed[site>>3]&=mask;
        gHandoffState.won[site>>3]&=mask;
        gHandoffState.visited[site>>3]&=mask;
        gHandoffState.wave[site]=gHandoffState.remaining[site]=0;
    }
    memset(&gHandoffState.quest,0,sizeof(gHandoffState.quest));
    gHandoffState.memory_known=gHandoffState.memory_pair=0;
    if(!gHandoffState.memory_length) {
        gHandoffState.memory_length=4;
        for(site=0;site<4;site++)
            gHandoffState.memory_code[site]=hash32(gGame.seed,0x4d454d4fu+site)&3;
    }
    if(gHandoffState.contract_state!=2) {
        gHandoffState.contract_step=sExtra.version==EX_LEGACY_VERSION?0:MIN(gHandoffState.contract_step,3);
        gHandoffState.contract_state=gHandoffState.contract_kind=gHandoffState.contract_target=0;
        gHandoffState.contract_item=0;
    }
    regional_content_new_run();
    for(int color=0;color<3;color++) {
        RegionalContentPlan plan;
        gHandoffState.fuser_cell[color]=regional_content_fusion(color,&plan)?plan.cell:0;
    }
}
bool8 run_extension_load(u32 base_sum,u32 seed) {
    u8 meta[META_BYTES];
    if (!run_extension_matches(base_sum,seed)) {
        seed_extension(seed);return FALSE;
    }
    /* Run state may predate the latest death, difficulty or entitlement
       preference. Those profile facts belong to the independent record. */
    memcpy(meta,&gHandoffState,META_BYTES);
    if (!cream_generate(sExtra.cream.seed)) {seed_extension(seed);return FALSE;}
    gLegacyInventory=sExtra.inventory;gCreamProgress=sExtra.cream;gHandoffState=sExtra.handoff;
    if (sProfileLoaded) memcpy(&gHandoffState,meta,META_BYTES);
    trading_cards_new_run();
    if(sExtra.version>=EX_CARD_VERSION)gTradingCardProgress=sExtra.cards;
    else trading_cards_import_halves(gHandoffState.kinstone_shapes);
    if(sExtra.version<EX_VERSION)migrate_map_progress();
    else {
        memcpy(gCreamOpenEdges,sExtra.gates,sizeof(gCreamOpenEdges));
        gCreamNode=gCreamProgress.node;
        memcpy(gRegionalDiscovery,sExtra.discovery,sizeof(sExtra.discovery));
        gRegionalQuestArea=sExtra.quest_area;
    }
    /* An older save can have looted an ordinary chest or cache here.
       Reopen only the local tool chest. It never issues a second card. */
    for (int kind=0;kind<AREA_TOOL_COUNT;kind++) {
        int n=gCreamToolNodes[kind];
        if (!area_tool_owned(AREA_CREAM,kind)) gCreamProgress.chests[n>>5]&=~(1u<<(n&31));
    }
    recover_checkpoint_profile(&gTradingCardProgress);
    handoff_resume_regional(FALSE);
    return TRUE;
}
void run_extension_erase(void) {
#if !BART_ENEMY_LAB
    int slot,i;
    for(slot=0;slot<2;slot++)for(i=0;i<4;i++)SRAM_BYTES[EX_BASE+slot*EX_SLOT_BYTES+i]=0;
#endif
}
