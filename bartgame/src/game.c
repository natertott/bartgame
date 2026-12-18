/* BARTGAME: the game state machine, areas, room transitions, chests,
   spawning a room's monsters. */
#include "area_tools.h"
#include "gba.h"
#include "video.h"
#include "util.h"
#include "room.h"
#include "actor.h"
#include "player.h"
#include "sound.h"
#include "text.h"
#include "ui.h"
#include "world.h"
#include "roomgen.h"
#include "myst.h"
#include "enemy.h"
#include "objects.h"
#include "trading_cards.h"
#include "trophy_data.h"
#include "items.h"
#include "boss.h"
#include "npc.h"
extern u16 items_sheet_tile(void);
#include "react.h"
#include "menu.h"
#include "save.h"
#include "game.h"
#include "performance.h"
#if BART_CREAM_VARIANT >= 7
#include "cream_visuals.h"
#endif
#if BART_CREAM_VARIANT == 12
#include "cream_topology.h"
#include "cream_map_concepts.h"
#endif
#include "interactive.h"
#include "ambient.h"
#include "appearance.h"
#include "cabinet.h"
#include "arcade.h"
#include "journal.h"
#include "legacy_items.h"
#include "legacy_enemies.h"
#include "handoff_events.h"
#include "cream_runtime.h"
#include "cream_room.h"
#include "bomb_throw.h"
#include "run_extension.h"
#include "gear_menu.h"
#include "card_ui.h"
#include "card_traders.h"
#include "regional_content.h"
#include "hub_services.h"
#if BART_ENEMY_LAB
#include "enemy_prototypes.h"
#endif

GameState gGame;
u32 gSeedOverride; /* probes set this before pressing Start */
#if BART_FOREST_VARIANT >= 31
u8 gForestReviewEnabled;
s16 gForestReviewCamera[2];
u32 gForestReviewClock = 256;
static u16 sForestReviewDisplay;
static u8 sForestReviewWasEnabled;
#endif

static void draw_world(void);

/* pending transition */
static u8 sNextArea, sNextCell, sNextSide;
static u8 sTitleCursor, sTitleHasSave; /* the title's choice when a save exists */
static u8 sTransPhase;
static u8 sHubcap; /* the pending transition is the Drain Cap's: drop in at the spawn */
static u8 sCreamNextNode,sCreamDropRows,sHandoffSite,sHandoffKind;
static s16 sCreamNextX,sCreamNextY;
static u8 sCreamNextFacing;
static u8 sDropOriginCell,sDropStep,sDropFrame;
static struct {u8 area,cell,node; s16 x,y;u8 facing;} sAnnexReturn;
static u8 sNewDoorLatched;
static u8 sRouteCueFrames;
enum { ROUTE_CUE_FRAMES = 150 };
enum { SIDE_REGIONAL_RETURN=5 };

static const char* const sKeyItemText[4] = {
    "",
    INK_HIGH "Blightseeds" INK_BASE " break cracked walls.\nTap to drop one at your feet.\nHold and release to throw it farther.",
    INK_HIGH "Grail Lamp" INK_BASE " burns webs and brush.\nAssign it in Start.\nUse it to light censers.",
    INK_HIGH "Petal Cloak" INK_BASE " lets you leap gaps.\nAssign it in Start.\nHold a direction and use the Cloak.",
};

/* --------------------------------------------------------- darkness -- */
/* The gardener's rooms are dark: a window of light around the hero that
   grows with every censer lit and flares while the lamp swings. */
static u8 sDark;

static void dark_off(void) {
    sDark = 0;
    REG_DISPCNT &= ~(DCNT_WIN0 | DCNT_OBJWIN);
    REG_BLDCNT = 0;
    REG_BLDY = 0;
}

static void dark_update(void) {
    if (!sDark) return;
    int unlit = room_torches_unlit();
    if (unlit == 0) {
        dark_off();
        return;
    }
    int r = 40 + (4 - unlit) * 22 + (gPl.lamp_timer ? 14 : 0);
    int cx = PX(gPlayer->x) - gCamX, cy = PX(gPlayer->y) - 11 - gCamY;
    int x0 = CLAMP(cx - r, 0, 240), x1 = CLAMP(cx + r, 0, 240);
    int y0 = CLAMP(cy - r, 0, 160), y1 = CLAMP(cy + r, 0, 160);
    REG_WIN0H = (x0 << 8) | x1;
    REG_WIN0V = (y0 << 8) | y1;
    REG_WININ = 0x001F;  /* every layer, no effect inside the light */
    REG_WINOUT = 0x1F3F; /* darkened outside, but not in the UI's sprites */
    REG_BLDCNT = 0x00C0 | 0x0016; /* brightness down on BG1, BG2 and OBJ */
    REG_BLDY = 11;
    REG_DISPCNT |= DCNT_WIN0 | DCNT_OBJWIN;
}

/* the UI's sprites, the first n in OAM, as the OBJ window too: the dark
   leaves the HUD's icons and the speaker's face be, and only them. The
   window goes before them, where mGBA must have it as it draws them. */
static void dark_spare(int n) {
    int i;
    if (n * 2 > 128)
        return;
    for (i = n - 1; i >= 0; i--) {
        gOam[i + n].attr0 = gOam[i].attr0;
        gOam[i + n].attr1 = gOam[i].attr1;
        gOam[i + n].attr2 = gOam[i].attr2;
        gOam[i].attr0 = (gOam[i].attr0 & ~ATTR0_BLEND) | ATTR0_WINDOW;
    }
    gOamCount = n * 2;
}

/* ----------------------------------------------------- cell objects -- */
static void spawn_cell_objects(void) {
    Cell* c = &gWorld.cells[gGame.cell];
    int i;
    enemy_load_sheets_for_theme(c->theme);
    objects_room_reset();
    for (i = 0; i < gSpots.spawn_count; i++) {
        Spot point=gSpots.spawns[i];
        if(!regional_content_spawn_point(0,i,&point))continue;
        gSpots.spawns[i]=point;
        int type = enemy_pick_type(c->theme, c->stage, hash32(gWorld.seed, gGame.cell * 31 + i));
        enemy_spawn(type, point.x * 16 + 8, point.y * 16 + 14);
    }
    if (gSpots.has_boss) {
        int x = gSpots.boss.x * 16 + 16, y = gSpots.boss.y * 16 + 16;
        if (c->flags & CF_CLEARED)
            pickup_spawn(PK_GRAIL, x, y + 8);
        else
            boss_spawn(x, y);
    }
    if (gSpots.has_npc) {
        int type = c->role == ROLE_NPC_HUNT ? NPC_HERMIT : c->role == ROLE_NPC_FETCH ? NPC_NUN : NPC_GARDENER;
        npc_spawn(type, gSpots.npc.x * 16 + 8, gSpots.npc.y * 16 + 14);
    }
    if (gSpots.has_relic)
        pickup_spawn(PK_RELIC, gSpots.relic.x * 16 + 8, gSpots.relic.y * 16 + 12);
    /* Reflections are surface-attached ambient draws, not wandering actors
       that can float over a HUD panel or resemble a loose item. */
    /* the alcove's hoard: gilt that waits behind its bush or boulder */
    if (gSpots.has_treasure && !(c->opened & CELL_LOOTED)) {
        Actor* a = pickup_spawn(PK_GILT_BIG, gSpots.treasure.x * 16 + 8, gSpots.treasure.y * 16 + 12);
        if (a)
            a->v[2] = 1;
    }
}

/* ------------------------------------------------------------- areas -- */
static void load_sewer(int at_drain) {
    const RoomDef* def = &room_defs[ROOM_SEWER_MAIN];
    int i, sx = 8 * 16 + 8, sy = 11 * 16 + 14, facing = FACE_S;
    gGame.area = AREA_SEWER;
    tiles_load(TS_SEWER);
    room_load_def(def);
    legacy_surface_clear();
    actors_clear();
    sprites_reset();
    sNewDoorLatched=0;
    objects_room_reset();
    npc_room_reset();
    regional_content_clear();
    hub_services_build();
    gDbg[4] = def->object_count;
    for (i = 0; i < def->object_count; i++) {
        const u8* ob = &def->objects[i * 4];
        gDbg[5] = (gDbg[5] << 4) | ob[0];
        if (ob[0] == OBJ_NPC)
            npc_spawn(NPC_SAGE, ob[1] * 16 + 8, ob[2] * 16 + 14);
        if (ob[0] == OBJ_SHOP)
            npc_spawn(NPC_MERCHANT, ob[1] * 16 + 8, ob[2] * 16 + 14);
        if (ob[0] == OBJ_ARCADE)
            cabinet_spawn(ob[1]*16+8,ob[2]*16+14);
        if (ob[0] == OBJ_SPAWN && !at_drain) {
            sx = ob[1] * 16 + 8;
            sy = ob[2] * 16 + 14;
            facing = ob[3];
        }
        if (ob[0] == OBJ_EXIT && at_drain) {
            sx = ob[1] * 16 + 8;
            sy = ob[2] * 16 + 16 + 14;
            facing = FACE_S;
        }
    }
    if(at_drain==2){sx=HUB_CREAM_LADDER_X;sy=HUB_CREAM_RETURN_Y;facing=FACE_S;}
    if(at_drain==3){sx=17*16+8;sy=6*16+34;facing=FACE_S;}
    player_init(sx, sy, facing);
    legacy_items_room_reset();
    handoff_room_enter(AREA_SEWER,0);
    camera_update(sx, sy - 16, TRUE);
    dark_off();
    minimap_render();
}

static void load_forest(int cell, int from_side) {
    int px, py;
    gGame.area = AREA_FOREST;
    sRouteCueFrames = ROUTE_CUE_FRAMES;
    gGame.cell = cell;
    gWorld.cells[cell].flags |= CF_VISITED;
    tiles_load(TS_FOREST);
    legacy_surface_clear();
    roomgen_build(cell);
    actors_clear();
    sprites_reset();
    npc_room_reset();
    if(from_side==SIDE_REGIONAL_RETURN) {
        px=sAnnexReturn.x;py=sAnnexReturn.y;
        player_init(px,py,sAnnexReturn.facing);
    } else if (from_side == SIDE_MOUTH && gSpots.has_mouth) {
        px = gSpots.mouth.x * 16 + 8;
        py = (gSpots.mouth.y + 1) * 16 + 14;
        player_init(px, py, FACE_S);
    } else {
        roomgen_door_pos(from_side, &px, &py);
        player_init(px, py, (from_side + 2) & 3);
    }
    regional_content_place(AREA_FOREST,cell);
    camera_update(px, py - 16, TRUE);
    spawn_cell_objects();
    legacy_items_room_reset();
    handoff_room_enter(AREA_FOREST,cell);
    room_render(); /* Added regional stamps and planted-tree ownership agree. */
    dark_off();
    minimap_render();
    {
        Cell* c = &gWorld.cells[cell];
        if (c->role == ROLE_NPC_TORCH && !(c->flags & CF_QUEST_DONE))
            sDark = 1;
    }
}

/* a mystery room: the hero stands over its way out, facing in */
static void load_myst(int cell) {
    int px, py;
    gGame.area = AREA_MYST;
    gGame.cell = cell;
    tiles_load(TS_MYST);
    legacy_surface_clear();
    regional_content_clear();
    myst_build(cell);
    actors_clear();
    sprites_reset();
    objects_room_reset();
    npc_room_reset();
    enemy_load_sheets_for_theme(gWorld.cells[cell].theme);
    myst_start_pos(&px, &py);
    player_init(px, py, FACE_N);
    camera_update(px, py - 16, TRUE);
    dark_off();
    myst_enter();
    legacy_items_room_reset();
    handoff_room_enter(AREA_MYST,cell);
}

static void load_cream(int node,int px,int py,int facing) {
    gGame.area=AREA_CREAM;gGame.cell=cream_cell(node);
    sRouteCueFrames=ROUTE_CUE_FRAMES;
    tiles_load(TS_CREAM);legacy_surface_clear();memset(&gSpots,0,sizeof(gSpots));
    cream_runtime_build(node);actors_clear();sprites_reset();objects_room_reset();npc_room_reset();enemy_load_sheets_for_theme(gCreamWorld.corruption[gGame.cell]);
    if(px<0||py<0){
        CreamTerraceSpots* p=&gCreamRoom.terrace[cream_terrace(node)];
        if(node==gCreamWorld.entry_node){px=(gCreamRoom.return_door.x+1)*16;py=(gCreamRoom.return_door.y+1)*16+14;}
        else{px=p->spawns[0].x*16+8;py=p->spawns[0].y*16+14;}
    }
    player_init(px,py,facing);regional_content_place(AREA_CREAM,gGame.cell);
    legacy_items_room_reset();cream_runtime_enter();
    camera_update(px,py-16,TRUE);dark_off();minimap_render();handoff_room_enter(AREA_CREAM,gGame.cell);
#if BART_CREAM_VARIANT == 12
    cream_topology_sync();cream_map_record_heights();
#endif
#if BART_CREAM_VARIANT >= 7
    cream_visuals_build();
#endif
    room_render();
}
static void load_handoff(int site,int kind) {
    int px,py;gGame.area=AREA_HANDOFF;gGame.cell=0;
    regional_content_clear();
    tiles_load(TS_MYST);legacy_surface_clear();memset(&gSpots,0,sizeof(gSpots));
    handoff_build(site,kind,hash32(gGame.seed,site*1009+17));actors_clear();sprites_reset();objects_room_reset();npc_room_reset();enemy_load_sheets_for_theme(0);
    handoff_start_pos(&px,&py);player_init(px,py,FACE_N);legacy_items_room_reset();handoff_enter();camera_update(px,py-16,TRUE);dark_off();minimap_render();
}

static void begin_transition(int area, int cell, int side) {
    bomb_charge_cancel();
    handoff_cargo_depart();
    sNextArea = area;
    sNextCell = cell;
    sNextSide = side;
    sTransPhase = 0;
    gGame.state = GS_TRANSITION;
    fade_start(16, 2);
}

void game_travel_cream(int node,int px,int py,int facing,int drop_rows) {
    if(node<0||node>=CC_NODES)return;
    sCreamNextNode=node;sCreamNextX=px;sCreamNextY=py;sCreamNextFacing=facing;sCreamDropRows=CLAMP(drop_rows,0,4);
    if(sCreamDropRows && gGame.area==AREA_CREAM && cream_cell(node)>gGame.cell) {
        handoff_cargo_depart();
        handoff_suspend_region();regional_content_clear();
        /* Preserve the committed fall across every intervening room. The
           skipped terraces are scenery during this travel, never landings. */
        sDropOriginCell=gGame.cell;sDropStep=sDropFrame=0;
        sTransPhase=2;gGame.state=GS_TRANSITION;bomb_charge_cancel();
        gPl.sword_active=gPl.shield_up=gPl.lamp_timer=0;
        gPlayer->state=PS_JUMP;gPlayer->sub=2;gPlayer->z=0;fade_set(0);sfx_play(SFX_FALL);return;
    }
    begin_transition(AREA_CREAM,cream_cell(node),0);
}
void game_open_handoff(int site,int kind) {
    if(gGame.area!=AREA_HANDOFF) {
        sAnnexReturn.area=gGame.area;sAnnexReturn.cell=gGame.cell;sAnnexReturn.node=gCreamNode;sAnnexReturn.x=PX(gPlayer->x);sAnnexReturn.y=PX(gPlayer->y);sAnnexReturn.facing=gPlayer->facing;
    }
    sHandoffSite=site;sHandoffKind=kind;begin_transition(AREA_HANDOFF,0,0);
}
void game_legacy_boss_defeated(int type) {
    if(gGame.area==AREA_CREAM && type==LE_CREAM_GLEEROK){gCreamProgress.boss_dead=1;game_win();}
}
void game_leave_cream(void){begin_transition(AREA_SEWER,0,2);}

void game_return_to_hub(void) {
    sHubcap = 1;
    begin_transition(AREA_SEWER, 0, 0);
}

/* The Cream exit repeats the Forest ladder's BG artwork and EXIT tile.
   Both walking onto its rungs and A at its foot use the same destination. */
static bool8 sewer_use_new_door(bool8 walking_in) {
    int px,py;bool8 rung;
    if(gGame.area!=AREA_SEWER||gPlayer->state!=PS_NORMAL)return FALSE;
    px=PX(gPlayer->x);py=PX(gPlayer->y);
    if(ABS(px-HUB_CREAM_LADDER_X)>(walking_in?12:21)||py<24||py>116)return FALSE;
    rung=room_type_px(px,py-4)==TT_EXIT;
    if(walking_in && (sNewDoorLatched || (!rung && (!(gKeysHeld&KEY_UP)||gPlayer->facing!=FACE_N||py>62))))return FALSE;
    sNewDoorLatched=1;
    if(!handoff_region_unlocked(AREA_CREAM))textbox_open("The ascent requires 500 remembrance or one victory in Entitlement mode.");
    else game_travel_cream(gCreamWorld.entry_node,-1,-1,FACE_N,0);
    return TRUE;
}

/* --------------------------------------------------------- chests -- */
/* A required trial's reward follows the same item-get/equip path as any
   key item, with ownership recorded once in the existing saved Cell. */
void game_give_key_item(int cell) {
    Cell* c = &gWorld.cells[cell];
    int item = c->role_arg;
    int bit;
    if (c->role != ROLE_KEYITEM || item < 1 || item > 3 || (c->flags & CF_ITEM_TAKEN) ||
        !(gWorld.myst_flags[cell] & MF_WON))
        return;
    bit = item == 1 ? ITEM_BOMBS : item == 2 ? ITEM_LAMP : ITEM_CLOAK;
    if (item == 1)
        gPl.bombs = MAX(10, gPl.bombs);
    c->flags |= CF_CHEST_OPEN | CF_ITEM_TAKEN;
    player_item_get(bit, item == 1 ? F_ICON32_BOMBS : item == 2 ? F_ICON32_LAMP : F_ICON32_CLOAK);
    trading_card_reward(CARD_REWARD_CHEST, AREA_FOREST, cell);
    textbox_open(sKeyItemText[item]);
    sfx_play(SFX_CHEST);
}

static void give_chest(Cell* c) {
    switch (c->role) {
        case ROLE_KEYITEM:
            game_give_key_item(gGame.cell);
            break;
        case ROLE_KEYCHEST:
            gPl.keys++;
            player_item_get(0, F_ICON32_KEY);
            textbox_open("A " INK_HIGH "small key" INK_BASE ". Somewhere a lock remembers it.");
            sfx_play(SFX_KEY);
            break;
        default:
            switch (c->role_arg) {
                case CHEST_HEART_PIECE:
                    gPl.hearts_pieces++;
                    player_item_get(0, F_ICON32_HEART_PIECE);
                    if (gPl.hearts_pieces >= 4) {
                        gPl.hearts_pieces = 0;
                        gPl.hp_max += 8;
                        gPl.hp = gPl.hp_max;
                        textbox_open("A fourth " INK_HIGH "piece of heart" INK_BASE ". They beat as one: a new heart grows on the stalk.");
                    } else {
                        textbox_open("A " INK_HIGH "piece of heart" INK_BASE ". Four make a whole.");
                    }
                    break;
                case CHEST_BOMBS:
                    legacy_add_bombs(8);
                    player_item_get(0, F_ICON32_BOMBS);
                    textbox_open("Eight " INK_HIGH "blightseeds" INK_BASE ", still warm.");
                    break;
                case CHEST_BOW:
                    gPl.items2 |= ITEM2_BOW;
                    gPl.arrows = MAX(20, gPl.arrows);
                    player_item_get(0, F_ICON32_BOW);
                    player_auto_equip(EQ_BOW);
                    textbox_open("You found the " INK_HIGH "Thorn Bow" INK_BASE "!|Twenty arrows with it. Loose one with its button. The dead drop more; the Peddler sells them.");
                    break;
                case CHEST_MAP:
                    if (!area_tool_collect(AREA_FOREST, AREA_TOOL_MAP))
                        textbox_open("The Forest Map is already in your Pack.");
                    break;
                case CHEST_ASTROLABE:
                    if (!area_tool_collect(AREA_FOREST, AREA_TOOL_ASTROLABE))
                        textbox_open("The Forest Astrolabe is already in your Pack.");
                    break;
                case CHEST_HEART_CONTAINER:
                    gPl.hp_max += 8;
                    gPl.hp = gPl.hp_max;
                    player_item_get(0, F_ICON32_HEART_CONTAINER);
                    textbox_open("A " INK_HIGH "heart container" INK_BASE ". Something in the dark decided you should live longer.");
                    break;
                case CHEST_GAUNTLET:
                    player_item_get(ITEM_GAUNTLET, F_ICON32_GAUNTLET);
                    textbox_open("The " INK_HIGH "Root Gauntlet" INK_BASE ". Roots wrap the arm and remember the strength of trees: boulders lift now.");
                    break;
                default:
                    gPl.gilt += 30;
                    player_item_get(0, F_ICON32_GILT_BIG);
                    textbox_open("Thirty " INK_HIGH "gilt" INK_BASE ". The dead have no use for it.");
                    break;
            }
            break;
    }
    c->flags |= CF_CHEST_OPEN;
    if (c->role != ROLE_KEYITEM)
        trading_card_reward(CARD_REWARD_CHEST, AREA_FOREST, gGame.cell);
    sfx_play(SFX_CHEST);
}

static void check_chest(void) {
    Actor* a = gPlayer;
    if ((gGame.area != AREA_FOREST && gGame.area != AREA_MYST) || a->state != PS_NORMAL)
        return;
    if (!(a->coll & COLL_N) || a->facing != FACE_N)
        return;
    int tx = PX(a->x) >> 4, ty = (PX(a->y) - 6 - 8) >> 4;
    if (room_type(tx, ty) != TT_CHEST)
        return;
    if (gGame.area == AREA_MYST) {
        myst_chest_opened(tx, ty);
        return;
    }
    Cell* c = &gWorld.cells[gGame.cell];
    if (c->flags & CF_CHEST_OPEN)
        return;
    room_change(tx, ty, MT_CHEST_OPEN);
    give_chest(c);
}

/* ----------------------------------------------------------- shrine -- */
static void check_shrine(void) {
    Actor* a = gPlayer;
    if (gGame.area != AREA_FOREST || !gSpots.has_shrine)
        return;
    Cell* c = &gWorld.cells[gGame.cell];
    if (c->flags & CF_SHRINE_USED)
        return;
    int tx = PX(a->x) >> 4, ty = (PX(a->y) - 4) >> 4;
    if (tx == gSpots.shrine.x && ty == gSpots.shrine.y + 1) {
        c->flags |= CF_SHRINE_USED;
        gPl.hp = gPl.hp_max;
        room_change(tx, ty, MT_MOSSY_STONE);
        fx_spawn(FX_FLAME, tx * 16 + 8, ty * 16 + 4);
        sfx_play(SFX_SECRET);
        textbox_open("A shrine the blight forgot. It remembers the sun. Your wounds close.");
    }
}

/* ------------------------------------------------------------ exits -- */
static void check_exits(void) {
    if(gGame.state!=GS_PLAY)return;
    Actor* a = gPlayer;
    int px = PX(a->x), py = PX(a->y);
    if (a->state == PS_FALL || a->state == PS_DEAD || a->state == PS_ITEMGET)
        return;
    if(gGame.area==AREA_CREAM){cream_runtime_update();return;}
    if(gGame.area==AREA_HANDOFF) {
        int request=handoff_requested_site();
        if(request!=HANDOFF_NO_REQUEST){handoff_clear_request();game_open_handoff(request,handoff_site_kind(request));return;}
        if(handoff_wants_exit()) {
            if(sAnnexReturn.area==AREA_FOREST)begin_transition(AREA_FOREST,sAnnexReturn.cell,SIDE_REGIONAL_RETURN);
            else if(sAnnexReturn.area==AREA_CREAM)game_travel_cream(sAnnexReturn.node,sAnnexReturn.x,sAnnexReturn.y,sAnnexReturn.facing,0);
            else begin_transition(AREA_SEWER,0,3);
        }
        return;
    }
    if (gGame.area == AREA_SEWER) {
        if(sewer_use_new_door(TRUE))return;
        if (room_type_px(px, py - 4) == TT_EXIT && ABS(px-HUB_CREAM_LADDER_X)>12)
            begin_transition(AREA_FOREST, gWorld.entry, SIDE_S);
        return;
    }
    int cell = gGame.cell;
    if (gGame.area == AREA_MYST) {
        /* Retreat is always deliberate. A hit at the entrance must not
           eject Bloom and reset the active trial. */
        if ((a->state == PS_NORMAL || a->state == PS_CARRY) && !a->z &&
            (gKeysHeld & KEY_DOWN) && room_type_px(px, py - 4) == TT_MYST)
            begin_transition(AREA_FOREST, cell, SIDE_MOUTH);
        return;
    }
    if (room_type_px(px, py - 4) == TT_STAIRS) {
        begin_transition(AREA_SEWER, 0, 0);
        return;
    }
    if (room_type_px(px, py - 4) == TT_MYST) {
        begin_transition(AREA_MYST, cell, 0);
        return;
    }
    /* the feet box stops 12 px short of the top edge and 6 of the sides */
    int side = -1;
    if (py < 14)
        side = SIDE_N;
    else if (py > room_px_h() - 2)
        side = SIDE_S;
    else if (px < 8)
        side = SIDE_W;
    else if (px > room_px_w() - 8)
        side = SIDE_E;
    if (side < 0)
        return;
    if(!world_trial_gate_ready(cell,side)) {
        int x,y;roomgen_door_pos(side,&x,&y);player_set_pos(x,y);gPlayer->state=PS_NORMAL;gPlayer->z=gPlayer->zvel=0;
        room_trial_seal_notice(side);return;
    }
    int n = cell_neighbor(cell, side);
    if (n < 0 || gWorld.cells[cell].gate[side] == GATE_WALL) {
        a->x = CLAMP(px, 8, room_px_w() - 8) << 16;
        a->y = CLAMP(py, 8, room_px_h() - 8) << 16;
        return;
    }
    begin_transition(AREA_FOREST, n, (side + 2) & 3);
}

/* ------------------------------------------------------------ title -- */
static u8 sTitlePhase, sReplacePrompt;
static u32 sTitleSeed;
static u8 sDiedFlag;

static Canvas sTitleMenu;
u8 gTitleOptions; /* read-only presentation probe, changed by title controls */
static u8 sOptionsCursor;
static Canvas sOptionsHeader, sOptionsStyle, sOptionsColors, sOptionsPreview, sOptionsHelp;
/* Bitmap modes reserve OBJ tiles 0..511 for framebuffer space. The title
   borrows the HUD's high tiles for one 64x32 transparent text sprite. */
#define TITLE_TEXT_TILE OBJ_TILE_HUD_ICONS
static u32 sTitleTextPixels[8 * 4 * 8] EWRAM_BSS ALIGN4;

static void title_line(int row, const char* text) {
    Canvas* canvas = &sTitleMenu;
    int y = row * 11;
    int bottom = MIN(10, 31 - y);
    bool8 selected = row == sTitleCursor;
    int fill = selected ? UI_INK_GOLD : UI_INK_DARK;
    int rim = selected ? UI_INK_PALE : UI_INK_GOLD_DARK;
    for (int dy = 0; dy <= bottom; dy++) {
        int edge = MIN(dy, bottom - dy);
        int inset = MAX(0, 2 - edge);
        for (int x = inset; x < 64 - inset; x++)
            vwf_pixel(canvas, x, y + dy, !edge || x == inset || x == 63 - inset ? rim : fill);
    }
    if (selected) {
        for (int dy = 2; dy <= 8; dy++) {
            for (int x = 4; x < 8 - ABS(dy - 5); x++) vwf_pixel(canvas, x, y + dy, UI_INK_DARK);
        }
    }
    vwf_text(canvas, (64 - vwf_width(text)) / 2 + 2, y + 1,
             text, selected ? UI_INK_DARK : UI_INK_CREAM);
}

static void title_text_draw(int y) {
    OamEntry* o = oam_alloc();
    if (!o)
        return;
    o->attr0 = ATTR0_Y(y) | ATTR0_WIDE;
    o->attr1 = ATTR1_X(88) | ATTR1_SIZE(3);
    o->attr2 = ATTR2_TILE(TITLE_TEXT_TILE) | ATTR2_PRIO(0) | ATTR2_PAL(PAL_OBJ_UIKIT);
}

static void title_menu(void) {
    int row = 0;
    vwf_clear(&sTitleMenu, 0);
    if (sReplacePrompt) {
        title_line(0, "Overwrite?");
        title_line(1, "Cancel");
        title_line(2, "New game");
    } else {
        if (sTitleHasSave) title_line(row++, "Continue");
        title_line(row++, "New Game");
        title_line(row, "Options");
    }
    vwf_flush(&sTitleMenu, FALSE);
}

static void title_show(void) {
    /* Forced blank would flash white between the two fades. Keep all
       layers off over a black backdrop while uploading the bitmap. */
    MEM_PAL_BG[0] = 0;
    REG_DISPCNT = DCNT_MODE0;
    gAnimTiles = 0;
    /* An old canvas or hero upload could otherwise overwrite the bitmap
       after it is copied, including the low OBJ tiles it covers. */
    vram_flush_queue();
    dark_off();
    gBgScroll[1][0] = gBgScroll[1][1] = gBgScroll[2][0] = gBgScroll[2][1] = 0;
    actors_clear();
    oam_clear();
    bg0_clear();
    sTitleHasSave = save_exists();
    sReplacePrompt = 0;
    sTitleCursor = 0;
    gTitleOptions = 0;
    vwf_canvas_obj(&sTitleMenu, sTitleTextPixels, TITLE_TEXT_TILE, 8, 4);
    title_menu();
    dma3_copy32(title_bitmap, MEM_VRAM, TITLE_BITMAP_BYTES);
    REG_BG2CNT = BGCNT_PRIO(2);
    REG_BG2PA = REG_BG2PD = 0x0100;
    REG_BG2PB = REG_BG2PC = 0;
    REG_BG2X = REG_BG2Y = 0;
    pal_set_obj(PAL_OBJ_UIKIT, &pal_obj[PAL_OBJ_UIKIT * 16]);
    gGame.state = GS_TITLE;
    sTitlePhase = 0;
    sTitleSeed = 0x5EED;
    fade_set(16);
    fade_start(0, 1);
    REG_BLDCNT = 0x00D4; /* darken BG2 and OBJ */
    REG_BLDY = 16;
    REG_DISPCNT = DCNT_MODE3 | DCNT_OBJ_1D | DCNT_BG2 | DCNT_OBJ;
    bgm_play(BGM_TITLE);
}

/* The settings page draws the same native kit and semantic ink roles as
   actual inventory/dialogue. It never recolors the gameplay HUD. */
static void options_draw(void) {
    int ink;
    vram_flush_queue();
    text_init();
    bg0_clear();
    bg0_pool_reset_full();
    ui_backdrop_open();
    ui_frame(gBg3, UI_BG3, 0, 0, 30, 20, FR_PANEL);
    ui_frame(gBg3, UI_BG3, 1, 3, 28, 3, sOptionsCursor == 0 ? FR_SEL : FR_SLOT);
    ui_frame(gBg3, UI_BG3, 1, 7, 28, 3, sOptionsCursor == 1 ? FR_SEL : FR_SLOT);
    ui_frame(gBg3, UI_BG3, 1, 11, 7, 7, FR_PANEL);
    ui_frame(gBg3, UI_BG3, 10, 11, 19, 7, FR_BUB);
    ui_tile(gBg3, UI_BG3, 9, 14, UI_BUB_TAIL, 0);
    ui_tile(gBg3, UI_BG3, 10, 14, UI_BUB_JOIN, 0);
    gBg3Dirty = 1;

    bg0_canvas(&sOptionsHeader, 7, 1, 16, 2);
    vwf_text(&sOptionsHeader, (128 - vwf_width("Options")) / 2, 2, "Options", UI_INK_HIGH);
    vwf_flush(&sOptionsHeader, TRUE);
    bg0_canvas(&sOptionsStyle, 2, 4, 26, 2);
    ink = sOptionsCursor == 0 ? UI_INK_HIGH : UI_INK_CREAM;
    vwf_text(&sOptionsStyle, 2, 2, "Frame", sOptionsCursor == 0 ? UI_INK_HIGH : UI_INK_DIM);
    if (sOptionsCursor == 0) vwf_text(&sOptionsStyle, 47, 2, "<", ink);
    vwf_text(&sOptionsStyle, 59, 2, gAppearanceStyleNames[appearance_style()], ink);
    if (sOptionsCursor == 0) vwf_text(&sOptionsStyle, 199, 2, ">", ink);
    vwf_flush(&sOptionsStyle, TRUE);
    bg0_canvas(&sOptionsColors, 2, 8, 26, 2);
    ink = sOptionsCursor == 1 ? UI_INK_HIGH : UI_INK_CREAM;
    vwf_text(&sOptionsColors, 2, 2, "Colors", sOptionsCursor == 1 ? UI_INK_HIGH : UI_INK_DIM);
    if (sOptionsCursor == 1) vwf_text(&sOptionsColors, 47, 2, "<", ink);
    vwf_text(&sOptionsColors, 59, 2, gAppearancePaletteNames[appearance_palette()], ink);
    if (sOptionsCursor == 1) vwf_text(&sOptionsColors, 199, 2, ">", ink);
    vwf_flush(&sOptionsColors, TRUE);
    bg0_canvas(&sOptionsPreview, 11, 12, 17, 5);
    vwf_text(&sOptionsPreview, 6, 1, "Billious Peddler", UI_INK_BROWN);
    vwf_text(&sOptionsPreview, 6, 15, "Fine goods for foul places.", UI_INK_BROWN);
    vwf_text(&sOptionsPreview, 6, 26, "Bring cards to my counter.", UI_INK_BROWN);
    vwf_flush(&sOptionsPreview, TRUE);
    bg0_canvas(&sOptionsHelp, 2, 18, 26, 2);
    vwf_text(&sOptionsHelp, 4, 3, "Up/Down choose   Left/Right change   B done", UI_INK_CREAM);
    vwf_flush(&sOptionsHelp, TRUE);
    ui_backdrop_flush();
}

static void options_open(void) {
    REG_DISPCNT = DCNT_BLANK;
    REG_BLDCNT = REG_BLDY = 0;
    fade_set(0);
    gTitleOptions = 1;
    sOptionsCursor = 0;
    REG_BG0CNT = BGCNT_PRIO(0) | BGCNT_CHARBASE(2) | BGCNT_SCREENBASE(23) | BGCNT_SIZE_32x32;
    REG_BG3CNT = BGCNT_PRIO(3) | BGCNT_CHARBASE(3) | BGCNT_SCREENBASE(22) | BGCNT_SIZE_32x32;
    gBgScroll[0][0] = gBgScroll[0][1] = 0;
    gBgScroll[3][0] = gBgScroll[3][1] = 0;
    tiles_init();
    options_draw();
    oam_clear();
    face_load(F_FACE_PEDDLER);
    face_draw(12, 92, 0);
    video_show(DCNT_BG0 | DCNT_BG3 | DCNT_OBJ);
}

static void options_update(void) {
    bool8 changed = FALSE;
    if (gKeysDown & (KEY_A | KEY_B | KEY_START)) {
        appearance_save();
        title_show();
        sTitleCursor = sTitleHasSave ? 2 : 1;
        title_menu();
        sfx_play(SFX_MENU);
        return;
    }
    if (gKeysDown & (KEY_UP | KEY_DOWN)) {
        sOptionsCursor ^= 1;
        changed = TRUE;
    }
    if (gKeysDown & (KEY_LEFT | KEY_RIGHT)) {
        int delta = (gKeysDown & KEY_RIGHT) ? 1 : 2;
        if (sOptionsCursor == 0)
            changed |= appearance_set_style((appearance_style() + delta) % AP_COUNT);
        else
            changed |= appearance_set_palette((appearance_palette() + delta) % AP_COUNT);
    }
    if (changed) {
        options_draw();
        sfx_play(SFX_MENU);
    }
    face_draw(12, 92, 0);
}

static void title_restore_world(void) {
    REG_DISPCNT = DCNT_MODE0 | DCNT_BLANK | DCNT_OBJ_1D;
    REG_BLDCNT = REG_BLDY = 0;
    REG_BG2CNT = BGCNT_PRIO(2) | BGCNT_CHARBASE(0) | BGCNT_SCREENBASE(28) | BGCNT_SIZE_64x64;
    tiles_init();
    text_init(); /* the bitmap replaced BG0's font, HUD and kit tiles */
}

static void start_run(u32 seed) {
    gGame.seed = seed;
    gGame.run_frames = 0;
    gGame.deaths = 0;
    gGame.kills = 0;
    world_generate_tuned(seed, &world_profiles[WORLD_FOCUSED]);
    player_new_game();
    legacy_items_new_run();handoff_new_run(seed);cream_runtime_new_run(seed);regional_content_new_run();handoff_resume_regional(FALSE);run_profile_write();
    title_restore_world();
    gAnimTiles = 1;
    bg0_clear();
    load_sewer(0);
#if BART_ENEMY_LAB
    /* Review-only ROM: ordinary generated forest, isolated test encounters.
       This branch is absent from the normal game and its random roster. */
    load_forest(gWorld.entry, SIDE_S);
    gPl.items=ITEM_SWORD|ITEM_BOMBS|ITEM_LAMP|ITEM_CLOAK|ITEM_GAUNTLET|ITEM_SHIELD;
    gPl.items2=ITEM2_BOW|ITEM2_MAP;
    gPl.bombs=20;gPl.arrows=50;
    gPl.equip[SLOT_A]=EQ_BOMBS;gPl.equip[SLOT_B]=EQ_SWORD;gPl.equip[SLOT_L]=EQ_SHIELD;
    gEnemyPrototypeRequest=1;
#endif
    gGame.state = GS_PLAY;
    fade_set(16);
    fade_start(0, 1);
    video_show(DCNT_BG0 | DCNT_BG1 | DCNT_BG2 | DCNT_OBJ);
#if BART_ENEMY_LAB
    bgm_play(BGM_FOREST);
    textbox_open("Enemy prototype lab.|Select: next encounter. B: sword. L: shield. A: bombs. Start: change tools.|Work in progress: charge, burrow, armor, then mixed.");
#else
    bgm_play(BGM_SEWER);
    textbox_open("Left ladder leads to the Forest.\nRight ladder leads to Curdled Cream.\nB sword   R roll   Start gear");
#endif
}

/* a saved run wakes in the drain with everything it had */
static void continue_run(void) {
    if (!save_load()) {
        start_run(sTitleSeed >> 4);
        return;
    }
    title_restore_world();
    gAnimTiles = 1;
    bg0_clear();
    load_sewer(0);
    gGame.state = GS_PLAY;
    fade_set(16);
    fade_start(0, 1);
    video_show(DCNT_BG0 | DCNT_BG1 | DCNT_BG2 | DCNT_OBJ);
    bgm_play(BGM_SEWER);
    bool8 recovered = save_recovered();
    bool8 reward = handoff_claim_inn_reward();
    if (reward) save_write();
    if (recovered)
        textbox_open("Damaged save recovered. Check your gear and progress before leaving the Drain.");
    else if (gWorld.cells[gWorld.goal].flags & CF_CLEARED)
        textbox_open("The Heart is still. Return to its clearing and take the Grail.");
    else if (reward)
        textbox_open("You wake in the drain again. The wood remembers what you opened.|Your pending reward is in your satchel.");
    else
        textbox_open("You wake in the drain again. The wood remembers what you opened, and so do you.");
}

static void update_title(void) {
    int choices = sTitleHasSave ? 3 : 2;
    if (gTitleOptions) {
        options_update();
        return;
    }
    sTitleSeed = sTitleSeed * 1103515245u + 12345u + gFrame;
    if (sReplacePrompt) {
        title_text_draw(118);
        if (gKeysDown & (KEY_B | KEY_START | KEY_A)) {
            bool8 confirmed = !(gKeysDown & KEY_B) && sTitleCursor == 2;
            sReplacePrompt = 0;
            sTitleCursor = 1;
            title_menu();
            if (confirmed) {
                sTitlePhase = 1;
                fade_start(16, 2);
            }
            sfx_play(SFX_MENU);
        } else if (gKeysDown & (KEY_UP | KEY_DOWN)) {
            sTitleCursor = 3 - sTitleCursor;
            title_menu();
            sfx_play(SFX_MENU);
        }
        return;
    }
    if (sTitlePhase == 0 && (gKeysDown & (KEY_UP | KEY_DOWN))) {
        sTitleCursor = (sTitleCursor + ((gKeysDown & KEY_DOWN) ? 1 : choices - 1)) % choices;
        title_menu();
        sfx_play(SFX_MENU);
    }
    title_text_draw(118);
    if (sTitlePhase == 0 && (gKeysDown & (KEY_START | KEY_A))) {
        if (sTitleHasSave && sTitleCursor == 1) {
            sReplacePrompt = 1;
            title_menu();
            sfx_play(SFX_MENU);
            return;
        }
        if (sTitleCursor == choices - 1) {
            options_open();
            sfx_play(SFX_MENU);
            return;
        }
        sTitlePhase = 1;
        fade_start(16, 2);
        sfx_play(SFX_MENU);
    }
    if (sTitlePhase == 1 && fade_done()) {
        if (sTitleHasSave && sTitleCursor == 0)
            continue_run();
        else
            start_run(gSeedOverride ? gSeedOverride : (sTitleSeed >> 4));
    }
}

/* -------------------------------------------------------------- win -- */
static u16 sWinTimer;
static u8 sWinKind;

static void finish_run(enum TrophyVictory kind) {
    sWinKind=kind;
    handoff_on_win();
    trophy_note_victory(kind);
    save_erase(); /* Victory retires this run; journal/settings are separate. */
    gGame.state = GS_WIN;
    sWinTimer = 0;
    fade_start(16, 1);
    bgm_play(BGM_WIN);
}
void game_win(void) {finish_run(gCreamProgress.boss_dead?TROPHY_VICTORY_SUMMIT:TROPHY_VICTORY_GRAIL);}
void game_win_chain(void) {finish_run(TROPHY_VICTORY_SEALS);}

static void update_win(void) {
    sWinTimer++;
    if (sWinTimer < 40) {
        draw_world();
        return;
    }
    if (sWinTimer == 40) {
        static Canvas plate, body, stats, press;
        int secs = gGame.run_frames / 60, i, x;
        const char* heading=sWinKind==TROPHY_VICTORY_SEALS?"The four seals shine":sWinKind==TROPHY_VICTORY_SUMMIT?"The summit is stilled":"The Heart is cut";
        const char* line1=sWinKind==TROPHY_VICTORY_SEALS?"Earth answers the wandering root.":sWinKind==TROPHY_VICTORY_SUMMIT?"The mountain exhales, slowly.":"The wood breathes again, slowly.";
        const char* line2=sWinKind==TROPHY_VICTORY_SEALS?"Gilt and rot share a final light.":sWinKind==TROPHY_VICTORY_SUMMIT?"A violet flame sleeps in the curd.":"Somewhere a king stops dreaming.";
        char buf[12];
        u16* m;
        actors_clear();
        video_show(DCNT_BG0);
        bg0_clear();
        bg0_pool_reset_full();
        m = bg0_map();
        /* the tale's end in a panel under a gold plate, the run's count in
           two columns under a rule */
        ui_frame(m, UI_BG0, 3, 4, 24, 12, FR_PANEL);
        x = ui_plate_tiles(vwf_width(heading), 6);
        bg0_plate(&plate, (30 - x) / 2, 3, heading, UI_INK_GOLD, TRUE);
        bg0_canvas(&body, 4, 6, 22, 3);
        vwf_clear(&body, UI_INK_NAVY); /* BG0 alone: nothing behind the panel */
        /* These words have a guaranteed themed panel behind them. A dark
           outline would merge the vellum theme's dark body letters into
           thick blobs; reserve the outline for floating title prompts. */
        vwf_text(&body, (body.tw * 8 - vwf_width(line1)) / 2,2,line1,UI_INK_CREAM);
        vwf_text(&body, (body.tw * 8 - vwf_width(line2)) / 2,13,line2,UI_INK_CREAM);
        ui_tile(m, UI_BG0, 6, 10, UI_RULE_END, UI_HF);
        for (i = 7; i < 23; i++)
            ui_tile(m, UI_BG0, i, 10, UI_RULE, 0);
        ui_tile(m, UI_BG0, 23, 10, UI_RULE_END, 0);
        bg0_canvas(&stats, 5, 11, 20, 4);
        vwf_clear(&stats, UI_INK_NAVY);
        vwf_text(&stats, 4, 2, "Gilt", UI_INK_DIM);
        vwf_text(&stats, 40, 2, vwf_num(buf, gPl.gilt, 0), UI_INK_GOLD);
        vwf_text(&stats, 84, 2, "Time", UI_INK_DIM);
        x = vwf_text(&stats, 120, 2, vwf_num(buf, secs / 60, 0), UI_INK_GOLD);
        x = vwf_text(&stats, x, 2, ":", UI_INK_GOLD);
        buf[0] = '0' + (secs % 60) / 10;
        buf[1] = '0' + secs % 10;
        buf[2] = 0;
        vwf_text(&stats, x, 2, buf, UI_INK_GOLD);
        vwf_text(&stats, 4, 16, "Deaths", UI_INK_DIM);
        vwf_text(&stats, 40, 16, vwf_num(buf, gGame.deaths, 0), UI_INK_GOLD);
        vwf_text(&stats, 84, 16, "Slain", UI_INK_DIM);
        vwf_text(&stats, 120, 16, vwf_num(buf, gGame.kills, 0), UI_INK_GOLD);
        bg0_canvas(&press, 11, 17, 8, 2);
        vwf_text_fx(&press, (press.tw * 8 - vwf_width("Press Start")) / 2, 3,
                    "Press Start", UI_INK_PALE, UI_INK_DARK, FX_OUTLINE);
        vwf_flush(&plate, TRUE);
        vwf_flush(&body, TRUE);
        vwf_flush(&stats, TRUE);
        vwf_flush(&press, TRUE);
        fade_start(0, 1);
    }
    if (sWinTimer > 120 && (gKeysDown & KEY_START))
        title_show();
}

/* ----------------------------------------------------------- states -- */
void game_init(void) {
    appearance_init();
    handoff_init();run_extension_init();
    journal_init();
    text_init(); /* load saved marker/kit geometry before the title picker */
    title_show();
}

/* Reuse the current UI's directional marks. Offscreen markers point back
   toward their actual approach, leaving the clear middle of the field alone. */
static void route_cue(int world_x,int world_y,int facing) {
    int x=world_x-gCamX,y=world_y-gCamY;
    if(x<10)facing=FACE_W;
    else if(x>228)facing=FACE_E;
    else if(y<30)facing=FACE_N;
    else if(y>140)facing=FACE_S;
    bool8 vertical=facing==FACE_N||facing==FACE_S;
    int before=gOamCount;
    draw_sprite(CLAMP(x,10,vertical?202:228)-4,CLAMP(y,vertical?28:40,vertical?144:122)-4,
                SHEET_UIMARKS,OBJ_TILE_UI,vertical?F_UIMARKS_NEXT:F_UIMARKS_PICK,
                facing==FACE_W,0,PAL_OBJ_UI);
    if(facing==FACE_N&&gOamCount>before)gOam[gOamCount-1].attr1|=ATTR1_VFLIP;
}

/* Guide one flame at a time, including when the entire row is beyond
   the camera. The nearest unfinished bowl is also the next useful hint. */
static void draw_objective_hud(void) {
    int count = 0, lit = 0, nearest = 0x7fff, goal_x = 0, goal_y = 0;
    if (gGame.area == AREA_FOREST && gWorld.cells[gGame.cell].role == ROLE_NPC_TORCH &&
        !(gWorld.cells[gGame.cell].flags & CF_QUEST_DONE))
        count = gSpots.torch_count;
    else if (gGame.area == AREA_MYST && myst_kind() == MK_TORCHES && !myst_done())
        count = 3;
    else if (gGame.area == AREA_HANDOFF && handoff_current_kind() == HS_TORCHES)
        count = 3;
    for (int i = 0; i < count; i++) {
        int x, y;
        bool8 cold;
        if (gGame.area == AREA_HANDOFF) {
            cold = handoff_censer_cold(i, &x, &y);
        } else {
            if (gGame.area == AREA_MYST)
                myst_censer_pos(i, &x, &y);
            else {
                x = gSpots.torches[i].x;
                y = gSpots.torches[i].y;
            }
            cold = room_type(x, y) == TT_TORCH;
        }
        if (!cold) {
            lit++;
            continue;
        }
        x = x * 16 + 8;
        y = y * 16 + 8;
        int distance = ABS(x - PX(gPlayer->x)) + ABS(y - PX(gPlayer->y));
        if (distance < nearest) {
            nearest = distance;
            goal_x = x;
            goal_y = y - 14;
        }
    }
    hud_draw(lit, count);
    if (!count || gGame.state != GS_PLAY || textbox_active()) return;
    if (lit == count && gGame.area == AREA_FOREST) {
        /* Keep the turn-in visible even after leaving and coming back. */
        goal_x = gSpots.npc.x * 16 + 8;
        goal_y = gSpots.npc.y * 16 - 18;
    } else if (lit == count) {
        return;
    }
    route_cue(goal_x, goal_y - ((gFrame >> 4) & 1), FACE_S);
}

static void draw_route_cues(void) {
    if(gGame.state!=GS_PLAY||!sRouteCueFrames||textbox_active())return;
    if(gGame.area==AREA_FOREST) {
        const Cell* cell=&gWorld.cells[gGame.cell];
        for(int side=0;side<4;side++) {
            int gate=cell->gate[side];
            int x,y;
            if(gate==GATE_WALL||gate==GATE_EXIT||
               (gate!=GATE_OPEN&&gate!=GATE_THORN&&!world_gate_open(gGame.cell,side)))continue;
            roomgen_door_pos(side,&x,&y);
            route_cue(x,y-9,side);
        }
        if(cell->role==ROLE_KEYITEM&&!(cell->flags&CF_ITEM_TAKEN)&&gSpots.has_mouth)
            route_cue(gSpots.mouth.x*16+8,gSpots.mouth.y*16+16,FACE_N);
    }
    if(gGame.area==AREA_CREAM) {
        int node=gCreamNode,cell=cream_cell(node),t=cream_terrace(node),cx=gCreamRoom.climb_x;
        bool8 cave_marked=FALSE;
        for(int i=0;i<cream_edge_count(node);i++) {
            const CreamEdge* e=cream_edge(node,i);
            int target=cream_cell(e->target),x,y;
            if(e->require && (e->require==CC_TOKEN_CAPE_PACCI?
               !cream_edge_open(e,cream_runtime_tokens()):!(gCreamOpenEdges[node]&(1u<<i))))continue;
            if(e->kind==CC_WALK) {
                int west=target%CC_WIDTH<cell%CC_WIDTH;
#if BART_CREAM_VARIANT == 12
                cream_room_walk_pos(node,i,&x,&y);
#else
                x=west?24:CREAM_ROOM_W*16-24;
                y=(t==CC_UPPER?6:19)*16+14;
#endif
                route_cue(x,y-9,west?FACE_W:FACE_E);
            } else if(e->kind==CC_CLIMB) {
                x=(cx+1)*16;
                y=target==cell?(gCreamRoom.lower_top[cx]+1)*16:20;
                route_cue(x,y,FACE_N);
            } else if(e->kind==CC_DROP) {
                cream_room_drop_pos(node,i,&x,&y);
                route_cue(x,y-8,FACE_S);
            } else if(e->kind==CC_CAVE && !cave_marked) {
                cream_room_cave_pos(t,&x,&y);
                route_cue(x,y-10,FACE_N);
                cave_marked=TRUE;
            }
        }
    }
}

static void draw_world(void) {
#if BART_FOREST_VARIANT >= 31
    if (!gForestReviewEnabled) {
#endif
        PERF_CALL(PF_HUD,textbox_draw()); /* UI first in OAM: between sprites the order rules */
        PERF_CALL(PF_HUD,draw_objective_hud());
        PERF_CALL(PF_HUD,draw_route_cues());
#if BART_FOREST_VARIANT >= 31
    }
#endif
    if (sDark)
        dark_spare(gOamCount);
    PERF_CALL(PF_GLITTER_FRONT,ambient_draw(TRUE));
    PERF_CALL(PF_FOLK_FRONT,npcs_draw_front());
    cabinet_draw(TRUE);
    PERF_CALL(PF_INTERACTIVE_BACK,interactive_draw(FALSE));
    PERF_CALL(PF_PLAYER_DRAW,player_draw());
    legacy_items_draw();
    cream_runtime_draw();handoff_draw();
    PERF_CALL(PF_ENEMIES_DRAW,enemies_draw());
    PERF_CALL(PF_FOLK_DRAW,npcs_draw());
    PERF_CALL(PF_OBJECTS_DRAW,objects_draw());
    cabinet_draw(FALSE);
    PERF_CALL(PF_INTERACTIVE_FRONT,interactive_draw(TRUE));
    PERF_CALL(PF_GLITTER_BACK,ambient_draw(FALSE));
}

u32 gDbgSpawn; /* probes: (count << 8) | type, spawns around the hero */

static void debug_spawn(void) {
    if (!gDbgSpawn)
        return;
    int type = gDbgSpawn & 0xFF, n = gDbgSpawn >> 8, i;
    gDbgSpawn = 0;
    for (i = 0; i < n; i++) {
        int px = PX(gPlayer->x) - 60 + (i % 8) * 16;
        int py = PX(gPlayer->y) - 60 + (i / 8) * 20;
        enemy_spawn(type, CLAMP(px, 24, room_px_w() - 24), CLAMP(py, 40, room_px_h() - 24));
    }
}

static bool8 try_facing_npc(void) {
    if (!(gKeysDown & KEY_A) || !npc_try_talk())
        return FALSE;
    bomb_charge_cancel();
    gKeysDown &= ~KEY_A;
    if (shop_active())
        shop_draw();
    else
        draw_world();
    return TRUE;
}

static void update_play(void) {
#if BART_ENEMY_LAB
    enemy_prototypes_tick();
#endif
    debug_spawn();
    if(!(gKeysHeld&KEY_UP))sNewDoorLatched=0;
    if(handoff_menu_active()){bomb_charge_cancel();handoff_menu_update();return;}
    if (npc_dialogue_active()) {
        bomb_charge_cancel();
        npc_dialogue_update();
        if (shop_active()) {
            shop_draw(); /* the whole screen: no world behind it */
            return;
        }
        PERF_CALL(PF_NPCS_UPDATE,npcs_update());
        draw_world();
        return;
    }
    if (textbox_active()) {
        bomb_charge_cancel();
        textbox_update();
        draw_world();
        return;
    }
    if (handoff_show_reward()) { draw_world(); return; }
    if ((gKeysDown & KEY_SELECT) && gPlayer->state == PS_NORMAL && card_traders_try_open()) return;
    /* Facing an actual Forest quest giver wins over a nearby annex's broad
       A radius. The annex is still available at its mouth. */
    if (gGame.area == AREA_FOREST && try_facing_npc())
        return;
    if((gKeysDown&KEY_A)&&gPlayer->state==PS_CARRY&&handoff_try_interact()) {gKeysDown&=~KEY_A;if(!handoff_menu_active())draw_world();return;}
    if((gKeysDown&KEY_A)&&gPlayer->state==PS_NORMAL) {
        if(sewer_use_new_door(FALSE)){gKeysDown&=~KEY_A;return;}
        if((gGame.area==AREA_MYST && myst_try_interact()) ||
           cream_runtime_interact() || handoff_try_interact()) {
            gKeysDown &= ~KEY_A;
            if (!handoff_menu_active()) draw_world();
            return;
        }
    }
    if ((gKeysDown&KEY_A) && cabinet_try_interact()) {
        bomb_charge_cancel();
        gKeysDown &= ~KEY_A;
        return;
    }
    if (gGame.area != AREA_FOREST && try_facing_npc())
        return;
    int previous_terrace=gCreamNode;
    bool8 tool_movement=legacy_items_pre_player();
    if(!tool_movement&&!handoff_pre_player()&&!cream_runtime_pre_player())PERF_CALL(PF_PLAYER_UPDATE,player_update());
    legacy_items_post_player();
    if (gPlayer->state == PS_DEAD) {
        if (gPl.dead_timer > 120) {
            gPl.hp = gPl.hp_max;
            gGame.deaths++;
            handoff_on_death();run_profile_write();
            sDiedFlag = 1;
            save_write(); /* and at a death: the wood keeps what was opened */
            begin_transition(AREA_SEWER, 0, 0);
        }
        draw_world();
        return;
    }
    if (gKeysDown & KEY_START) {
        bomb_charge_cancel();
        menu_open();
        return;
    }
    PERF_CALL(PF_ITEMS_UPDATE,items_update());
    legacy_items_update();
    PERF_CALL(PF_ENEMIES_UPDATE,enemies_update());
    PERF_CALL(PF_NPCS_UPDATE,npcs_update());
    PERF_CALL(PF_OBJECTS_UPDATE,objects_update());
    if (gGame.area == AREA_MYST)
        PERF_CALL(PF_ROOM_EVENTS,myst_update());
    handoff_update();
    if(gGame.state!=GS_PLAY){draw_world();return;}
    PERF_CALL(PF_ROOM_EVENTS,check_chest());
    PERF_CALL(PF_ROOM_EVENTS,check_shrine());
    PERF_CALL(PF_ROOM_EVENTS,check_exits());
    if(gGame.area==AREA_CREAM&&gCreamNode!=previous_terrace)sRouteCueFrames=ROUTE_CUE_FRAMES;
    if(sRouteCueFrames&&!textbox_active())sRouteCueFrames--;
    PERF_CALL(PF_CAMERA_DARK,camera_update(PX(gPlayer->x), PX(gPlayer->y) - 16, FALSE));
    PERF_CALL(PF_CAMERA_DARK,dark_update());
    draw_world();
}

static void update_transition(void) {
    if(sTransPhase==2) {
        int speed=MIN(9,2+sDropFrame/6),px=PX(gPlayer->x),py=PX(gPlayer->y)+speed;
        sDropFrame=MIN(60,sDropFrame+1);gPlayer->state=PS_JUMP;gPlayer->sub=2;gPlayer->z=0;gPlayer->y=Q16(py);
        if(py>=room_px_h()+16) {
            int next=sDropOriginCell+(++sDropStep)*CC_WIDTH;
            if(sDropStep>=sCreamDropRows || next>=CC_ROOMS || next==cream_cell(sCreamNextNode)) {
                load_cream(sCreamNextNode,sCreamNextX,sCreamNextY,sCreamNextFacing);
                cream_runtime_drop(1);gGame.state=GS_PLAY;sCreamDropRows=0;return;
            }
            /* A real generated intervening cliff is rendered with its own
               palette and geometry, but no interactions or AI are advanced. */
            u32 visited=gCreamProgress.visited;
            gGame.area=AREA_CREAM;gGame.cell=next;tiles_load(TS_CREAM);legacy_surface_clear();
            cream_runtime_build(cream_node(next,CC_UPPER));gCreamProgress.visited=visited;
            actors_clear();sprites_reset();objects_room_reset();npc_room_reset();enemy_load_sheets_for_theme(gCreamWorld.corruption[next]);
            player_init(CLAMP(px,24,room_px_w()-24),14,FACE_S);legacy_items_room_reset();cream_runtime_room_reset();gPlayer->state=PS_JUMP;gPlayer->sub=2;gPlayer->z=0;
#if BART_CREAM_VARIANT == 12
            /* Intervening screens show the same native physical topology,
               without starting their actors, optional events or rewards. */
            cream_topology_sync();cream_map_record_heights();cream_visuals_build();room_render();
#endif
            camera_update(PX(gPlayer->x),0,TRUE);dark_off();minimap_render();
        } else camera_update(px,py-16,FALSE);
        draw_world();return;
    }
    draw_world();
    if (sTransPhase == 0) {
        if (!fade_done())
            return;
        if (sNextArea == AREA_SEWER) {
            load_sewer(sHubcap ? 0 : sNextSide==2?2:sNextSide==3?3:1);
            if (sHubcap) {
                sHubcap = 0;
                player_drop_in();
            }
            bgm_play(BGM_SEWER);
        } else if(sNextArea==AREA_CREAM) {
            load_cream(sCreamNextNode,sCreamNextX,sCreamNextY,sCreamNextFacing);
            if(sCreamDropRows)cream_runtime_drop(sCreamDropRows);
            bgm_play(BGM_FOREST);
        } else if(sNextArea==AREA_HANDOFF) {
            load_handoff(sHandoffSite,sHandoffKind);
        } else if (sNextArea == AREA_MYST) {
            load_myst(sNextCell);
        } else {
            int was_forest = (gGame.area == AREA_FOREST);
            load_forest(sNextCell, sNextSide);
            if (!was_forest)
                bgm_play(BGM_FOREST);
        }
        sTransPhase = 1;
        fade_start(0, 2);
        return;
    }
    if (fade_done()) {
        gGame.state = GS_PLAY;
        if (sDiedFlag) {
            sDiedFlag = 0;
            textbox_open_named("The Bloom", F_FACE_BLOOM_SURPRISED, "The muck takes me back. It always does. The wood keeps what I opened...");
        }
    }
}

void game_update(void) {
#if BART_FOREST_VARIANT >= 31
    if (gForestReviewEnabled) {
        /* A frozen, HUD-free native camera view for a registered panorama.
           This does not run movement, combat, AI, input or world generation.
           The harness holds the same phase before tiles_animate as well. */
        if (!sForestReviewWasEnabled) {
            sForestReviewDisplay = REG_DISPCNT;
            sForestReviewWasEnabled = 1;
        }
        REG_DISPCNT = sForestReviewDisplay & ~DCNT_BG0;
        gFrame = gForestReviewClock;
        gCamX = CLAMP(gForestReviewCamera[0], 0, MAX(0, room_px_w()-240));
        gCamY = CLAMP(gForestReviewCamera[1], 0, MAX(0, room_px_h()-160));
        gBgScroll[1][0] = gBgScroll[2][0] = gBgScroll[3][0] = gCamX;
        gBgScroll[1][1] = gBgScroll[2][1] = gBgScroll[3][1] = gCamY;
        draw_world();
        return;
    }
    if (sForestReviewWasEnabled) {
        REG_DISPCNT = sForestReviewDisplay;
        sForestReviewWasEnabled = 0;
    }
#endif
    if (gGame.state == GS_PLAY || gGame.state == GS_TRANSITION)
        gGame.run_frames++;
    switch (gGame.state) {
        case GS_TITLE: update_title(); break;
        case GS_PLAY: update_play(); break;
        case GS_TRANSITION: update_transition(); break;
        case GS_MAP:
            if (gCardUiMode) card_ui_update();
            else if (gear_menu_active()) gear_menu_update();
            else menu_update();
            if (gGame.state == GS_PLAY) {
                oam_clear();
                draw_world();
            }
            break;
        case GS_ARCADE:
            arcade_update();
            if (gGame.state==GS_PLAY && !handoff_menu_active()) {
                oam_clear();
                draw_world();
            }
            break;
        case GS_WIN: update_win(); break;
        default: break;
    }
}
