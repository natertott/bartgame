/* BARTGAME: the Blight Heart. The thing at the center of the wood.

   A swollen heart, drawn at native boss scale, 40 hp, in three moods:
     swollen  (hp > 26)  drifts toward the hero, bursts eight spores
     rotten   (hp > 12)  spawns rot beetles, spits aimed spore fans
     frantic  (hp <= 12) lunges, spores often
   It dies over two seconds of shaking and bursting, then drops the
   Grail. Collecting the Grail wins the run. */
#include "gba.h"
#include "video.h"
#include "util.h"
#include "room.h"
#include "roomgen.h"
#include "save.h"
#include "actor.h"
#include "player.h"
#include "sound.h"
#include "objects.h"
#include "enemy.h"
#include "world.h"
#include "game.h"
#include "boss.h"

enum { BS_IDLE, BS_DRIFT, BS_BURST, BS_SPAWN, BS_LUNGE, BS_REST, BS_DIE, BS_AIM };
enum { AIM_TICKS = 24, BURST_TICKS = 30, RELEASE_TICKS = 10 };

static u16 sBossTile;
#if BART_ENEMY_VARIANT
static u8 sBossUploadedFrame;
#endif

static void boss_died(Actor* e);

void boss_spawn(int px, int py) {
#if BART_ENEMY_VARIANT
    sBossTile = sprite_alloc(sheets[SHEET_BOSS].frame_tiles);
    sBossUploadedFrame = 255;
#else
    sBossTile = sprite_load_sheet(SHEET_BOSS);
#endif
    Actor* e = enemy_spawn(EN_BOSS, px, py);
    if (!e)
        return;
    actor_set_sheet(e, SHEET_BOSS, sBossTile);
    e->hp = 40;
    e->hitbox = HB_HEART;
    e->flags = AF_HITTABLE | AF_HURTS | AF_BOSS;
    e->state = BS_IDLE;
    e->timer = 45;
    e->frame = F_BOSS_PULSE1;
    e->damage = 4;
    e->z = Q16(4);
    bgm_play(BGM_BOSS);
}

bool8 boss_is_dying(void) {
    const Actor* e = actor_find(AK_ENEMY, EN_BOSS);
    return e && e->state == BS_DIE;
}

static int mood(Actor* e) {
    return e->hp > 26 ? 0 : e->hp > 12 ? 1 : 2;
}

static void spore_ring(Actor* e, int n, int offset) {
    int i;
    for (i = 0; i < n; i++) {
        int d = (offset + i * (32 / n)) & 31;
        proj_spawn(PJ_SPORE, PX(e->x), PX(e->y) - 8, d, Q8(1.0), 2, FALSE);
    }
    sfx_play(SFX_SPIT);
}

static void spore_fan(Actor* e) {
    int d = actor_dir_to(e, gPlayer);
    proj_spawn(PJ_SPORE, PX(e->x), PX(e->y) - 8, d, Q8(1.5), 2, FALSE);
    proj_spawn(PJ_SPORE, PX(e->x), PX(e->y) - 8, (d + 3) & 31, Q8(1.25), 2, FALSE);
    proj_spawn(PJ_SPORE, PX(e->x), PX(e->y) - 8, (d + 29) & 31, Q8(1.25), 2, FALSE);
    sfx_play(SFX_SPIT);
}

/* Keep the hovering body on the same connected floor as its spawn. The
   Heart uses a wider footprint than Bloom. Solid props block it and the
   outer margin stops it short of doorways even along an open path. */
static void boss_move(Actor* e, int speed, int dir) {
    s32 x = e->x, y = e->y;
    actor_move(e, speed, dir);
    if (PX(e->x) < 80 || PX(e->x) > room_px_w() - 80 ||
        PX(e->y) < 96 || PX(e->y) > room_px_h() - 80) {
        e->x = x;
        e->y = y;
    }
}

static void aim_lunge(Actor* e) {
    e->state = BS_AIM;
    e->timer = AIM_TICKS;
    e->dir = actor_dir_to(e, gPlayer);
}

void boss_update(Actor* e) {
    int m = mood(e);
    /* the pulse */
    e->z = Q16(4) + Q16((SIN(gFrame * 4) * 3) >> 14);
    e->frame = (gFrame & 16) ? F_BOSS_PULSE1 : F_BOSS_PULSE2;
    if (e->iframes > 8)
        e->frame = F_BOSS_HURT;
    if (e->state == BS_DIE) {
        e->timer2++;
        if ((e->timer2 & 7) == 0)
            fx_spawn(FX_PUFF, PX(e->x) - 12 + rand_range(24), PX(e->y) - 20 + rand_range(24));
        if ((e->timer2 & 15) == 0)
            sfx_play(SFX_BOSS_HIT);
        if (e->timer2 >= 120)
            boss_died(e);
        return;
    }
    /* A hit gives a short physical response without cancelling a tell,
       delaying a burst or steering a committed lunge. */
    if (e->kb_timer) {
        e->kb_timer--;
        if (e->iframes > 8 && e->kb_speed && (e->state == BS_DRIFT || e->state == BS_REST))
            boss_move(e, MIN(e->kb_speed, Q8(0.75)), e->kb_dir);
    }
    switch (e->state) {
        case BS_IDLE:
            if (--e->timer == 0) {
                e->state = BS_DRIFT;
                e->timer = 66 - m * 16;
            }
            break;
        case BS_DRIFT:
            if ((gFrame & 7) == 0)
                e->dir = actor_dir_to(e, gPlayer);
            boss_move(e, Q8(0.25) + m * Q8(0.125), e->dir);
            if (--e->timer == 0) {
                if (m == 2) {
                    aim_lunge(e);
                } else if (m == 1 && (e->v[0]++ & 1)) {
                    e->state = BS_SPAWN;
                    e->timer = 24;
                } else {
                    e->state = BS_BURST;
                    e->timer = BURST_TICKS;
                }
            }
            break;
        case BS_BURST:
            if (--e->timer == RELEASE_TICKS) {
                if (m == 0)
                    spore_ring(e, 8, gFrame & 3);
                else
                    spore_fan(e);
            }
            if (e->timer == 0) {
                e->state = BS_REST;
                e->timer = 40 - m * 10;
            }
            break;
        case BS_SPAWN:
            if (--e->timer == 0) {
                if (enemies_alive() < 5) {
                    int i;
                    for (i = 0; i < 2; i++) {
                        Actor* b = enemy_spawn(EN_BEETLE, PX(e->x) - 20 + i * 40, PX(e->y) + 8);
                        if (b)
                            fx_spawn(FX_PUFF, PX(b->x), PX(b->y) - 8);
                    }
                    sfx_play(SFX_KILL);
                }
                e->state = BS_REST;
                e->timer = 50;
            }
            break;
        case BS_AIM:
            /* Three glints trace the locked line of travel. Moving sideways
               after the first one will evade the charge. */
            if ((e->timer & 7) == 0) {
                int reach = 24 + 2 * (AIM_TICKS - e->timer);
                fx_spawn(FX_CLANG, PX(e->x) + ((SIN(e->dir * 8) * reach) >> 14),
                         PX(e->y) - 12 - ((COS(e->dir * 8) * reach) >> 14));
            }
            if (--e->timer == 0) {
                e->state = BS_LUNGE;
                e->timer = 40;
                sfx_play(SFX_BUMP);
            }
            break;
        case BS_LUNGE: {
            s32 x = e->x, y = e->y;
            boss_move(e, Q8(1.75), e->dir);
            /* If it hits a wall, spend the remaining travel on a shorter
               rebound. A camper cannot pin each new charge to the rim. */
            if (e->x == x && e->y == y && e->timer > 1) {
                e->dir = (e->dir + 16) & 31;
                e->timer = MIN(e->timer, 18);
            }
            if (--e->timer == 0) {
                e->state = BS_BURST;
                e->timer = BURST_TICKS;
            }
            break;
        }
        case BS_REST:
            if (--e->timer == 0) {
                e->state = BS_DRIFT;
                e->timer = 66 - m * 16;
            }
            break;
        default:
            break;
    }
}

void boss_draw(Actor* e) {
    /* Keep the tell and committed charge visible through hit flashes.
       Apply the death tremor to the sprite alone, leaving the drop fixed. */
    s32 x = e->x;
    u8 iframes = e->iframes;
    if (e->state != BS_IDLE && e->state != BS_DRIFT && e->state != BS_REST)
        e->iframes = 0;
    if (e->state == BS_DIE)
        e->x += (gFrame & 2) ? Q16(1) : -Q16(1);
#if BART_ENEMY_VARIANT
    const SpriteSheet* sheet = &sheets[SHEET_BOSS];
    u8 pose = e->frame;
    if (pose != sBossUploadedFrame) {
        vram_queue(sheet->tiles + pose * sheet->frame_tiles * 16,
                   OBJ_TILE(sBossTile), sheet->frame_tiles * 32);
        sBossUploadedFrame = pose;
    }
    e->frame = 0;
    actor_draw(e);
    e->frame = pose;
#else
    actor_draw(e);
#endif
    e->x = x;
    e->iframes = iframes;
}

/* Study art communicates existing phases; it never changes their timers,
   projectiles, hitbox or vulnerability. The draw caller restores AI frame. */
u8 boss_presentation_frame(const Actor* e) {
#if BART_ENEMY_VARIANT
    int phase = (gFrame >> 3) & 1;
    if (e->state == BS_DIE)
        return phase ? F_BOSS_DYING2 : F_BOSS_DYING1;
    if (e->state == BS_AIM)
        return phase ? F_BOSS_CHARGE2 : F_BOSS_CHARGE1;
    if (e->state == BS_BURST)
        return e->timer > RELEASE_TICKS ? (phase ? F_BOSS_CHARGE2 : F_BOSS_CHARGE1)
                             : (phase ? F_BOSS_RELEASE2 : F_BOSS_RELEASE1);
    if (e->state == BS_SPAWN)
        return phase ? F_BOSS_SPAWN2 : F_BOSS_SPAWN1;
    if (e->state == BS_LUNGE)
        return phase ? F_BOSS_LUNGE2 : F_BOSS_LUNGE1;
#endif
    return e->frame;
}

/* called when hp reaches 0: start dying */
void boss_defeated(Actor* e) {
    e->state = BS_DIE;
    e->timer2 = 0;
    e->kb_timer = 0;
    gGame.kills++;
    /* Bloom may leave during the final animation. Re-entry must already
       restore the Grail instead of respawning the Heart. */
    gWorld.cells[gWorld.goal].flags |= CF_CLEARED;
    e->flags &= ~(AF_HURTS | AF_HITTABLE);
    /* The last hit ends the fight. Stray spores and summoned beetles
       cannot kill Bloom during the two-second death animation. */
    for (int i = 1; i < ACTOR_MAX; i++) {
        Actor* a = &gActors[i];
        if (a->kind == AK_PROJ && a->type == PJ_SPORE)
            actor_free(a);
        else if (a->kind == AK_ENEMY && a != e)
            enemy_kill(a);
    }
    /* Leaving the arena unloads the death animation, so commit now. */
    save_write();
    bgm_stop();
    sfx_play(SFX_WIN);
}

/* After the death sequence, drop the Grail. */
static void boss_died(Actor* e) {
    int px = PX(e->x), py = PX(e->y);
    int i;
    for (i = 0; i < 6; i++)
        fx_spawn(FX_BLAST, px - 24 + rand_range(48), py - 24 + rand_range(40));
    actor_free(e);
    /* Prefer just below the death point. The Heart's own footprint is a
       safe second choice against a southern obstacle. The reserved center
       matches the cleared-room placement on a later visit. */
    if (!actor_feet_box_solid(gPlayer, px, py + 8)) {
        py += 8;
    } else if (actor_feet_box_solid(gPlayer, px, py)) {
        px = gSpots.boss.x * 16 + 16;
        py = gSpots.boss.y * 16 + 24;
    }
    pickup_spawn(PK_GRAIL, px, py);
}
