/* BARTGAME: the player. The Bloom, half man half plant, moves like Link.

   The TMC handoff anchors the roll, knockback and gravity. Bloom's ground
   speeds and committed sword use the game-specific pacing:
     walk 1.5 px/f, guard 0.875, roll 26 movement updates (3.0, then 2.0,
     then +0.125 per update),
     sword uses the selected shared body/blade/contact clock (15 updates for
     Step-and-cut), knockback 1.5 px/f for 8 frames with 30 iframes,
     gravity 0.125 px/f^2, cape jump zvel 2.0, pit fall costs 2. */
#include "gba.h"
#include "video.h"
#include "room.h"
#if BART_FOREST_VARIANT >= 31
#include "forest_trees.h"
#endif
#include "actor.h"
#include "player.h"
#include "legacy_items.h"
#include "handoff_events.h"
#include "cream_runtime.h"
#include "legacy_enemies.h"
#include "bomb_throw.h"
#include "handoff_mobility.h"
#include "handoff_objects.h"
#include "journal.h"
#include "sound.h"
#include "react.h"
#include "objects.h"
#if BART_FOREST_VARIANT >= 11
#include "game.h"
#endif

/* The additive mobility callback is above the local facing helper. */
static int facing_from_dir(int dir,int cur);

Actor* gPlayer;
PlayerState gPl;
static u8 sCarryEnemy;

#define WALK_SPEED Q8(1.5)
#define GUARD_SPEED Q8(0.875)
#define WALK_STEP_TICKS 6
#define GUARD_STEP_TICKS 10
/* The final 0xC1 cue advances the last roll step before recovery. */
#define ROLL_FRAMES 26
#define ROLL_RECOVERY_AGE 18
#if BLOOM_SWING_STUDY
#define ATTACK_FRAMES BLOOM_SWING_FRAMES
#define ATTACK_RECOVERY_AGE (BLOOM_SWING_ACTIVE_LAST + 1)
#else
#define ATTACK_FRAMES 15
#define ATTACK_RECOVERY_AGE 13
#endif
#define HURT_FRAMES 8
#define FALL_FRAMES 36
#define HERO_TILE OBJ_TILE_HERO
#define SWORD_TILE OBJ_TILE_SWORD
#define SHIELD_TILE OBJ_TILE_SHIELD

static u8 sLastFrame = 0xFF;
static u8 sLastShieldFrame = 0xFF;
static u8 sWalkTimer;
static u8 sQueuedRollDir;
/* Visual action state is transient, outside PlayerState/save data. One
   streamed 32x32 layer serves the sword, held tools and airborne cape. */
static u16 sActionTile, sLastActionFrame, sShadowTile;
static u8 sUseItem, sUseTimer, sUseLength, sUseFacing;

static inline bool8 is_wall_attack(int state) {
#if BART_CREAM_VARIANT == 12
    return state == PS_WALL_ATTACK;
#else
    (void)state;
    return FALSE;
#endif
}

#if BART_FOREST_VARIANT >= 11
/* A copy of existing body ink, never a new pose or a change to the hero slot. */
static u16 sCanopyTile;
static u8 sCanopyCutoff,sCanopyReady;
static u16 sCanopyPixels[256] EWRAM_BSS ALIGN4;
volatile u16 gForestV3Visibility[12] EWRAM_BSS;
#endif

#if BLOOM_SWING_STUDY
/* Read-only capture diagnostics, outside actor/save data. A completed render
   snapshot is associated with its queued body/FX frame, then with the next
   hardware upload; it is never painted into ordinary gameplay. */
volatile u32 gSwordStudyRenderSequence;
volatile s16 gSwordStudyRender[16];
#endif

static void hero_set_frame(int frame) {
    if (frame == sLastFrame)
        return;
    sLastFrame = frame;
    const SpriteSheet* sh = &sheets[SHEET_HERO];
    vram_queue(sh->tiles + frame * sh->frame_tiles * 16, OBJ_TILE(HERO_TILE), sh->frame_tiles * 32);
}

void player_new_game(void) {
    memset(&gPl, 0, sizeof(gPl));
    gPl.hp_max = 24;
    gPl.hp = 24;
    gPl.items = ITEM_SWORD | ITEM_SHIELD;
    gPl.sword_dmg = 2;
    gPl.equip[SLOT_A] = EQ_NONE;
    gPl.equip[SLOT_B] = EQ_SWORD;
    gPl.equip[SLOT_L] = EQ_SHIELD;
    gPl.carry = CARRY_NONE;
    /* the Drain Cap is in the pack from the start, on no button */
    gPl.items2 = ITEM2_HUBCAP;
    gPl.arrows = 0;
    journal_note_owned();
}

/* ------------------------------------------------------------- equip -- */
u16 player_equip_keys(int eq) {
    u16 k = 0;
    if (gPl.equip[SLOT_A] == eq)
        k |= KEY_A;
    if (gPl.equip[SLOT_B] == eq)
        k |= KEY_B;
    if (gPl.equip[SLOT_L] == eq)
        k |= KEY_L;
    if(eq==EQ_SWORD||eq==EQ_SHIELD) {
        int i;for(i=0;i<SLOT_COUNT;i++) {
            int held=gPl.equip[i];
            if(held>=EQ_COUNT && (eq==EQ_SWORD?legacy_equip_sword(held):legacy_equip_shield(held)))
                k|=i==SLOT_A?KEY_A:i==SLOT_B?KEY_B:KEY_L;
        }
    }
    return k;
}

bool8 player_has_item(int eq) {
    if(eq>=EQ_COUNT) return legacy_equip_owned(eq);
    switch (eq) {
        case EQ_SWORD: return (gPl.items & ITEM_SWORD) != 0;
        case EQ_BOMBS: return (gPl.items & ITEM_BOMBS) != 0;
        case EQ_LAMP: return (gPl.items & ITEM_LAMP) != 0;
        case EQ_CLOAK: return (gPl.items & ITEM_CLOAK) != 0;
        case EQ_SHIELD: return (gPl.items & ITEM_SHIELD) != 0;
        case EQ_BOW: return (gPl.items2 & ITEM2_BOW) != 0;
        case EQ_HUBCAP: return (gPl.items2 & ITEM2_HUBCAP) != 0;
        default: return FALSE;
    }
}

/* put eq on a button; an item sits on one button only */
void player_equip_set(int slot, int eq) {
    int i;
    if (eq != EQ_NONE && !player_has_item(eq))
        return;
    if (eq != EQ_NONE)
        for (i = 0; i < SLOT_COUNT; i++)
            if (gPl.equip[i] == eq)
                gPl.equip[i] = EQ_NONE;
    gPl.equip[slot] = eq;
}

/* a new item goes to the first free of B and L */
void player_auto_equip(int eq) {
    int i;
    for (i = 0; i < SLOT_COUNT; i++)
        if (gPl.equip[i] == eq)
            return;
    for (i = SLOT_B; i < SLOT_COUNT; i++)
        if (gPl.equip[i] == EQ_NONE) {
            gPl.equip[i] = eq;
            return;
        }
}

void player_init(int px, int py, int facing) {
    sCarryEnemy=0;
    Actor* a = &gActors[0];
    memset(a, 0, sizeof(*a));
    gPlayer = a;
    a->kind = AK_PLAYER;
    a->hitbox = HB_HERO;
    a->prio = 2;
    a->x = px << 16;
    a->y = py << 16;
    a->facing = facing;
    a->dir = facing_to_dir(facing);
    a->w = sheets[SHEET_HERO].w; /* Native body canvas; weapons are separate. */
    a->h = sheets[SHEET_HERO].h;
    a->pal = PAL_OBJ_HERO;
    a->sheet = SHEET_HERO;
    a->tile = HERO_TILE;
    a->state = PS_NORMAL;
    gPl.safe_x = px;
    gPl.safe_y = py;
    sLastFrame = 0xFF;
    sLastActionFrame = 0xFFFF;
    sActionTile = sprite_alloc(16);
    sShadowTile = sprite_load_sheet(SHEET_BLOOMSHADOW);
#if BART_FOREST_VARIANT >= 11
    sCanopyTile=gGame.area==AREA_FOREST ? sprite_alloc(16) : 0;
    sCanopyReady=0;
    memset((void*)gForestV3Visibility,0,sizeof(gForestV3Visibility));
    gForestV3Visibility[2]=sCanopyTile;
#endif
    sUseItem = sUseTimer = sUseLength = 0;
    sWalkTimer = 0;
    sQueuedRollDir = DIR_NONE;
    gPl.queued_attack = 0;
    gPl.sword_active = gPl.lamp_timer = gPl.shield_up = 0;
    /* The blade stays resident; one shield view streams into its original
       reservation so both designs cost no extra live OBJ allocation. */
    dma3_copy32(sheets[SHEET_SWORD].tiles, OBJ_TILE(SWORD_TILE), sheets[SHEET_SWORD].tile_count * 32);
    sLastShieldFrame=0xFF;
}

void player_shield_upgrade(void) {
    gPl.items2 |= ITEM2_SHIELD_UPGRADE;
    journal_note_owned();
}

int player_shield_icon(void) {
    return (gPl.items2&ITEM2_SHIELD_UPGRADE)?F_ICON32_SHIELD_UPGRADED:F_ICON32_SHIELD;
}

static int shield_source_frame(int view) {
    return view+((gPl.items2&ITEM2_SHIELD_UPGRADE)?F_SHIELD_UPGRADED_FRONT:F_SHIELD_FRONT);
}

int player_shield_frame(int view) {
    int source=shield_source_frame(view);
    if (sLastShieldFrame!=source) {
        const SpriteSheet* sh=&sheets[SHEET_SHIELD];
        sLastShieldFrame=source;
        vram_queue(sh->tiles+source*sh->frame_tiles*16,OBJ_TILE(SHIELD_TILE),sh->frame_tiles*32);
    }
    return 0;
}

int player_shield_palette(int view) {
    return shield_frame_pal[shield_source_frame(view)];
}

void player_set_pos(int px, int py) {
    gPlayer->x = px << 16;
    gPlayer->y = py << 16;
    gPl.safe_x = px;
    gPl.safe_y = py;
}

void player_face(int facing) {
    gPlayer->facing = facing;
    gPlayer->dir = facing_to_dir(facing);
}

void player_external_walk_tick(int speed,int direction) {
    gPlayer->speed=speed;
    if(speed>0){gPlayer->dir=direction;gPlayer->facing=facing_from_dir(direction,gPlayer->facing);sWalkTimer++;}
    else sWalkTimer=0;
}

bool8 player_is_vulnerable(void) {
    Actor* a = gPlayer;
    if(legacy_player_submerged())return FALSE;
    if (a->iframes)
        return FALSE;
    if (a->state == PS_ROLL && a->timer <= ROLL_RECOVERY_AGE)
        return FALSE;
    if (a->state == PS_HURT || a->state == PS_FALL || a->state == PS_DEAD || a->state == PS_ITEMGET || a->state == PS_SWALLOWED)
        return FALSE;
    return TRUE;
}

bool8 player_hurt(int damage, int from_dir) {
    Actor* a = gPlayer;
    if (!player_is_vulnerable())
        return FALSE;
    /* the shield: a blow from the front, while it is held, is turned.
       from_dir is the way the blow pushes, so the front is the facing
       turned round. */
    if (gPl.shield_up) {
        int front = (facing_to_dir(a->facing) + 16) & 31;
        int d = (from_dir - front) & 31;
        if (d <= 5 || d >= 27) {
            int px = PX(a->x), py = PX(a->y) - 12;
            switch (a->facing) {
                case FACE_N: py -= 10; break;
                case FACE_S: py += 8; break;
                case FACE_E: px += 10; break;
                default: px -= 10; break;
            }
            fx_spawn(FX_CLANG, px, py);
            sfx_play(SFX_BUMP);
            a->kb_dir = from_dir;
            a->kb_speed = Q8(0.75);
            a->kb_timer = 6;
            return FALSE;
        }
    }
    damage=legacy_player_incoming_damage(handoff_incoming_damage(damage));
    if(damage<=0)return FALSE;
    gPl.hp -= damage;
    legacy_player_on_hurt();
    if(sCarryEnemy){legacy_enemy_throw(&gActors[sCarryEnemy],from_dir,16);sCarryEnemy=0;}
    if (gPl.hp < 0)
        gPl.hp = 0;
    gPl.carry = CARRY_NONE;
    bool8 wall_fall = FALSE;
#if BART_CREAM_VARIANT == 12
    wall_fall = cream_runtime_wall_hit();
#endif
    /* A hurt roll-bounce has an ordinary airborne recovery, not a cape.
       Actual jumps retain their cape/ledge/drop-in landing behaviour. */
    if (wall_fall)
        a->sub = WALL_FALL_SUB;
    else if (a->z > 0 && a->state != PS_JUMP)
        a->sub = 3;
    a->state = PS_HURT;
    a->timer = HURT_FRAMES;
    a->kb_dir = from_dir;
    a->kb_speed = wall_fall ? 0 : handoff_player_knockback(Q8(1.5));
    a->iframes = 30;
    gPl.sword_active = 0;
    gPl.queued_attack = 0;
    sQueuedRollDir = DIR_NONE;
    gPl.lamp_timer = 0;
    sfx_play(SFX_HURT);
    if (gPl.hp == 0) {
        a->state = PS_DEAD;
        a->timer = 0;
        gPl.dead_timer = 0;
    }
    return TRUE;
}

void player_heart_piece(void) {
    journal_note_item(JI_HEART_PIECE);
    gPl.hearts_pieces++;
    if (gPl.hearts_pieces >= 4) {
        gPl.hearts_pieces = 0;
        gPl.hp_max += 8;
        gPl.hp = gPl.hp_max;
    }
}

void player_heal(int amount) {
    gPl.hp += amount;
    if (gPl.hp > gPl.hp_max)
        gPl.hp = gPl.hp_max;
}

void player_item_get(int item_bit, int sprite_frame) {
    Actor* a = gPlayer;
    gPl.items |= item_bit;
    journal_note_icon(sprite_frame);
    journal_note_owned();
    gPl.got_item = sprite_frame;
    gPl.got_timer = 0;
    a->state = PS_ITEMGET;
    a->timer = 0;
    a->facing = FACE_S;
    if (item_bit == ITEM_BOMBS)
        player_auto_equip(EQ_BOMBS);
    if (item_bit == ITEM_LAMP)
        player_auto_equip(EQ_LAMP);
    if (item_bit == ITEM_CLOAK)
        player_auto_equip(EQ_CLOAK);
    sfx_play(SFX_ITEM);
}

/* The chosen facing and pose own both the blade drawing and contact. */
static int sword_step(int age) {
#if BLOOM_SWING_STUDY
    return bloom_swing_age_phase[CLAMP(age,0,ATTACK_FRAMES-1)];
#else
    return age<2 ? 0 : age<5 ? 1 : age<9 ? 2 : age<13 ? 3 : 4;
#endif
}

static int sword_pose(const Actor* actor) {
#if BLOOM_SWING_STUDY
    return actor->facing * BLOOM_SWING_PHASES + sword_step(actor->timer);
#else
    return actor->facing * 5 + sword_step(actor->timer);
#endif
}

bool8 player_sword_box(int* x0, int* y0, int* x1, int* y1) {
    if (!gPl.sword_active)
        return FALSE;
    int pose = sword_pose(gPlayer);
#if BLOOM_SWING_STUDY
    const s8* bounds = &bloom_swing_hit[pose * 4];
#else
    const s8* bounds = &bloom_sword_hit[pose * 4];
#endif
    int x = PX(gPlayer->x), y = PX(gPlayer->y) - PX(gPlayer->z);
    *x0 = x + bounds[0] - 1;
    *y0 = y + bounds[1] - 1;
    *x1 = x + bounds[2] + 1;
    *y1 = y + bounds[3] + 1;
    return TRUE;
}

static bool8 sword_overlaps(const Actor* source, int x0, int y0, int x1, int y1) {
    int pose = sword_pose(source);
#if BLOOM_SWING_STUDY
    const s8* origin = &bloom_swing_origin[pose * 2];
    const u32* rows = bloom_swing_masks[pose];
#else
    const s8* origin = &bloom_sword_origin[source->facing * 2];
    const u32* rows = bloom_sword_masks[pose];
#endif
    int x = PX(source->x) + origin[0];
    int y = PX(source->y) - PX(source->z) + origin[1];
    int left = MAX(0, x0 - x), right = MIN(31, x1 - x);
    int top = MAX(0, y0 - y), bottom = MIN(31, y1 - y);
    if (left > right || top > bottom)
        return FALSE;

    u32 columns = (~0u << left) & (~0u >> (31 - right));
    for (int row = top; row <= bottom; row++)
        if (rows[row] & columns)
            return TRUE;
    return FALSE;
}

bool8 player_sword_hits_box(int x0, int y0, int x1, int y1) {
    return player_sword_hits_box_from(gPlayer, x0, y0, x1, y1);
}

bool8 player_sword_hits_box_from(const Actor* source, int x0, int y0, int x1, int y1) {
    return gPl.sword_active && sword_overlaps(source, x0, y0, x1, y1);
}

bool8 player_sword_hits_actor_from(const Actor* source, const Actor* target) {
    if (!gPl.sword_active || !actor_combat_near(source, target, COMBAT_SWORD_DEPTH))
        return FALSE;
    int x0, y0, x1, y1;
    actor_hurtbox(target, &x0, &y0, &x1, &y1);
    return sword_overlaps(source, x0, y0, x1, y1);
}

bool8 player_sword_hits_actor(const Actor* target) {
    return player_sword_hits_actor_from(gPlayer, target);
}

void player_item_pose(int item) {
    sUseItem = item;
    sUseLength = item == EQ_LAMP ? 20 : item == EQ_BOW ? 16 : 12;
    sUseTimer = sUseLength;
    sUseFacing = gPlayer->facing;
    gPl.shield_up = 0;
}

bool8 player_lamp_box(int* x0, int* y0, int* x1, int* y1) {
    if (!gPl.lamp_timer)
        return FALSE;
    Actor* a = gPlayer;
    int px = PX(a->x), py = PX(a->y) - 8;
    switch (a->facing) {
        case FACE_N: *x0 = px - 8; *x1 = px + 7; *y0 = py - 22; *y1 = py - 6; break;
        case FACE_S: *x0 = px - 8; *x1 = px + 7; *y0 = py + 4; *y1 = py + 20; break;
        case FACE_E: *x0 = px + 6; *x1 = px + 22; *y0 = py - 10; *y1 = py + 6; break;
        default: *x0 = px - 23; *x1 = px - 7; *y0 = py - 10; *y1 = py + 6; break;
    }
    return TRUE;
}

static int input_dir(void) {
    u16 k = gKeysHeld;
    int h = (k & KEY_RIGHT) ? 1 : (k & KEY_LEFT) ? -1 : 0;
    int v = (k & KEY_DOWN) ? 1 : (k & KEY_UP) ? -1 : 0;
    if (!h && !v)
        return DIR_NONE;
    if (h == 0)
        return v < 0 ? DIR_N : DIR_S;
    if (v == 0)
        return h > 0 ? DIR_E : DIR_W;
    if (v < 0)
        return h > 0 ? 4 : 28;
    return h > 0 ? 12 : 20;
}

/* Which way a dir leans for the sprite's facing, keeping the current
   facing when it is one of the two diagonal components (TMC keeps facing
   on diagonals when possible). */
static int facing_from_dir(int dir, int cur) {
    if ((dir & 7) == 0)
        return dir >> 3;
    /* diagonal: keep current if it is a component */
    int a = (dir - 4) >> 3, b = ((dir + 4) >> 3) & 3;
    if (cur == a || cur == b)
        return cur;
    return a & 3;
}

static void remember_safe_spot(void) {
    Actor* a = gPlayer;
    int px = PX(a->x), py = PX(a->y);
    u8 t = room_type_px(px, py - 4);
    if (t == TT_FLOOR || t == TT_SLOW || t == TT_DOOR_OPEN) {
        /* not next to a pit */
        if (room_type_px(px - 8, py - 4) != TT_PIT && room_type_px(px + 8, py - 4) != TT_PIT &&
            room_type_px(px, py - 12) != TT_PIT && room_type_px(px, py + 4) != TT_PIT &&
            room_type_px(px - 8, py - 4) != TT_WATER && room_type_px(px + 8, py - 4) != TT_WATER &&
            room_type_px(px, py - 12) != TT_WATER && room_type_px(px, py + 4) != TT_WATER) {
            if (++gPl.safe_timer >= 8) {
                gPl.safe_timer = 0;
                gPl.safe_x = px;
                gPl.safe_y = py;
            }
        }
    }
}

/* Ledge check: the tile the feet are walking into. Returns the ledge's
   drop direction if the player is pushing into it the right way. */
static int ledge_ahead(int dir) {
    Actor* a = gPlayer;
    if ((dir & 7) != 0)
        return -1;
    int px = PX(a->x), py = PX(a->y) - 4;
    int tx = px, ty = py;
    switch (dir) {
        case DIR_N: ty = py - 8; break;
        case DIR_S: ty = py + 8; break;
        case DIR_E: tx = px + 8; break;
        case DIR_W: tx = px - 8; break;
    }
    u8 t = room_type_px(tx, ty);
    if (t == TT_LEDGE_N && dir == DIR_N) return DIR_N;
    if (t == TT_LEDGE_S && dir == DIR_S) return DIR_S;
    if (t == TT_LEDGE_E && dir == DIR_E) return DIR_E;
    if (t == TT_LEDGE_W && dir == DIR_W) return DIR_W;
    return -1;
}

static void start_jump(int dir, int forward_speed, s32 zvel) {
    Actor* a = gPlayer;
    int support = legacy_enemy_platform_height(PX(a->x),PX(a->y));
    a->state = PS_JUMP;
    a->dir = dir;
    a->facing = dir_to_facing(dir);
    a->speed = forward_speed;
    a->zvel = zvel;
    /* Take off from the surface under the feet, including an exposed back.
       A raised platform must not drop Bloom to floor0 before his jump. */
    a->z = Q16(0.5) + (support < 0 ? 0 : Q16(support));
    a->timer = 0;
    gPl.sword_active = 0;
}

/* into water (water TRUE) or a hole: the hero is drawn into the tile's
   middle and goes under there */
static void start_fall(bool8 water, int tx, int ty) {
    Actor* a = gPlayer;
    gPl.carry = CARRY_NONE;
    gPl.shield_up = 0;
    a->state = PS_FALL;
    a->sub = water ? 1 : 0;
    a->timer = FALL_FRAMES;
    a->x = (tx * 16 + 8) << 16;
    a->y = (ty * 16 + 13) << 16;
    gPl.sword_active = 0;
    gPl.queued_attack = 0;
    sQueuedRollDir = DIR_NONE;
    sfx_play(SFX_FALL);
}

static void check_floor(void) {
    Actor* a = gPlayer;
    if (a->z > 0)
        return;
    /* the feet point: the moment it crosses into water or a hole, in */
    int px = PX(a->x), py = PX(a->y) - 4;
    if(handoff_mobility_handles_floor(px,py)||handoff_objects_support(px,py))return;
    u8 t = room_type_px(px, py);
    if(legacy_player_handles_floor(t)) return;
    if (t == TT_PIT || t == TT_WATER) {
        start_fall(t == TT_WATER, px >> 4, py >> 4);
        return;
    }
    if (t == TT_HURT && (gFrame & 31) == 0)
        player_hurt(2, (a->dir + 16) & 31);
    remember_safe_spot();
}

/* --------------------------------------------------------- lifting -- */
#define LIFT_FRAMES 12

/* the tile one step ahead of the feet, where a bush or a stone would be */
static void facing_tile(int* tx, int* ty) {
    Actor* a = gPlayer;
    int px = PX(a->x), py = PX(a->y) - 4;
    switch (a->facing) {
        case FACE_N: py -= 11; break;
        case FACE_S: py += 11; break;
        case FACE_E: px += 11; break;
        default: px -= 11; break;
    }
    *tx = px >> 4;
    *ty = py >> 4;
}

/* R in front of a bush, a pot or a stone: lift it. Boulders want the
   gauntlet. Returns TRUE when R was spent. */
static bool8 try_lift(void) {
    Actor* a = gPlayer;
    int tx, ty;
    facing_tile(&tx, &ty);
    u8 t = room_type(tx, ty);
    if (t == TT_LIFT1 || (t == TT_LIFT2 && (gPl.items & ITEM_GAUNTLET))) {
        gPl.carry = room_lift(tx, ty);
        a->state = PS_LIFT;
        a->timer = 0;
        a->speed = 0;
        gPl.sword_active = 0;
        sfx_play(SFX_PICKUP);
        return TRUE;
    }
    if (t == TT_LIFT2) {
        sfx_play(SFX_BUMP);
        return TRUE;
    }
    {
        int i;for(i=1;i<ACTOR_MAX;i++) {
            Actor* e=&gActors[i];
            if(legacy_enemy_liftable(e)&&ABS(PX(e->x)-(tx*16+8))<18&&ABS(PX(e->y)-(ty*16+12))<18&&legacy_enemy_lift(e)) {
                sCarryEnemy=i;gPl.carry=CARRY_NONE;a->state=PS_LIFT;a->timer=0;a->speed=0;gPl.sword_active=0;sfx_play(SFX_PICKUP);return TRUE;
            }
        }
    }
    return FALSE;
}

static void throw_carried(void) {
    Actor* a = gPlayer;
    if(sCarryEnemy){legacy_enemy_throw(&gActors[sCarryEnemy],facing_to_dir(a->facing),32);sCarryEnemy=0;}
    else thrown_spawn(gPl.carry, PX(a->x), PX(a->y), a->facing);
    gPl.carry = CARRY_NONE;
    a->state = PS_NORMAL;
    a->timer = 0;
    player_item_pose(EQ_NONE);
    sfx_play(SFX_ROLL);
}

static void state_lift(void) {
    Actor* a = gPlayer;
    if (++a->timer >= LIFT_FRAMES) {
        a->state = PS_CARRY;
        a->timer = 0;
    }
}

static inline void start_sword_attack(int state, int dir) {
    Actor* a = gPlayer;
    gPl.queued_attack = 0;
    sQueuedRollDir = DIR_NONE;
    a->state = state;
    a->timer = 0;
    gPl.sword_phase = 0;
    gPl.sword_active = 0;
    gPl.shield_up = 0;
    sUseTimer = 0;
    a->speed = 0;
    if (dir != DIR_NONE)
        a->facing = facing_from_dir(dir, a->facing);
#if !BLOOM_SWING_STUDY
    sfx_play(SFX_SWORD);
#endif
}

#if BART_CREAM_VARIANT == 12
bool8 player_try_wall_attack(int dir) {
    u16 sword = player_equip_keys(EQ_SWORD);
    if (!sword || (!(gKeysDown & sword) && !gPl.queued_attack) || legacy_player_status(LPS_SILENCE)) {
        gPl.queued_attack = 0;
        return FALSE;
    }
    start_sword_attack(PS_WALL_ATTACK, dir);
    return TRUE;
}
#endif

static void state_normal(void) {
    Actor* a = gPlayer;
    int dir = input_dir();
    int roll_dir = sQueuedRollDir;
    sQueuedRollDir = DIR_NONE;

    /* attack, with whichever button holds the sword */
    u16 sword = player_equip_keys(EQ_SWORD);
    if ((gKeysDown & sword) || (gPl.queued_attack && sword && !legacy_player_status(LPS_SILENCE))) {
        start_sword_attack(PS_ATTACK, dir);
        return;
    }
    gPl.queued_attack = 0;
    /* R: lift what stands ahead, else roll when moving */
    if (gKeysDown & KEY_R) {
        if (try_lift())
            return;
        roll_dir = dir;
    }
    if (roll_dir != DIR_NONE) {
        a->state = PS_ROLL;
        a->timer = 0;
        sUseTimer = 0;
        gPl.shield_up = 0;
        gPl.push_timer = 0;
        player_face(facing_from_dir(roll_dir, a->facing));
        sfx_play(SFX_ROLL);
        return;
    }
    /* the shield: held up while its button is held, the hero slows and
       keeps facing the way the shield points */
    gPl.shield_up = ((gKeysHeld & player_equip_keys(EQ_SHIELD)) && !gPl.carry && !sUseTimer) ? 1 : 0;
    if (dir == DIR_NONE) {
        a->speed = 0;
        gPl.push_timer = 0;
        sWalkTimer = 0;
    } else {
        if (!gPl.shield_up)
            a->facing = facing_from_dir(dir, a->facing);
        a->dir = dir;
        int ledge = ledge_ahead(dir);
        if (ledge >= 0) {
            if (++gPl.push_timer > 5) {
                gPl.push_timer = 0;
                start_jump(ledge, Q8(1.0), Q16(1.625));
                a->sub = 1; /* a ledge drop passes the ledge tile itself */
                sfx_play(SFX_JUMP);
                return;
            }
        } else {
            gPl.push_timer = 0;
        }
        a->speed = legacy_player_walk_speed(handoff_walk_speed(gPl.shield_up ? GUARD_SPEED : WALK_SPEED));
        actor_move(a, a->speed, dir);
        sWalkTimer++;
    }
    check_floor();
}

static void state_roll(void) {
    Actor* a = gPlayer;
    gPl.shield_up = 0;
    int t = a->timer;
    int speed;
    if (t == 0)
        speed = Q8(3.0);
    else if (t < 16)
        speed = Q8(2.0);
    else
        speed = Q8(2.0) + Q8(0.125) * (t - 15);
    a->speed = speed;
    actor_move(a, speed, a->dir);
    if (a->coll) {
        /* bounce off the wall: TMC's bounce, briefly */
        a->state = PS_NORMAL;
        a->timer = 0;
        a->kb_dir = (a->dir + 16) & 31;
        a->kb_speed = Q8(1.0);
        a->kb_timer = 6;
        a->zvel = Q16(1.0);
        a->z = Q16(0.5);
        sfx_play(SFX_BUMP);
        return;
    }
    if (gKeysDown & player_equip_keys(EQ_SWORD)) {
        /* The reference opens the trained sword action briefly mid-roll and
           again in recovery; ordinary swings can be buffered in the tail. */
        bool8 recovery = t >= ROLL_RECOVERY_AGE;
        bool8 can_thrust = ((t >= 4 && t < 7) || recovery) && t < ROLL_FRAMES - 1;
        if ((!can_thrust || !legacy_player_try_roll_sword()) && recovery)
            gPl.queued_attack = 1;
    }
    if (++a->timer >= ROLL_FRAMES) {
        a->state = PS_NORMAL;
        a->timer = 0;
    }
    check_floor();
}

/* walking with the load over the head; R throws it */
static void state_carry(void) {
    Actor* a = gPlayer;
    int dir = input_dir();
    if (gKeysDown & KEY_R) {
        throw_carried();
        return;
    }
    /* a sword swing drops the load at the feet, where it breaks, and
       the swing follows */
    if (gKeysDown & player_equip_keys(EQ_SWORD)) {
        if(sCarryEnemy){legacy_enemy_throw(&gActors[sCarryEnemy],facing_to_dir(a->facing),8);sCarryEnemy=0;a->state=PS_NORMAL;gPl.queued_attack=1;return;}
        Actor* t = thrown_spawn(gPl.carry, PX(a->x), PX(a->y), a->facing);
        if (t) {
            t->speed = 0;
            t->z = Q16(20);
            t->zvel = 0;
        }
        gPl.carry = CARRY_NONE;
        a->state = PS_NORMAL;
        a->timer = 0;
        gPl.queued_attack = 1;
        return;
    }
    if (dir == DIR_NONE) {
        a->speed = 0;
        sWalkTimer = 0;
    } else {
        a->facing = facing_from_dir(dir, a->facing);
        a->dir = dir;
        a->speed = legacy_player_walk_speed(handoff_walk_speed(WALK_SPEED));
        actor_move(a, a->speed, dir);
        sWalkTimer++;
    }
    check_floor();
}

static void state_attack(void) {
    Actor* a = gPlayer;
    int t = ++a->timer;
#if BLOOM_SWING_STUDY
    gPl.sword_phase = sword_step(t);
    gPl.sword_active = (t<ATTACK_FRAMES && bloom_swing_age_active[t]);
    if (t==BLOOM_SWING_ACTIVE_FIRST)
        sfx_play(SFX_SWORD); /* Audible swish belongs to the visible cut. */
#else
    gPl.sword_phase = t < 5 ? 0 : t < 9 ? 1 : 2;
    /* Two anticipation frames, eleven live frames, then recovery. The
       old input frame dealt an invisible hit before disabling again. */
    gPl.sword_active = (t >= 2 && t <= 12);
#endif
    /* Keep one intentional input during recovery. The live blade and the
       submitted poses remain committed to the present cut. */
    if (t >= ATTACK_RECOVERY_AGE) {
        if (gKeysDown & player_equip_keys(EQ_SWORD)) {
            gPl.queued_attack = 1;
            sQueuedRollDir = DIR_NONE;
        } else if (!is_wall_attack(a->state) && (gKeysDown & KEY_R)) {
            int dir = input_dir();
            if (dir != DIR_NONE) {
                sQueuedRollDir = dir;
                gPl.queued_attack = 0;
            }
        }
    }
    if (t >= ATTACK_FRAMES) {
        a->state = is_wall_attack(a->state) ? PS_CLIMB : PS_NORMAL;
        gPl.sword_active = 0;
        gPl.sword_phase = 0;
    }
}

static void state_hurt(void) {
    Actor* a = gPlayer;
    actor_move(a, a->kb_speed, a->kb_dir);
    if (--a->timer == 0) {
        a->state = a->z > 0 ? PS_JUMP : PS_NORMAL;
        if (a->state == PS_JUMP)
            a->timer = 4; /* continue the airborne pose, not a new takeoff */
        else if (a->sub == WALL_FALL_SUB)
            a->sub = 0;
    }
}

static void state_fall(void) {
    Actor* a = gPlayer;
    if (--a->timer == 0) {
        a->x = gPl.safe_x << 16;
        a->y = gPl.safe_y << 16;
        a->state = PS_NORMAL;
        a->iframes = 20;
        /* Apply defenses and spend a life-saving fairy on the safe tile.
           Do not run the ordinary impact knockback after a fall. */
        int damage = legacy_player_incoming_damage(handoff_incoming_damage(2));
        gPl.hp -= damage;
        if (gPl.hp <= 0) {
            gPl.hp = 0;
            a->state = PS_DEAD;
            a->timer = 0;
            gPl.dead_timer = 0;
        }
    }
}

static void state_jump(void) {
    Actor* a = gPlayer;
    a->z += a->zvel;
    a->zvel -= Q16(0.125);
    if (a->timer < 255)
        a->timer++;
    if (a->speed) {
        if (a->sub == 1)
            actor_move_free(a, a->speed, a->dir); /* ledge drop ignores walls */
        else
            actor_move(a, a->speed, a->dir);
    }
    int support = legacy_enemy_platform_height(PX(a->x),PX(a->y));
    s32 floor_z = support < 0 ? 0 : Q16(support);
    if (a->z <= floor_z && (support < 0 || a->zvel <= 0)) {
        if (a->sub == 2) {
            /* down from the drain's ceiling: a thump and a puff */
            fx_spawn(FX_PUFF, PX(a->x), PX(a->y) - 4);
            sfx_play(SFX_BUMP);
        }
        a->z = floor_z;
        a->zvel = 0;
        a->sub = 0;
        a->state = PS_NORMAL;
        a->speed = 0;
        check_floor();
    }
}

/* The Drain Cap's mouth has the hero: he flails, sinks, is gone; then
   the game takes him home (game_return_to_hub). */
static void state_swallowed(void) {
    Actor* a = gPlayer;
    a->speed = 0;
    if (a->timer < 255)
        a->timer++;
    if (a->timer == 30)
        a->flags |= AF_HIDDEN;
    if (a->timer == 44) {
        extern void game_return_to_hub(void);
        game_return_to_hub();
    }
}

void player_swallow(void) {
    Actor* a = gPlayer;
    if (a->state != PS_NORMAL)
        return;
    a->state = PS_SWALLOWED;
    a->timer = 0;
    a->speed = 0;
    a->facing = FACE_S;
    gPl.carry = CARRY_NONE;
    gPl.shield_up = 0;
    gPl.sword_active = 0;
    fx_spawn(FX_MOUTH, PX(a->x), PX(a->y));
    sfx_play(SFX_FALL);
}

void player_drop_in(void) {
    Actor* a = gPlayer;
    a->flags &= ~AF_HIDDEN;
    a->state = PS_JUMP;
    a->sub = 2;
    a->speed = 0;
    a->z = Q16(96);
    a->zvel = 0;
    a->timer = 0;
    a->facing = FACE_S;
}

/* the bow: an arrow from the chest, the way the hero faces */
bool8 player_shoot(void) {
    Actor* a = gPlayer;
    if (gPl.arrows == 0)
        return FALSE;
    /* The first rendered nock meets the authored hand after this update's
       3px movement and the arrow's 6px visual height. Source nocks are
       N(8,12), E(3,8), S(8,3), with west mirrored from east. */
    static const s8 origin[4][2]={{5,-4},{9,2},{3,7},{-9,2}};
    int px = PX(a->x)+origin[a->facing][0];
    int py = PX(a->y)+origin[a->facing][1];
    if (!proj_spawn(PJ_ARROW, px, py, facing_to_dir(a->facing), Q8(3.0), handoff_outgoing_damage(2), TRUE))
        return FALSE;
    gPl.arrows--;
    sfx_play(SFX_SPIT);
    return TRUE;
}

static void state_itemget(void) {
    Actor* a = gPlayer;
    if (++gPl.got_timer > 70 && (gKeysDown & (KEY_A | KEY_B | KEY_START))) {
        a->state = PS_NORMAL;
        gPl.got_item = 0;
    }
    if (gPl.got_timer > 180) {
        a->state = PS_NORMAL;
        gPl.got_item = 0;
    }
}

static void state_dead(void) {
    Actor* a = gPlayer;
#if BART_CREAM_VARIANT == 12
    if (a->sub == WALL_FALL_SUB && a->z > 0) {
        actor_gravity(a);
        return;
    }
#endif
    if (gPl.dead_timer < 255)
        gPl.dead_timer++;
    a->z = 0;
}

void player_update(void) {
    Actor* a = gPlayer;
    bool8 landed = FALSE;
    bool8 supported = FALSE;
    int support = legacy_enemy_platform_height(PX(a->x),PX(a->y));
    s32 floor_z = support < 0 ? 0 : Q16(support);
    /* A real raised surface owns standing height before collision derives
       the sword box. Jumps use the same surface as their landing plane.
       Outside the exposed back, support==-1 preserves ordinary floor0. */
    if (support >= 0 && a->state != PS_JUMP && a->state != PS_FALL &&
        a->state != PS_DEAD && a->state != PS_SWALLOWED &&
        a->z <= floor_z && a->zvel <= 0) {
        a->z = floor_z;
        a->zvel = 0;
        supported = TRUE;
    }
    if (sUseTimer)
        sUseTimer--;
    if (gPl.item_cooldown)
        gPl.item_cooldown--;
    if (a->iframes)
        a->iframes--;
    /* Hurt and wall-bounce recovery must not freeze an existing flight.
       JUMP advances its own arc; all other live airborne poses keep the
       same gravity even after the short knockback timer has expired. */
    if (!supported && a->state != PS_JUMP && a->state != PS_FALL && a->state != PS_DEAD &&
        a->state != PS_SWALLOWED && (a->z > 0 || a->zvel > 0)) {
        a->z += a->zvel;
        a->zvel -= Q16(0.125);
        if (a->z <= floor_z && (support < 0 || a->zvel <= 0)) {
            a->z = floor_z;
            a->zvel = 0;
            landed = TRUE;
        }
    }
    /* a small residual knockback (bounces) applies in NORMAL too */
    if (a->kb_timer && a->state == PS_NORMAL) {
        actor_move(a, a->kb_speed, a->kb_dir);
        a->kb_timer--;
    }
    switch (a->state) {
        case PS_NORMAL: state_normal(); break;
        case PS_ROLL: state_roll(); break;
#if BART_CREAM_VARIANT == 12
        case PS_WALL_ATTACK:
#endif
        case PS_ATTACK: state_attack(); break;
        case PS_HURT: state_hurt(); break;
        case PS_FALL: state_fall(); break;
        case PS_JUMP: state_jump(); break;
        case PS_ITEMGET: state_itemget(); break;
        case PS_DEAD: state_dead(); break;
        case PS_LIFT: state_lift(); break;
        case PS_CARRY: state_carry(); break;
        case PS_SWALLOWED: state_swallowed(); break;
        default: break;
    }
    if (landed && a->state != PS_FALL && a->state != PS_DEAD && a->state != PS_SWALLOWED)
        check_floor();
    if (gPl.lamp_timer)
        gPl.lamp_timer--;
    if (a->state != PS_NORMAL || a->facing != sUseFacing)
        sUseTimer = 0;
}

/* The Petal Cloak commits to its launch direction. A clear cardinal jump
   travels 42.5px over 34 movement updates with an initial z velocity of 2. */
void player_cloak_jump(void) {
    Actor* a = gPlayer;
    if (a->state != PS_NORMAL)
        return;
    int dir = input_dir();
    if (dir == DIR_NONE)
        dir = facing_to_dir(a->facing);
    start_jump(dir, Q8(1.25), Q16(2.0));
    a->sub = 0;
    sfx_play(SFX_JUMP);
}

void player_ledge_jump_sub(void) {
    gPlayer->sub = 1;
}

/* ------------------------------------------------------------- drawing -- */
static const u8 sIdleFrame[4] = { F_HERO_IDLE_N, F_HERO_IDLE_E, F_HERO_IDLE_S, F_HERO_IDLE_E };
static const u8 sWalk1Frame[4] = { F_HERO_WALK_N1, F_HERO_WALK_E1, F_HERO_WALK_S1, F_HERO_WALK_E1 };
static const u8 sWalk2Frame[4] = { F_HERO_WALK_N2, F_HERO_WALK_E2, F_HERO_WALK_S2, F_HERO_WALK_E2 };
#if !BLOOM_SWING_STUDY
static const u8 sAtkFrame[3][4] = {
    { F_HERO_ATK_N1, F_HERO_ATK_E1, F_HERO_ATK_S1, F_HERO_ATK_E1 }, /* the wind-up */
    { F_HERO_ATK_N, F_HERO_ATK_E, F_HERO_ATK_S, F_HERO_ATK_E },     /* the blow */
    { F_HERO_ATK_N3, F_HERO_ATK_E3, F_HERO_ATK_S3, F_HERO_ATK_E3 }, /* the follow-through */
};
#endif
static const u8 sHurtFrame[4] = { F_HERO_HURT_N, F_HERO_HURT_E, F_HERO_HURT_S, F_HERO_HURT_E };
static const u8 sGuardFrame[4] = { F_HERO_GUARD_N, F_HERO_GUARD_E, F_HERO_GUARD_S, F_HERO_GUARD_E };
static const u8 sGuardStep[2][4] = {
    { F_HERO_GUARD_N1, F_HERO_GUARD_E1, F_HERO_GUARD_S1, F_HERO_GUARD_E1 },
    { F_HERO_GUARD_N2, F_HERO_GUARD_E2, F_HERO_GUARD_S2, F_HERO_GUARD_E2 },
};
static const u8 sLiftFrame[3][4] = {
    { F_HERO_LIFT_N0, F_HERO_LIFT_E0, F_HERO_LIFT_S0, F_HERO_LIFT_E0 },
    { F_HERO_LIFT_N1, F_HERO_LIFT_E1, F_HERO_LIFT_S1, F_HERO_LIFT_E1 },
    { F_HERO_LIFT_N2, F_HERO_LIFT_E2, F_HERO_LIFT_S2, F_HERO_LIFT_E2 },
};
static const u8 sUseFrame[3][4] = {
    { F_HERO_USE_N1, F_HERO_USE_E1, F_HERO_USE_S1, F_HERO_USE_E1 },
    { F_HERO_USE_N2, F_HERO_USE_E2, F_HERO_USE_S2, F_HERO_USE_E2 },
    { F_HERO_USE_N3, F_HERO_USE_E3, F_HERO_USE_S3, F_HERO_USE_E3 },
};
static const u8 sBowFrame[3][4] = {
    { F_HERO_BOW_N0, F_HERO_BOW_E0, F_HERO_BOW_S0, F_HERO_BOW_E0 },
    { F_HERO_BOW_N1, F_HERO_BOW_E1, F_HERO_BOW_S1, F_HERO_BOW_E1 },
    { F_HERO_BOW_N2, F_HERO_BOW_E2, F_HERO_BOW_S2, F_HERO_BOW_E2 },
};
static const u8 sCapeFrame[3][4] = {
    { F_HERO_CAPE_N1, F_HERO_CAPE_E1, F_HERO_CAPE_S1, F_HERO_CAPE_E1 },
    { F_HERO_CAPE_N2, F_HERO_CAPE_E2, F_HERO_CAPE_S2, F_HERO_CAPE_E2 },
    { F_HERO_CAPE_N3, F_HERO_CAPE_E3, F_HERO_CAPE_S3, F_HERO_CAPE_E3 },
};
/* the load over the head: arms up, standing and the two walking steps */
static const u8 sCarryFrame[3][4] = {
    { F_HERO_CARRY_N, F_HERO_CARRY_E, F_HERO_CARRY_S, F_HERO_CARRY_E },
    { F_HERO_CARRY_N1, F_HERO_CARRY_E1, F_HERO_CARRY_S1, F_HERO_CARRY_E1 },
    { F_HERO_CARRY_N2, F_HERO_CARRY_E2, F_HERO_CARRY_S2, F_HERO_CARRY_E2 },
};

/* Lift from the actual object's tile to the raised hands. The final
   top-left (-8,-40) matches a thrown 16px object's initial z=24 exactly,
   so releasing it does not teleport the artwork away from the hands. */
static void draw_load(Actor* a) {
    if (a->flags & AF_HIDDEN || (a->iframes && (gFrame & 2)))
        return;
    int t = (a->state == PS_LIFT) ? a->timer : LIFT_FRAMES;
    int tx, ty;
    facing_tile(&tx, &ty);
    int gx = tx * 16, gy = ty * 16;
    int cx = PX(a->x) - 8, cy = PX(a->y) - 40;
    int ease = t * (2 * LIFT_FRAMES - t);
    int sx = gx + ((cx - gx) * ease) / (LIFT_FRAMES * LIFT_FRAMES) - gCamX;
    int sy = gy + ((cy - gy) * ease) / (LIFT_FRAMES * LIFT_FRAMES) - PX(a->z) - gCamY;
    draw_sprite(sx, sy, SHEET_LIFT, lift_sheet_tile(), gPl.carry - 1, 0, a->prio, lift_frame_pal[gPl.carry - 1]);
}

static int use_step(void) {
    int age = sUseLength - sUseTimer;
    return age < 4 ? 0 : age < sUseLength - 4 ? 1 : 2;
}

static int cape_step(Actor* a) {
    return a->timer < 4 ? 0 : a->zvel < 0 && a->z < Q16(6) ? 2 : 1;
}

static void action_frame(int frame, int sx, int sy, int flip, int prio) {
    if (!sActionTile)
        return;
    const SpriteSheet* sh = &sheets[SHEET_BLOOMFX];
    if (sLastActionFrame != frame) {
        sLastActionFrame = frame;
        vram_queue(sh->tiles + frame * sh->frame_tiles * 16, OBJ_TILE(sActionTile), sh->frame_tiles * 32);
    }
    draw_sprite(sx, sy, SHEET_BLOOMFX, sActionTile, 0, flip, prio, bloomfx_frame_pal[frame]);
}

/* Earlier OAM entries appear nearer to the viewer. North-facing held
   tools belong on the far side of the body; the back-worn cape belongs on
   the near side when Bloom faces north. The cutting sweep stays legible
   over the body and uses the gameplay reach rectangle as its anchor. */
static void draw_action(Actor* a, bool8 behind) {
    if (a->flags & AF_HIDDEN || (a->iframes && (gFrame & 2)))
        return;
    int f = a->facing;
    int sx = PX(a->x)-16-gCamX, sy = PX(a->y)-32-PX(a->z)-gCamY;
    if (a->state == PS_JUMP && a->sub == 0) {
        if (behind != (f != FACE_N))
            return;
        static const u8 cape[4] = { F_BLOOMFX_CAPE_N0, F_BLOOMFX_CAPE_E0, F_BLOOMFX_CAPE_S0, F_BLOOMFX_CAPE_E0 };
        action_frame(cape[f]+cape_step(a), sx, sy, f==FACE_W, a->prio);
        return;
    }
    if (a->state == PS_ATTACK || is_wall_attack(a->state)) {
        if (behind)
            return;
#if BLOOM_SWING_STUDY
        int step=sword_step(a->timer);
        const s8* origin=&bloom_swing_origin[(f*8+step)*2];
        action_frame(F_BLOOMFX_STUDY_N0+f*8+step,PX(a->x)+origin[0]-gCamX,
                     PX(a->y)+origin[1]-PX(a->z)-gCamY,0,a->prio);
#else
        static const u8 sword[4] = { F_BLOOMFX_SWORD_N0, F_BLOOMFX_SWORD_E0, F_BLOOMFX_SWORD_S0, F_BLOOMFX_SWORD_W0 };
        const s8* origin=&bloom_sword_origin[f*2];
        int step=sword_step(a->timer);
        action_frame(sword[f]+step,PX(a->x)+origin[0]-gCamX,
                     PX(a->y)+origin[1]-PX(a->z)-gCamY,0,a->prio);
#endif
    } else if (a->state == PS_NORMAL && sUseTimer) {
        if (behind != (f == FACE_N))
            return;
        int base = -1;
        if (sUseItem == EQ_BOW) {
            static const u8 bow[4] = { F_BLOOMFX_BOW_N0, F_BLOOMFX_BOW_E0, F_BLOOMFX_BOW_S0, F_BLOOMFX_BOW_E0 };
            base=bow[f];
        } else if (sUseItem == EQ_LAMP) {
            static const u8 lamp[4] = { F_BLOOMFX_LAMP_N0, F_BLOOMFX_LAMP_E0, F_BLOOMFX_LAMP_S0, F_BLOOMFX_LAMP_E0 };
            base=lamp[f];
        }
        if (base>=0)
            /* The bow stays pinned to its hand through release/recovery;
               only Bloom's pose changes. Its three source prop frames are
               identical, so retain one streamed frame for the whole use. */
            action_frame(base+(sUseItem==EQ_BOW ? 0 : use_step()), sx, sy, f==FACE_W, a->prio);
    } else if (a->state == PS_NORMAL && gPl.shield_up) {
        if (behind != (f == FACE_N))
            return;
        /* Source grip (8,8), or (7,8) when mirrored, meets the same
           authored hand as the guard body in all four directions. */
        static const s8 at[4][2] = { { -3,-25 }, { -1,-20 }, { -8,-16 }, { -15,-20 } };
        static const u8 frame[4] = { F_SHIELD_BACK, F_SHIELD_SIDE, F_SHIELD_FRONT, F_SHIELD_SIDE };
        draw_sprite(PX(a->x)+at[f][0]-gCamX, PX(a->y)+at[f][1]-PX(a->z)-gCamY,
                    SHEET_SHIELD, SHIELD_TILE, player_shield_frame(frame[f]), f==FACE_W, a->prio, player_shield_palette(frame[f]));
    }
}

static void draw_ground_shadow(Actor* a) {
    if (!sShadowTile || a->state == PS_FALL || a->state == PS_DEAD || a->state == PS_SWALLOWED ||
        is_wall_attack(a->state) ||
        (a->flags & (AF_HIDDEN | AF_NOSHADOW)))
        return;
    int px = PX(a->x), py = PX(a->y);
    /* This footprint stays on the ground even when the airborne body is
       raised above a prop. Crowns and solid foreground still occlude it. */
    int prio = room_type_px(px, py - 1) == TT_FRONT ? 1 : 2;
    prio = room_prop_priority(px, py, 0, 16, 8, prio);
    draw_sprite(px - 8 - gCamX, py - 5 - gCamY, SHEET_BLOOMSHADOW,
                sShadowTile, 0, 0, prio, PAL_OBJ_HERO);
}

void player_draw_clone(int px,int py) {
    Actor clone=*gPlayer;
    clone.x=Q16(px);clone.y=Q16(py);
    clone.prio=room_type_px(px,py-1)==TT_FRONT?1:2;
    clone.prio=room_prop_priority(px,py,PX(clone.z),18,24,clone.prio);
    /* Only the Four Sword/guard are duplicated; consumable tools still have
       one owner. Body and blade use the exact main-player phase/geometry. */
    if(clone.state==PS_ATTACK||gPl.shield_up)draw_action(&clone,FALSE);
    actor_draw(&clone);
    if(clone.state==PS_ATTACK||gPl.shield_up)draw_action(&clone,TRUE);
    draw_ground_shadow(&clone);
}

#if BART_FOREST_VARIANT >= 6
int player_recoil_priority(const Actor* a,int priority) {
#if BART_FOREST_VARIANT >= 11
    /* The new canopy's protected fragment replaces the whole-body depth pop. */
    (void)a;
    return priority;
#else
    /* A roll-wall recoil changes to normal before its small airborne bounce
       ends. Both body and held parts apply this after environment sorting;
       generic actors and the independently sorted ground shadow do not. */
    if(a==gPlayer && (priority==1 || priority==2) && a->state==PS_NORMAL && a->z>0 &&
       room_recoil_fringe_front(PX(a->x),PX(a->y)))return 1;
    return priority;
#endif
}
#endif

#if BART_FOREST_VARIANT >= 11
static int canopy_body_ink(const u8* pixels,int x,int y) {
    int at=((y/8)*4+x/8)*32+(y&7)*4+(x&7)/2;
    return (pixels[at]>>((x&1)*4))&15;
}

static bool8 canopy_coloured_ink(int pal,int ink) {
    if(!ink)return FALSE;
    u16 c=pal_obj[pal*16+ink];
    int r=c&31,g=(c>>5)&31,b=(c>>10)&31;
    return MAX(r,MAX(g,b))>=5 && r+g+b>=10;
}

static void canopy_body_metadata(int frame) {
    /* Native source analysis is done once by the asset builder, not while
       the action clock is running. The unchanged hero always uses its bank. */
    const u16* row=forest_v3_body_visibility[frame];
    int i;
    sCanopyCutoff=row[0];
    gForestV3Visibility[1]=frame;gForestV3Visibility[3]=row[0];
    for(i=0;i<4;i++)gForestV3Visibility[4+i]=row[1+i];
}

static void prepare_canopy_visibility(Actor* a,int frame) {
    const SpriteSheet* sh=&sheets[SHEET_HERO];
    int z=a->state==PS_FALL ? 0 : PX(a->z);
    if(!sCanopyTile || sh->w!=32 || sh->h!=32 || frame<0 || frame>=SHEET_HERO_FRAMES ||
#if BART_FOREST_VARIANT >= 31
       (a->prio!=2 && a->prio!=3) ||
#else
       a->prio!=2 ||
#endif
       (a->flags&AF_HIDDEN) || (a->iframes && (gFrame&2)) ||
#if BART_FOREST_VARIANT >= 31
       !(room_canopy_overlaps_body(PX(a->x),PX(a->y),z,32,32) ||
          (a->prio==3 && forest_trees_occludes_body(PX(a->x),PX(a->y),z,32,32,3))))return;
#else
       !room_canopy_overlaps_body(PX(a->x),PX(a->y),z,32,32))return;
#endif
    const u8* source=(const u8*)(sh->tiles+frame*sh->frame_tiles*16);
    canopy_body_metadata(frame);
    memset(sCanopyPixels,0,sizeof(sCanopyPixels));
    u32* target=(u32*)sCanopyPixels;
    const u32* packed=(const u32*)source;
    int x,y,opaque=0,coloured=0;
    u16 color_mask=0;
    for(x=1;x<16;x++)if(canopy_coloured_ink(a->pal,x))color_mask|=1u<<x;
    int left=PX(a->x)-16,top=PX(a->y)-32-z;
    for(y=sCanopyCutoff;y<32;y++) {
        u32 mask=room_canopy_opaque_row(left,top+y,a->prio);
        if(!mask)continue;
        if(a->hflip) {
            mask=((mask>>1)&0x55555555u)|((mask&0x55555555u)<<1);
            mask=((mask>>2)&0x33333333u)|((mask&0x33333333u)<<2);
            mask=((mask>>4)&0x0f0f0f0fu)|((mask&0x0f0f0f0fu)<<4);
            mask=((mask>>8)&0x00ff00ffu)|((mask&0x00ff00ffu)<<8);
            mask=(mask>>16)|(mask<<16);
        }
        for(x=0;x<4;x++) {
            int at=((y>>3)*4+x)*8+(y&7);
            u32 selected,pixels=(mask>>(x*8))&255;
            if(!pixels)continue;
            /* Spread eight mask bits to the low bit of eight nibbles, then
               replicate within each nibble. Hero pixels remain unchanged. */
            pixels=(pixels|(pixels<<12))&0x000f000fu;
            pixels=(pixels|(pixels<<6))&0x03030303u;
            pixels=(pixels|(pixels<<3))&0x11111111u;
            selected=packed[at]&(pixels*15);
            target[at]=selected;
            while(selected) {
                int ink=selected&15;
                opaque+=ink!=0;coloured+=(color_mask>>ink)&1;
                selected>>=4;
            }
        }
    }
    gForestV3Visibility[8]=opaque;gForestV3Visibility[9]=coloured;
    gForestV3Visibility[10]=a->prio;
    if(!opaque)return;
    vram_queue_visibility(source,OBJ_TILE(HERO_TILE),sCanopyPixels,OBJ_TILE(sCanopyTile));
    sCanopyReady=1;
}

static void draw_canopy_visibility(Actor* a) {
    if(!sCanopyReady)return;
    int z=a->state==PS_FALL ? 0 : PX(a->z);
    int left=PX(a->x)-16,top=PX(a->y)-32-z;
    int before=gOamCount;
    draw_sprite(left-gCamX,top-gCamY,SHEET_HERO,sCanopyTile,0,a->hflip,1,a->pal);
    gForestV3Visibility[0]=gOamCount!=before;
    gForestV3Visibility[11]=before;
}
#endif

void player_draw(void) {
    Actor* a = gPlayer;
    /* Tiny Bloom keeps the normal reach and hit clock. Reuse the exact
       attack layer in front of the small body, including wall attacks. */
    if(legacy_player_minish()) {
        if(a->state==PS_ATTACK || is_wall_attack(a->state))draw_action(a,FALSE);
    } else if(cream_runtime_draw_player())return;
    if(legacy_player_draw_override()) return;
    int frame;
    int f = a->facing;
#if BART_FOREST_VARIANT >= 11
    sCanopyReady=0;
    gForestV3Visibility[0]=gForestV3Visibility[8]=gForestV3Visibility[9]=0;
    gForestV3Visibility[10]=0;gForestV3Visibility[11]=0xFFFF;
#endif
    a->hflip = (f == FACE_W);
    /* in front of a counter the hero is drawn over the overlay that
       hides the shopkeeper's legs (art/sw_hall.py) */
    a->prio = (room_type_px(PX(a->x), PX(a->y) - 1) == TT_FRONT) ? 1 : 2;
    a->prio=room_prop_priority(PX(a->x),PX(a->y),PX(a->z),18,24,a->prio);
    a->prio=handoff_mobility_priority(a->prio);
#if BART_FOREST_VARIANT >= 6
    a->prio=player_recoil_priority(a,a->prio);
#endif
    switch (a->state) {
        case PS_ROLL: {
            int t = a->timer;
            /* duck, the ball tumbling (four turns, three frames each,
               twice round), a squash on landing, up */
            frame = t < 3 ? F_HERO_ROLL_1 : t < 18 ? F_HERO_ROLL_2 + ((t - 3) / 3) % 4 : t < 21 ? F_HERO_ROLL_6 : F_HERO_ROLL_7;
            a->hflip = (a->dir > 16);
            if (t < 3 || t >= 18) {
                if (f == FACE_N) {
                    frame = t < 3 ? F_HERO_ROLL_N1 : t < 21 ? F_HERO_ROLL_N6 : F_HERO_ROLL_N7;
                    a->hflip = 0;
                } else if (f == FACE_S) {
                    frame = t < 3 ? F_HERO_ROLL_S1 : t < 21 ? F_HERO_ROLL_S6 : F_HERO_ROLL_S7;
                    a->hflip = 0;
                }
            }
            break;
        }
#if BART_CREAM_VARIANT == 12
        case PS_WALL_ATTACK:
#endif
        case PS_ATTACK:
#if BLOOM_SWING_STUDY
            frame = F_HERO_STUDY_N0+f*8+sword_step(a->timer);
            a->hflip = 0; /* All four authored facings have their own grips. */
#else
            frame = sAtkFrame[gPl.sword_phase][f];
#endif
            break;
        case PS_HURT:
            frame = sHurtFrame[f];
            break;
        case PS_DEAD:
            frame = gPl.dead_timer < 12 ? F_HERO_DEAD_0 : gPl.dead_timer < 26 ? F_HERO_DEAD_1 : F_HERO_DEAD_2;
            a->hflip = 0;
            break;
        case PS_FALL: {
            int t = FALL_FRAMES - a->timer;
            if (a->sub)
                frame = t < 12 ? F_HERO_DROWN_1 : t < 24 ? F_HERO_DROWN_2 : F_HERO_DROWN_3;
            else
                frame = t < 8 ? F_HERO_FALL_1 : t < 16 ? F_HERO_FALL_2 : F_HERO_FALL_3;
            a->hflip = 0;
            break;
        }
        case PS_JUMP:
            frame = sCapeFrame[cape_step(a)][f];
            break;
        case PS_ITEMGET:
            frame = F_HERO_ITEMGET;
            break;
        case PS_LIFT:
            frame = sLiftFrame[a->timer < 4 ? 0 : a->timer < 8 ? 1 : 2][f];
            break;
        case PS_SWALLOWED:
            /* startled, then shrinking into the mouth like into a hole */
            frame = a->timer < 10 ? F_HERO_JUMP_S : a->timer < 20 ? F_HERO_FALL_2 : F_HERO_FALL_3;
            a->hflip = 0;
            break;
        case PS_CARRY: {
            int step = (a->speed && sWalkTimer) ? (sWalkTimer / WALK_STEP_TICKS) & 3 : 0;
            frame = sCarryFrame[step == 1 ? 1 : step == 3 ? 2 : 0][f];
            break;
        }
        default:
            if (a->state == PS_NORMAL && sUseTimer) {
                /* EQ_NONE's transient visual pose is the carried-object
                   throw. Keep the raised hands through release before
                   bringing them down through the normal recovery poses. */
                if (sUseItem == EQ_NONE && use_step() == 0)
                    frame = sCarryFrame[0][f];
                else
                    frame = sUseItem == EQ_BOW ? sBowFrame[use_step()][f] : sUseFrame[use_step()][f];
                break;
            }
            if (a->state == PS_NORMAL && gPl.shield_up) {
                /* Pace the guarded root steps to its slower movement. */
                int step = a->speed && sWalkTimer ? (sWalkTimer / GUARD_STEP_TICKS) & 3 : 0;
                frame = step == 1 ? sGuardStep[0][f] : step == 3 ? sGuardStep[1][f] : sGuardFrame[f];
                break;
            }
            if (a->speed && sWalkTimer) {
                int step = (sWalkTimer / WALK_STEP_TICKS) & 3;
                frame = step == 1 ? sWalk1Frame[f] : step == 3 ? sWalk2Frame[f] : sIdleFrame[f];
            } else {
                frame = sIdleFrame[f];
            }
            break;
    }
    hero_set_frame(frame);
#if BLOOM_SWING_STUDY
    {
        int x0=0,y0=0,x1=0,y1=0;
        int step=(a->state==PS_ATTACK || is_wall_attack(a->state)) ? sword_step(a->timer) : -1;
        gSwordStudyRender[0]=a->state;
        gSwordStudyRender[1]=a->timer;
        gSwordStudyRender[2]=step;
        gSwordStudyRender[3]=player_sword_box(&x0,&y0,&x1,&y1);
        gSwordStudyRender[4]=x0; gSwordStudyRender[5]=y0;
        gSwordStudyRender[6]=x1; gSwordStudyRender[7]=y1;
        gSwordStudyRender[8]=gCamX; gSwordStudyRender[9]=gCamY;
        gSwordStudyRender[10]=PX(a->x); gSwordStudyRender[11]=PX(a->y);
        gSwordStudyRender[12]=PX(a->z); gSwordStudyRender[13]=f;
        gSwordStudyRender[14]=frame;
        gSwordStudyRender[15]=step>=0 ? F_BLOOMFX_STUDY_N0+f*8+step : -1;
        gSwordStudyRenderSequence++;
    }
#endif
    a->frame = 0;
    if (a->state == PS_FALL) {
        /* going under: the drowning frames in place, the hole's frames
           shrinking; the last frames show nothing */
        int t = FALL_FRAMES - a->timer;
        int sx = PX(a->x) - a->w / 2 - gCamX;
        int sy = PX(a->y) - a->h - gCamY;
        if (!a->sub && t >= 24)
            return;
        if (a->sub && t >= 32)
            return;
#if BART_FOREST_VARIANT >= 11
        prepare_canopy_visibility(a,frame);
#endif
        draw_sprite(sx, sy, SHEET_HERO, HERO_TILE, 0, 0, a->prio, a->pal);
#if BART_FOREST_VARIANT >= 11
        draw_canopy_visibility(a);
#endif
        return;
    }
    if (a->state == PS_DEAD && gPl.dead_timer > 60 && (gPl.dead_timer & 4))
        return;
    /* the found item, held up over the head */
    if (a->state == PS_ITEMGET && gPl.got_item) {
        int sx = PX(a->x) - 16 - gCamX;
        int sy = PX(a->y) - 60 - gCamY - ((gPl.got_timer < 16) ? (16 - gPl.got_timer) : 0);
        draw_sprite(sx, sy, SHEET_ICON32, icon32_frame_tile(gPl.got_item), 0, 0, 1, icon32_frame_palette(gPl.got_item));
    }
#if BART_FOREST_VARIANT >= 11
    prepare_canopy_visibility(a,frame);
    int body_priority=a->prio;
    /* Front-held parts stay in front of the protected body fragment. North
       shields and other far-side parts retain the original canopy priority. */
    if(sCanopyReady)a->prio=1;
#endif
    /* OAM order supplies the established directional body/tool depth. */
    if ((a->state == PS_LIFT || a->state == PS_CARRY) && gPl.carry && f != FACE_N)
        draw_load(a);
    objects_draw_hand(FALSE);
    bomb_charge_draw(FALSE);
    draw_action(a,FALSE);
#if BART_FOREST_VARIANT >= 11
    a->prio=body_priority;
#endif
    actor_draw(a);
#if BART_FOREST_VARIANT >= 11
    draw_canopy_visibility(a);
#endif
    draw_action(a,TRUE);
    bomb_charge_draw(TRUE);
    objects_draw_hand(TRUE);
    if ((a->state == PS_LIFT || a->state == PS_CARRY) && gPl.carry && f == FACE_N)
        draw_load(a);
    draw_ground_shadow(a);
}
