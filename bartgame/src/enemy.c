/* BARTGAME: the monsters of the Blighted Wood. Each AI is a port of a
   TMC behavior with its numbers (docs/newgame/data/enemies.csv and the
   feel traces): the rot beetle (Beetle), the spore bat (Keese), the blight
   spitter (Octorok: walk 30/60/60/90, pause 24..80, spit facing the
   player three times in four), the gloom slime (ChuChu), the thorn knight
   (Darknut: 0.375 px/f, 10 hp, no shield: it is hit from any side). The Blight Heart boss is
   its own file. */
#include "gba.h"
#include "video.h"
#include "util.h"
#include "room.h"
#include "actor.h"
#include "player.h"
#include "sound.h"
#include "objects.h"
#include "enemy.h"
#include "boss.h"
#include "game.h"
#include "legacy_enemies.h"
#include "legacy_items.h"
#include "handoff_events.h"
#include "cream_runtime.h"
#include "enemy_prototypes.h"
#include "journal.h"
#include "text.h"
#include "trading_cards.h"
#include "trophy_data.h"

const EnemyDef gEnemyDefs[EN_EXISTING_COUNT] = {
    [EN_BEETLE] = { SHEET_BEETLE, 2, Q8(0.5), 2, HB_SMALL, AF_HITTABLE | AF_HURTS, 0 },
    [EN_BAT] = { SHEET_BAT, 2, Q8(1.0), 2, HB_SMALL, AF_HITTABLE | AF_FLYING | AF_PRIO1, 0 },
    [EN_SPITTER] = { SHEET_SPITTER, 2, Q8(0.375), 2, HB_MED, AF_HITTABLE | AF_HURTS, 1 },
    [EN_SLIME] = { SHEET_SLIME, 4, Q8(0.125), 2, HB_MED, AF_HITTABLE | AF_HURTS, 1 },
    [EN_KNIGHT] = { SHEET_KNIGHT, 10, Q8(0.375), 4, HB_TALL, AF_HITTABLE | AF_HURTS | AF_SOLID, 2 }, /* five sword hits */
    [EN_BOSS] = { SHEET_KNIGHT, 40, Q8(0.5), 4, HB_BIG, AF_HITTABLE | AF_HURTS | AF_BOSS, 2 },
    /* Native compact mechanics admitted to ordinary generated encounters. */
    [EN_PROTO_ROPE] = { SHEET_PROTO_ROPE, 4, Q8(0.5), 2, HB_SMALL, AF_HITTABLE | AF_HURTS, 0 },
    [EN_PROTO_LEEVER] = { SHEET_PROTO_LEEVER, 6, Q8(0.5), 2, HB_MED, 0, 0 },
    [EN_PROTO_HELMASAUR] = { SHEET_PROTO_HELMASAUR, 4, Q8(1.0), 2, HB_MED, AF_HITTABLE | AF_HURTS, 0 },
};

const EnemyDef* enemy_definition(int type) {
    const LegacyEnemyDef* legacy;
    if(type>=LEGACY_ENEMY_BASE) {
        legacy=legacy_enemy_def(type);
        return legacy ? &legacy->base : &gEnemyDefs[EN_BEETLE];
    }
    return &gEnemyDefs[(unsigned)type<EN_EXISTING_COUNT?type:EN_BEETLE];
}

static u16 sSheetTile[EN_COUNT];
static u16 sKswordTile;
u8 gEnemyPresentedFrame[ACTOR_MAX];
/* A Spatula flip is separate from hit immunity. A sword can strike a
   toppled enemy immediately. Recycled actor slots start upright. */
enum { FLIP_TICKS=60 };
static u8 sFlipTime[ACTOR_MAX] EWRAM_BSS;

#if !BART_ENEMY_LAB
/* New bodies retain their complete32-pose ROM strips but only one16x16 frame
   per living body in OBJ. Released slots are reused by any later wave/actor.
   High bit marks a pending VBlank upload;255 is an invalid cached frame.
   This dedicated queue cannot exhaust the ordinary16-upload UI/body queue. */
typedef struct {u16 tile;u8 owner,frame,capacity,pad[3];} EnemyStreamSlot;
static EnemyStreamSlot sStream[ACTOR_MAX] EWRAM_BSS;
static u8 sStreamCount;

static bool8 stream_assign(Actor* e) {
    int i;
    /* actor_free/room fixtures can retire a body without enemy_kill. Reclaim
       stale ownership before allocating, including a recycled actor index. */
    for(i=0;i<sStreamCount;i++) if(sStream[i].owner) {
        Actor* old=&gActors[sStream[i].owner];
        if(old==e || old->kind!=AK_ENEMY || old->type<EN_PROTO_ROPE || old->sub!=i+1) {
            sStream[i].owner=0;sStream[i].frame=255;
        }
    }
    for(i=0;i<sStreamCount;i++)
        if(!sStream[i].owner && sStream[i].capacity>=sheets[e->sheet].frame_tiles) break;
    if(i==sStreamCount) {
        u16 tile=sprite_alloc(sheets[e->sheet].frame_tiles);
        if(!tile) return FALSE;
        sStream[i].tile=tile;
        sStream[i].capacity=sheets[e->sheet].frame_tiles;
        sStreamCount++;
    }
    sStream[i].owner=e-gActors;
    sStream[i].frame=255;
    e->sub=i+1;
    e->tile=sStream[i].tile;
    return TRUE;
}

static void stream_release(Actor* e) {
    int i=e->sub-1;
    if(e->sub && i<sStreamCount && sStream[i].owner==e-gActors) {
        sStream[i].owner=0;sStream[i].frame=255;
    }
    e->sub=0;
}
#endif

void enemies_flush_frames(void) {
#if !BART_ENEMY_LAB
    int i;
    for(i=0;i<sStreamCount;i++) {
        EnemyStreamSlot* slot=&sStream[i];
        if(slot->owner && slot->frame!=255 && (slot->frame&128)) {
            Actor* e=&gActors[slot->owner];
            int frame=slot->frame&127;
            if(e->kind==AK_ENEMY && e->type>=EN_PROTO_ROPE && e->sub==i+1) {
                const SpriteSheet* sh=&sheets[e->sheet];
                dma3_copy32(sh->tiles+frame*sh->frame_tiles*16,
                            OBJ_TILE(slot->tile),sh->frame_tiles*32);
                slot->frame=frame;
            } else {slot->owner=0;slot->frame=255;}
        }
    }
#endif
}

void enemy_invalidate_frame(Actor* e) {
#if !BART_ENEMY_LAB
    int index=e->sub-1;
    if(e->sub && index<sStreamCount && sStream[index].owner==e-gActors)sStream[index].frame=255;
#else
    (void)e;
#endif
}

/* enemy states */
enum { ES_IDLE, ES_WALK, ES_CHASE, ES_PAUSE, ES_SPIT, ES_HOP, ES_WINDUP, ES_SWING, ES_RECOVER, ES_DIE, ES_REST, ES_FLY };

typedef struct {
    int x, y, frame;
    bool8 hflip, vflip;
} KnightBlade;

/* World-space origin of the same native blade drawn over the Confessor. */
static KnightBlade knight_blade_pose(const Actor* e, bool8 raised) {
    static const s8 hand[4][2]={{5,-17},{7,-16},{4,-13},{-8,-16}};
    int facing=e->facing;
    bool8 vertical=raised || facing==FACE_N || facing==FACE_S;
    KnightBlade pose;
    pose.frame=vertical ? F_KSWORD_BLADE_S : F_KSWORD_BLADE_E;
    pose.hflip=facing==FACE_W;
    pose.vflip=vertical && (raised || facing==FACE_N);
    int grip_x=vertical ? 8 : 2, grip_y=vertical ? 2 : 8;
    if(pose.hflip)grip_x=15-grip_x;
    if(pose.vflip)grip_y=15-grip_y;
    pose.x=PX(e->x)+hand[facing][0]-grip_x;
    pose.y=PX(e->y)-PX(e->z)+hand[facing][1]-grip_y;
    return pose;
}

/* The windup predicts the very same lowered blade that checks a live hit.
   The hand offset makes the reachable distance different in each direction. */
static bool8 knight_blade_reaches(const Actor* e,const Actor* target) {
    if (!actor_combat_near(e,target,COMBAT_CONTACT_DEPTH))return FALSE;
    KnightBlade pose=knight_blade_pose(e,FALSE);
    /* The cutting part starts beyond the guard. Its maximum thickness gives
       the thin steel a predictable, forgiving contact lane. */
    bool8 vertical=pose.frame==F_KSWORD_BLADE_S;
    int x0=5,y0=vertical?6:5,x1=vertical?10:15,y1=vertical?15:10;
    if(pose.hflip){int left=15-x1;x1=15-x0;x0=left;}
    if(pose.vflip){int top=15-y1;y1=15-y0;y0=top;}
    return actor_hurtbox_overlap(target,pose.x+x0,pose.y+y0,pose.x+x1,pose.y+y1);
}

void enemy_load_sheets_for_theme(int theme) {
    int i;
    (void)theme;
    for (i = 0; i < EN_COUNT; i++)
        sSheetTile[i] = 0;
    sKswordTile = 0;
#if !BART_ENEMY_LAB
    memset(sStream,0,sizeof(sStream));sStreamCount=0;
#endif
    legacy_enemy_room_reset();
}

static void ensure_sheet(int type) {
#if !BART_ENEMY_LAB
    if(type>=EN_PROTO_ROPE) return; /* one recycled native frame per body */
#endif
#if BART_ENEMY_VARIANT
    /* The boss owns one streamed frame. Loading the unused knight sheet
       here would waste192 OBJ tiles before boss_spawn replaces it. */
    if (type == EN_BOSS)
        return;
#endif
    if (!sSheetTile[type])
        sSheetTile[type] = sprite_load_sheet(enemy_definition(type)->sheet);
    if (type == EN_KNIGHT && !sKswordTile)
        sKswordTile = sprite_load_sheet(SHEET_KSWORD);
}

/* Which monsters a room gets: by theme, with heavier picks at higher stages. */
int enemy_pick_type(int theme, int stage, u32 roll) {
    int r = roll % 100;
    switch (theme) {
        case 0: /* healthy bugs: introduce the clear straight charge first */
            if (r < 22) return EN_GILT_LEECH;
            if (stage >= 1 && r < 34) return EN_ROOT_MAW;
            if (stage >= 2 && r < 44) return EN_RELIQUARY_SNOUT;
            if (stage >= 2 && r < 56) return EN_KNIGHT;
            return r < 78 ? EN_BEETLE : EN_BAT;
        case 1: /* growing infection: the announced root ambusher is common */
            if (r < 24) return EN_ROOT_MAW;
            if (r < 39) return EN_GILT_LEECH;
            if (stage >= 1 && r < 51) return EN_RELIQUARY_SNOUT;
            if (stage >= 2 && r < 61) return EN_KNIGHT;
            return r < 79 ? EN_SPITTER : r < 93 ? EN_SLIME : EN_BEETLE;
        case 2: /* dead wood: armor appears after the first progression task */
            if (r < 20) return EN_ROOT_MAW;
            if (r < 35) return EN_GILT_LEECH;
            if (stage >= 1 && r < 52) return EN_RELIQUARY_SNOUT;
            if (stage >= 1 && r < 67) return EN_KNIGHT;
            return r < 84 ? EN_BAT : EN_SLIME;
        default:
            if (r < 18) return EN_GILT_LEECH;
            if (r < 34) return EN_ROOT_MAW;
            if (stage >= 1 && r < 46) return EN_RELIQUARY_SNOUT;
            if (stage >= 2 && r < 58) return EN_KNIGHT;
            return r < 69 ? EN_BEETLE : r < 80 ? EN_BAT : r < 91 ? EN_SPITTER : EN_SLIME;
    }
}

static Actor* spawn_enemy(int type, int px, int py, bool8 track) {
    const EnemyDef* d;
    Actor* a;
    if(type<0 || type>=EN_COUNT) return NULL;
    if(legacy_enemy_owns(type)&&!legacy_enemy_can_spawn(type))return NULL;
#if !BART_ENEMY_LAB
    /* A generated marker may sit beside a rounded tree/water edge. New ground
       bodies need a dry native footprint; keep any repair within8 pixels. */
    if(type>=EN_PROTO_ROPE && type<EN_EXISTING_COUNT && !enemy_prototypes_spawn_point(type,&px,&py))
        type=EN_BEETLE; /* visible, sword-solvable admission fallback */
#endif
    d=enemy_definition(type);
    ensure_sheet(type);
    a = actor_new(AK_ENEMY, type, px, py);
    if (!a)
        return NULL;
    sFlipTime[a-gActors]=0;
    actor_set_sheet(a, d->sheet, sSheetTile[type]);
    a->hp = d->hp;
    a->speed = d->speed;
    a->damage = d->damage;
    a->hitbox = d->hitbox;
    a->flags = d->flags;
    a->prio = (d->flags & AF_PRIO1) ? 1 : 2;
    a->state = ES_IDLE;
    a->timer = 10 + rand_range(30);
    a->dir = rand_range(4) * 8;
    a->facing = dir_to_facing(a->dir);
    if (track) {
        cream_runtime_track_enemy(a, NULL);
        handoff_track_enemy(a, NULL);
    }
    if (type >= EN_PROTO_ROPE) {
#if BART_ENEMY_LAB
        if (!sSheetTile[type]) { actor_free(a); return NULL; }
#else
        if (!stream_assign(a)) { actor_free(a); return NULL; }
#endif
        if(legacy_enemy_owns(type)) legacy_enemy_init(a);
        else enemy_prototypes_init(a);
        return a;
    }
    if (type == EN_BAT) {
        a->state = ES_REST;
        a->timer = 30 + rand_range(90);
        a->z = Q16(12);
    }
    return a;
}

Actor* enemy_spawn(int type, int px, int py) {
    return spawn_enemy(type, px, py, TRUE);
}

bool8 trading_card_golden_spawn(int trader, int px, int py) {
    if ((unsigned)trader >= CARD_TRADE_SLOTS)
        return FALSE;
    unsigned bit = 1u << trader;
    if (!(gTradingCardProgress.completed & bit) || (gTradingCardProgress.golden_defeated & bit))
        return FALSE;
    for (int i = 1; i < ACTOR_MAX; i++) {
        const Actor* e = &gActors[i];
        if (e->kind == AK_ENEMY && e->type == LE_ROPE_GOLDEN_0 && e->v[5] == trader + 1)
            return TRUE;
    }
    int floor = room_type_px(px, py - 4);
    if ((floor != TT_FLOOR && floor != TT_SLOW && floor != TT_SWITCH) ||
        room_box_solid(px - 6, py - 7, px + 5, py - 1) ||
        (ABS(PX(gPlayer->x) - px) < 24 && ABS(PX(gPlayer->y) - py) < 24))
        return FALSE;
    Actor* e = spawn_enemy(LE_ROPE_GOLDEN_0, px, py, FALSE);
    if (!e)
        return FALSE;
    e->speed = Q8(1.25);
    /* Rope AI leaves this payload free. Mark the trade, even when another
       Golden Rope from the normal roster is present in the same room. */
    e->v[5] = trader + 1;
    return TRUE;
}

int enemies_alive(void) {
    int i, n = 0;
    for (i = 1; i < ACTOR_MAX; i++)
        if (gActors[i].kind == AK_ENEMY &&
            (gActors[i].type >= EN_PROTO_ROPE || gActors[i].state != ES_DIE))
            n++; /* New states use their own vocabulary; buried still lives. */
    return n;
}

void enemy_kill(Actor* e) {
    /* The Heart retains its actor slot until it can pass it to the Grail. */
    if (e->type == EN_BOSS) {
        if (e->flags & AF_HITTABLE)
            boss_defeated(e);
        return;
    }
#if !BART_ENEMY_LAB
    if(e->type>=EN_PROTO_ROPE) stream_release(e);
#endif
    gGame.kills++;
    fx_spawn(FX_PUFF, PX(e->x), PX(e->y) - 8);
    if (e->type == LE_ROPE_GOLDEN_0 && e->v[5]) {
        sfx_play(SFX_KILL);
        unsigned bit = 1u << (e->v[5] - 1);
        if (!(gTradingCardProgress.golden_defeated & bit)) {
            gTradingCardProgress.golden_defeated |= bit;
            legacy_item_grant(LI_RUPEE200, 1);
            legacy_item_grant(LI_HEART_PIECE, 1);
            trophy_note_golden_victory(e->v[5] - 1);
            textbox_open("The Golden Rope yields 200 gilt and a Heart Piece.");
        }
    } else {
        u32 roll = rand_next();
        int px = PX(e->x), py = PX(e->y);
        drop_roll(px, py, roll);
        trading_card_enemy_drop(px, py, roll);
        sfx_play(SFX_KILL);
        handoff_on_enemy_killed(e->type, px, py);
    }
    if(legacy_enemy_owns(e->type)) legacy_enemy_on_death(e);
    actor_free(e);
}

void enemy_hurt(Actor* e, int damage, int from_dir, int knockback) {
    if (e->iframes || (e->type == EN_BOSS && !(e->flags & AF_HITTABLE)))
        return;
    if(legacy_enemy_owns(e->type) && !legacy_enemy_accept_hit(e,gLegacyHitKind,&damage,from_dir)) {
        /* Specialty shell and boss reactions own their poses. Other
           susceptible creatures can show the flip during their stun. */
        if(gLegacyHitKind==LE_HIT_PACCI && !(e->flags&AF_BOSS) && e->v[1])
            sFlipTime[e-gActors]=MIN(FLIP_TICKS,e->v[1]);
        return;
    }
    if (e->type >= EN_PROTO_ROPE && e->type<EN_EXISTING_COUNT && !enemy_prototypes_accept_hit(e, damage, from_dir))
        return;
    if(gLegacyHitKind==LE_HIT_PACCI && e->type<EN_EXISTING_COUNT && !(e->flags&AF_BOSS)) {
        if(!(e->flags&AF_HITTABLE))return;
        sFlipTime[e-gActors]=FLIP_TICKS;
        e->kb_timer=0;
        if((e->type==EN_KNIGHT || e->type==EN_BAT) && (e->state==ES_WINDUP || e->state==ES_SWING)) {
            e->state=ES_RECOVER;
            e->timer=30;
        }
        fx_spawn(FX_SPARK,PX(e->x),PX(e->y)-8);
        sfx_play(SFX_BUMP);
        return;
    }
    sFlipTime[e-gActors]=0;
    e->hp -= damage;
    e->iframes = 12;
    e->kb_dir = from_dir;
    e->kb_speed = knockback;
    e->kb_timer = 12;
    if (e->flags & AF_BOSS)
        sfx_play(SFX_BOSS_HIT);
    else
        sfx_play(SFX_HIT);
    if (e->hp <= 0)
        enemy_kill(e);
}

/* ------------------------------------------------------------ the AIs -- */
static int toward_player_dir(Actor* e) {
    return actor_dir_to(e, gPlayer);
}

static int toward_player_4(Actor* e) {
    int d = toward_player_dir(e);
    return ((d + 4) >> 3 & 3) * 8;
}

static void beetle_update(Actor* e) {
    int d2 = actor_dist2(e, gPlayer);
    switch (e->state) {
        case ES_IDLE:
            if (--e->timer == 0) {
                e->state = ES_WALK;
                e->timer = 30 + rand_range(40);
                e->dir = rand_range(32);
            }
            if (d2 < 80 * 80) {
                e->state = ES_CHASE;
                e->timer = 0;
            }
            break;
        case ES_WALK:
            actor_move(e, Q8(0.5), e->dir);
            if (e->coll) {
                e->dir = (e->dir + 12 + rand_range(8)) & 31;
            }
            if (--e->timer == 0) {
                e->state = ES_IDLE;
                e->timer = 10 + rand_range(30);
            }
            if (d2 < 80 * 80) {
                e->state = ES_CHASE;
                e->timer = 0;
            }
            break;
        case ES_CHASE:
            if ((e->timer & 7) == 0)
                e->dir = toward_player_dir(e);
            e->timer++;
            actor_move(e, Q8(1.0), e->dir);
            if (e->coll) {
                e->dir = (e->dir + 8) & 31;
            }
            if (d2 > 120 * 120) {
                e->state = ES_IDLE;
                e->timer = 20;
            }
            break;
    }
    e->facing = dir_to_facing(e->dir);
    /* animation: 2 frames, faster when chasing */
    int step = (gFrame >> (e->state == ES_CHASE ? 2 : 3)) & 1;
    if (e->facing == FACE_E || e->facing == FACE_W) {
        e->frame = step ? F_BEETLE_WALK_E2 : F_BEETLE_WALK_E1;
        e->hflip = (e->facing == FACE_W);
    } else {
        e->frame = step ? F_BEETLE_WALK_S2 : F_BEETLE_WALK_S1;
        e->hflip = 0;
    }
}

static void bat_move(Actor* e, int speed, int dir) {
    actor_move_free(e, speed, dir);
    int px = PX(e->x), py = PX(e->y);
    if (px < 24 || px > room_px_w() - 24 || py < 40 || py > room_px_h() - 16) {
        e->dir = (e->dir + 16) & 31;
        e->x = Q16(CLAMP(px, 24, room_px_w() - 24));
        e->y = Q16(CLAMP(py, 40, room_px_h() - 16));
    }
}

static void bat_update(Actor* e) {
    int distance = actor_dist2(e, gPlayer);
    e->flags &= ~AF_HURTS;
    switch (e->state) {
        case ES_REST:
            e->z = Q16(12);
            e->frame = F_BAT_REST;
            if (distance <= 64 * 64 && e->timer > 21)
                e->timer = 8 + (e->timer & 7);
            if (--e->timer == 0) {
                e->state = ES_FLY;
                e->timer = 60 + rand_range(60);
                e->dir = toward_player_dir(e);
                e->v[0] = rand_range(32);
            }
            break;
        case ES_FLY: {
            if (distance <= 36 * 36 && actor_combat_layer(e, gPlayer)) {
                e->state = ES_WINDUP;
                e->timer = 12;
                e->dir = toward_player_dir(e);
                e->frame = F_BAT_FLY2;
                break;
            }
            e->v[0] += 3;
            int wob = (SIN(e->v[0] * 8) * 4) >> 14;
            if ((e->timer & 15) == 0)
                e->dir = toward_player_dir(e);
            bat_move(e, Q8(1.0), (e->dir + wob) & 31);
            e->z = Q16(11 + ((SIN(gFrame * 6) * 2) >> 14));
            e->frame = (gFrame & 4) ? F_BAT_FLY1 : F_BAT_FLY2;
            if (--e->timer == 0) {
                e->state = ES_REST;
                e->timer = 40 + rand_range(80);
            }
            break;
        }
        case ES_WINDUP:
            /* Held wings and position make the dive's approach readable. */
            e->z = Q16(12);
            e->frame = F_BAT_FLY2;
            if (--e->timer == 0) {
                e->state = ES_SWING;
                e->timer = 16;
            }
            break;
        case ES_SWING:
            e->z = Q16(6);
            e->frame = F_BAT_FLY1;
            bat_move(e, Q8(2.375), e->dir);
            if (!room_solid_px(PX(e->x), PX(e->y) - 4))
                e->flags |= AF_HURTS;
            if (--e->timer == 0) {
                e->state = ES_RECOVER;
                e->timer = 30;
            }
            break;
        case ES_RECOVER:
            bat_move(e, Q8(0.5), e->dir);
            e->z = MIN(Q16(12), e->z + Q16(0.5));
            e->frame = (gFrame & 4) ? F_BAT_FLY1 : F_BAT_FLY2;
            if (--e->timer == 0) {
                e->state = ES_FLY;
                e->timer = 60 + rand_range(60);
                e->dir = toward_player_dir(e);
            }
            break;
    }
}

/* The seed follows a straight lane. A clear lane earns the existing tell
   and committed shot, even while the Bellflower is between patrol turns. */
static bool8 spitter_try_shot(Actor* e) {
    int dx = PX(gPlayer->x) - PX(e->x), dy = PX(gPlayer->y) - PX(e->y);
    int dir = ABS(dx) > ABS(dy) ? (dx > 0 ? DIR_E : DIR_W) : (dy > 0 ? DIR_S : DIR_N);
    int distance = MAX(ABS(dx), ABS(dy));
    if (distance < 20 || distance > 104 || MIN(ABS(dx), ABS(dy)) > 14 ||
        !actor_combat_layer(e, gPlayer)) return FALSE;
    int sx = dir == DIR_E ? 1 : dir == DIR_W ? -1 : 0;
    int sy = dir == DIR_S ? 1 : dir == DIR_N ? -1 : 0;
    int px = PX(e->x), py = PX(e->y) - 4;
    for (int along = 8; along < distance; along += 8) {
        if (room_solid_px(px + along * sx, py + along * sy))
            return FALSE;
    }
    e->dir = dir;
    e->facing = dir_to_facing(dir);
    e->state = ES_SPIT;
    e->timer = 24;
    return TRUE;
}

static void spitter_update(Actor* e) {
    static const u8 walk_dur[4] = { 30, 60, 60, 90 };
    switch (e->state) {
        case ES_IDLE:
            if (--e->timer == 0 && !spitter_try_shot(e)) {
                e->state = ES_WALK;
                e->timer = walk_dur[rand_range(4)];
                /* turn: toward the player half the time, else random */
                e->dir = (rand_next() & 1) ? toward_player_4(e) : rand_range(4) * 8;
                e->facing = dir_to_facing(e->dir);
            }
            break;
        case ES_WALK:
            actor_move(e, Q8(0.375), e->dir);
            if (e->coll) {
                e->dir = (e->dir + 16) & 31;
                e->facing = dir_to_facing(e->dir);
            }
            e->timer--;
            if ((e->timer & 15) == 0 && spitter_try_shot(e))
                break;
            if (!e->timer) {
                e->state = ES_IDLE;
                e->timer = 24 + rand_range(57);
            }
            break;
        case ES_SPIT:
            if (--e->timer == 12) {
                int px = PX(e->x), py = PX(e->y);
                switch (e->facing) {
                    case FACE_N: py -= 14; break;
                    case FACE_S: py += 2; break;
                    case FACE_E: px += 8; break;
                    default: px -= 8; break;
                }
                proj_spawn(PJ_SEED, px, py, e->dir, Q8(2.5), 2, FALSE);
                sfx_play(SFX_SPIT);
            }
            if (e->timer == 0) {
                e->state = ES_IDLE;
                e->timer = 24 + rand_range(57);
            }
            break;
    }
    /* frames by facing */
    int f = e->facing;
    int walking = (e->state == ES_WALK) && (gFrame & 8);
    int spitting = (e->state == ES_SPIT && e->timer < 18);
    if (f == FACE_N)
        e->frame = spitting ? F_SPITTER_SPIT_N : walking ? F_SPITTER_WALK_N : F_SPITTER_IDLE_N;
    else if (f == FACE_S)
        e->frame = spitting ? F_SPITTER_SPIT_S : walking ? F_SPITTER_WALK_S : F_SPITTER_IDLE_S;
    else
        e->frame = spitting ? F_SPITTER_SPIT_E : walking ? F_SPITTER_WALK_E : F_SPITTER_IDLE_E;
    e->hflip = (f == FACE_W);
}

static void slime_update(Actor* e) {
    int d2 = actor_dist2(e, gPlayer);
    switch (e->state) {
        case ES_IDLE:
            e->frame = F_SLIME_IDLE;
            if (--e->timer == 0) {
                e->state = ES_WALK;
                e->timer = 40 + rand_range(40);
                e->dir = rand_range(32);
            }
            if (d2 < 72 * 72) {
                e->state = ES_PAUSE;
                e->timer = 18;
            }
            break;
        case ES_WALK:
            e->frame = (gFrame & 16) ? F_SLIME_IDLE : F_SLIME_SQUASH;
            actor_move(e, Q8(0.125), e->dir);
            if (e->coll)
                e->dir = (e->dir + 16) & 31;
            if (--e->timer == 0) {
                e->state = ES_IDLE;
                e->timer = 30;
            }
            if (d2 < 72 * 72) {
                e->state = ES_PAUSE;
                e->timer = 18;
            }
            break;
        case ES_PAUSE:
            e->frame = F_SLIME_SQUASH;
            if (--e->timer == 0) {
                e->state = ES_HOP;
                e->dir = toward_player_dir(e);
                e->zvel = Q16(1.75);
                e->z = Q16(0.5);
            }
            break;
        case ES_HOP:
            e->frame = F_SLIME_JUMP;
            actor_move(e, Q8(1.25), e->dir);
            actor_gravity(e);
            if (e->z <= 0) {
                e->state = (d2 < 72 * 72) ? ES_PAUSE : ES_IDLE;
                e->timer = (e->state == ES_PAUSE) ? 24 : 30;
                e->frame = F_SLIME_SQUASH;
            }
            break;
    }
}

static void knight_update(Actor* e) {
    switch (e->state) {
        case ES_IDLE:
            if (--e->timer == 0) {
                e->state = ES_CHASE;
                e->timer = 0;
            }
            break;
        case ES_CHASE: {
            if ((e->timer & 15) == 0) {
                e->dir = toward_player_4(e);
                e->facing = dir_to_facing(e->dir);
            }
            e->timer++;
            actor_move(e, Q8(0.375), e->dir);
            if (e->coll && (e->timer & 15) != 0) {
                /* slide along: try the other axis toward the player */
                int d = toward_player_dir(e);
                e->dir = ((d + 4) >> 3 & 3) * 8;
                if (e->dir == e->facing * 8)
                    e->dir = (e->dir + 8) & 31;
            }
            if (actor_dist2(e, gPlayer) < 36 * 36 && knight_blade_reaches(e, gPlayer)) {
                e->state = ES_WINDUP;
                e->timer = 16;
            }
            break;
        }
        case ES_WINDUP:
            if (--e->timer == 0) {
                e->state = ES_SWING;
                e->timer = 14;
                sfx_play(SFX_SWORD);
            }
            break;
        case ES_SWING:
            if(e->timer)e->timer--;
            if (e->timer>=3 && e->timer<=10 && knight_blade_reaches(e,gPlayer))
                player_hurt(4, facing_to_dir(e->facing));
            if (e->timer == 0) {
                e->state = ES_RECOVER;
                e->timer = 24;
            }
            break;
        case ES_RECOVER:
            if (--e->timer == 0) {
                e->state = ES_CHASE;
                e->timer = 0;
            }
            break;
    }
    int f = e->facing;
    int step = (gFrame >> 3) & 1;
    int attacking = (e->state == ES_WINDUP || e->state == ES_SWING);
    int walking = (e->state == ES_CHASE);
    if (f == FACE_N)
        e->frame = attacking ? F_KNIGHT_ATK_N : walking ? (step ? F_KNIGHT_WALK_N1 : F_KNIGHT_WALK_N2) : F_KNIGHT_IDLE_N;
    else if (f == FACE_S)
        e->frame = attacking ? F_KNIGHT_ATK_S : walking ? (step ? F_KNIGHT_WALK_S1 : F_KNIGHT_WALK_S2) : F_KNIGHT_IDLE_S;
    else
        e->frame = attacking ? F_KNIGHT_ATK_E : walking ? (step ? F_KNIGHT_WALK_E1 : F_KNIGHT_WALK_E2) : F_KNIGHT_IDLE_E;
    e->hflip = (f == FACE_W);
}

/* ------------------------------------------------------------ common -- */
static void enemy_common(Actor* e) {
    if(legacy_enemy_owns(e->type)) { legacy_enemy_update(e); return; }
    /* Even a boomerang stun must not suspend the Heart's attack clock. */
    if (e->type == EN_BOSS) { boss_update(e); return; }
    /* knockback overrides the AI's movement */
    if (e->kb_timer) {
        e->kb_timer--;
        if (e->type == EN_BAT) {
            e->flags &= ~AF_HURTS;
            if (e->state == ES_WINDUP || e->state == ES_SWING) {
                e->state = ES_RECOVER;
                e->timer = 30;
            }
        }
        if (e->type >= EN_PROTO_ROPE) {
            enemy_prototypes_recoil(e);
            return;
        }
        if (e->flags & AF_FLYING)
            actor_move_free(e, e->kb_speed, e->kb_dir);
        else
            actor_move(e, e->kb_speed, e->kb_dir);
        return;
    }
    switch (e->type) {
        case EN_BEETLE: beetle_update(e); break;
        case EN_BAT: bat_update(e); break;
        case EN_SPITTER: spitter_update(e); break;
        case EN_SLIME: slime_update(e); break;
        case EN_KNIGHT: knight_update(e); break;
        case EN_PROTO_ROPE:
        case EN_PROTO_LEEVER:
        case EN_PROTO_HELMASAUR: enemy_prototypes_update(e); break;
    }
}

void enemies_update(void) {
    int i;
    for (i = 1; i < ACTOR_MAX; i++) {
        Actor* e = &gActors[i];
        if (e->kind != AK_ENEMY)
            continue;
        if (e->iframes)
            e->iframes--;
        if(sFlipTime[i])sFlipTime[i]--;
        if(!sFlipTime[i] || legacy_enemy_owns(e->type))enemy_common(e);
        if (e->kind != AK_ENEMY || (e->flags & AF_HIDDEN))
            continue;
        /* the sword */
        if (gPl.sword_active && !e->iframes) {
            int from = actor_dir_to(gPlayer, e);
            int damage=handoff_outgoing_damage(legacy_player_outgoing_damage(gPl.sword_dmg));
            bool8 parts=legacy_enemy_owns(e->type) && legacy_enemy_sword_parts(e,gPlayer,damage,from);
            if(!parts && (e->flags&AF_HITTABLE) && player_sword_hits_actor(e))
                legacy_item_hit(e,LE_HIT_SWORD,damage,from,handoff_sword_knockback(Q8(1.5)));
            if (e->kind != AK_ENEMY)
                continue;
        }
        /* contact: the hero is knocked back, and the biter recoils too
           (TMC: the enemy side of the matrix gets 1.0 px/f) */
        bool8 contact=!sFlipTime[i] && (e->flags&(AF_HURTS|AF_SOLID)) && actors_combat_overlap(e,gPlayer,COMBAT_CONTACT_DEPTH);
        if (contact && (e->flags & AF_HURTS) && player_is_vulnerable()) {
            if(legacy_enemy_owns(e->type) && legacy_enemy_contact(e)) continue;
            player_hurt(e->damage, actor_dir_to(e, gPlayer));
            if (!(e->flags & AF_BOSS) && e->type != EN_KNIGHT) {
                e->kb_dir = actor_dir_to(gPlayer, e);
                e->kb_speed = Q8(1.0);
                e->kb_timer = 14;
            }
        }
        /* a solid enemy pushes the player out */
        if (contact && (e->flags & AF_SOLID) && gPlayer->state != PS_HURT) {
            int d = actor_dir_to(e, gPlayer);
            actor_move(gPlayer, Q8(1.0), d);
        }
    }
}

static void knight_draw_sword(Actor* e) {
    if ((e->flags & AF_HIDDEN) || (e->iframes && (gFrame & 2)))
        return;
    if(gOamCount>=128)return;
    KnightBlade pose=knight_blade_pose(e,e->state==ES_WINDUP);
    int sx=pose.x-gCamX,sy=pose.y-gCamY;
    const SpriteSheet* sh=&sheets[SHEET_KSWORD];
    /* Cull the blade by its own canvas, independently of its owner's body:
       an offscreen Confessor can still swing a visible sword into view. */
    if(sx<=-sh->w || sx>=240 || sy<=-sh->h || sy>=160)return;
    int priority=room_prop_priority(PX(e->x),PX(e->y),PX(e->z),16,28,e->prio);
    int before=gOamCount;
    draw_sprite(sx, sy, SHEET_KSWORD, sKswordTile, pose.frame, pose.hflip, priority, sheets[SHEET_KSWORD].pal);
    if (pose.vflip && gOamCount>before)
        gOam[gOamCount - 1].attr1 |= ATTR1_VFLIP;
}

static u8 enemy_presentation_frame(const Actor* e) {
#if BART_ENEMY_VARIANT
    int face = e->facing == FACE_N ? 0 : e->facing == FACE_S ? 2 : 1;
    if (e->type == EN_BEETLE && e->facing == FACE_N) {
        int step = (gFrame >> (e->state == ES_CHASE ? 2 : 3)) & 1;
        return step ? F_BEETLE_WALK_N2 : F_BEETLE_WALK_N1;
    }
    if (e->type == EN_BOSS)
        return boss_presentation_frame(e);
    if (e->type == EN_KNIGHT) {
        static const u8 poses[4][3] = {
            { F_KNIGHT_WINDUP_N, F_KNIGHT_WINDUP_E, F_KNIGHT_WINDUP_S },
            { F_KNIGHT_STRIKE_N, F_KNIGHT_STRIKE_E, F_KNIGHT_STRIKE_S },
            { F_KNIGHT_RECOVER_N, F_KNIGHT_RECOVER_E, F_KNIGHT_RECOVER_S },
            { F_KNIGHT_HURT_N, F_KNIGHT_HURT_E, F_KNIGHT_HURT_S }
        };
        if (e->iframes) return poses[3][face];
        if (e->state == ES_WINDUP) return poses[0][face];
        if (e->state == ES_SWING) return poses[1][face];
        if (e->state == ES_RECOVER) return poses[2][face];
    }
    if (e->type == EN_SPITTER && e->state == ES_SPIT && e->timer >= 18) {
        static const u8 charge[3] = { F_SPITTER_CHARGE_N, F_SPITTER_CHARGE_E, F_SPITTER_CHARGE_S };
        return charge[face];
    }
#endif
    return e->frame;
}

static void enemy_draw_body(Actor* e) {
    u8 ai_frame = e->frame;
    e->frame = enemy_presentation_frame(e);
    gEnemyPresentedFrame[e - gActors] = e->frame;
    {
        int before=gOamCount;
        if (e->type == EN_BOSS) boss_draw(e);
#if !BART_ENEMY_LAB
        else if(e->type>=EN_PROTO_ROPE) {
            u8 frame=e->frame;
            int slot=e->sub-1;
            e->frame=0;
            actor_draw(e);
            e->frame=frame;
            if(gOamCount>before && e->sub && slot<sStreamCount &&
               sStream[slot].owner==e-gActors && sStream[slot].frame!=frame)
                sStream[slot].frame=128|frame;
        }
#endif
        else actor_draw(e);
        /* An actor's presence elsewhere in a generated room is not a sighting.
           Discovery follows a body actually submitted into the viewport. */
        if(gOamCount>before) {
            int left=sFlipTime[e-gActors];
            if(left) {
                /* Brief toss and righting hop, leaving the ground position
                   and collision layer intact. */
                OamEntry* body=&gOam[before];
                int t=FLIP_TICKS-left;
                int lift=t<12?t*(12-t)/4:left<8?left*(8-left)/4:0;
                body->attr0=(body->attr0&~255)|ATTR0_Y(body->attr0-lift);
                if(t>=4 && left>3)body->attr1|=ATTR1_VFLIP;
            }
            journal_note_enemy(e->type);
        }
    }
    e->frame = ai_frame;
    if(legacy_enemy_owns(e->type)) legacy_enemy_extra_draw(e);
}

void enemies_draw(void) {
    int i;
    memset(gEnemyPresentedFrame, 255, sizeof(gEnemyPresentedFrame));
    for (i = 1; i < ACTOR_MAX; i++) {
        Actor* e = &gActors[i];
        if (e->kind != AK_ENEMY)
            continue;
        if (e->type == EN_KNIGHT && (e->state == ES_WINDUP || e->state == ES_SWING)) {
            if (e->facing == FACE_N) {
                enemy_draw_body(e);
                knight_draw_sword(e);
            } else {
                knight_draw_sword(e);
                enemy_draw_body(e);
            }
            continue;
        }
        enemy_draw_body(e);
    }
}
