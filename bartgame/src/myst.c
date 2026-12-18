/* BARTGAME: the mystery rooms. A cave, a hollow or a thicket of one of
   three sizes, built from the cell's mystery, holding one event:

     POTS      a marked pot releases a reward chest
     CHEST     a floor latch opens the chest
     NPC       a stranger who sells a piece of heart for ten gilt
     FAIRY     a spring that fills the hearts
     WAVES     the way out shuts; two or three waves of monsters, then a chest
     SURVIVE   the way out shuts; monsters come for a while, then a chest
     MINIBOSS  the way out shuts; a knight captain and his beetles, then a chest
     SWITCHES  step on every stone plate, then a chest
     TORCHES   light every censer with the lamp, then a chest
     BOULDERS  lift every boulder (the gauntlet), then a chest

   The small rooms draw the quiet kinds and the gauntlets; the miniboss,
   the plates, the censers and the boulders need the floor of a medium or
   large room. Censers and boulders stand on grass, so they live in
   thickets. */
#include "gba.h"
#include "video.h"
#include "util.h"
#include "room.h"
#include "chambers.h"
#include "actor.h"
#include "player.h"
#include "sound.h"
#include "text.h"
#include "world.h"
#include "enemy.h"
#include "objects.h"
#include "npc.h"
#include "react.h"
#include "game.h"
#include "myst.h"
#include "journal.h"
#include "trading_cards.h"

/* a style's tiles: its wall, the wall's face along the top and crown
   along the bottom, its floors, the floor's edges by the walls beside it
   (edge + bits - 1; 1 N, 2 E, 4 S, 8 W) and its things. The art pack
   draws the crown as the wall and the edges as the floor. */
typedef struct {
    u16 wall, face, crown, floor0, floor1, edge, prop, glow, exit, fsw, flift, fchest;
} Style;
static const Style kStyle[3] = {
    { MT_CAVE_WALL, MT_CAVE_FACE, MT_CAVE_CROWN, MT_CAVE_FLOOR0, MT_CAVE_FLOOR1, MT_CAVE_EDGE_1, MT_CAVE_PROP, MT_CAVE_GLOW, MT_CAVE_EXIT,
      MT_CAVE_FLOOR_SWITCH, MT_CAVE_FLOOR_LIFT, MT_CAVE_FLOOR_CHEST },
    { MT_HOLLOW_WALL, MT_HOLLOW_FACE, MT_HOLLOW_CROWN, MT_HOLLOW_FLOOR0, MT_HOLLOW_FLOOR1, MT_HOLLOW_EDGE_1, MT_HOLLOW_PROP, MT_HOLLOW_GLOW, MT_HOLLOW_EXIT,
      MT_HOLLOW_FLOOR_SWITCH, MT_HOLLOW_FLOOR_LIFT, MT_HOLLOW_FLOOR_CHEST },
    { MT_THICKET_WALL, MT_THICKET_FACE, MT_THICKET_CROWN, MT_THICKET_FLOOR0, MT_THICKET_FLOOR1, MT_THICKET_EDGE_1, MT_THICKET_PROP, MT_THICKET_GLOW, MT_THICKET_EXIT,
      MT_THICKET_FLOOR_SWITCH, MT_THICKET_FLOOR_LIFT, MT_THICKET_FLOOR_CHEST },
};
static const u8 kSize[3][2] = { { 12, 9 }, { 15, 11 }, { 20, 14 } };

static Rng sR;
static int sCell, sKind, sSize, sStyle, sW, sH;
static int sPhase, sTimer, sWave, sCount, sTotal, sProgress;
static u8 sPrizeX, sPrizeY;
static bool8 sDoorShut, sBriefing;

static int cx(void) { return sW / 2; }
static int cy(void) { return sH / 2; }
static u8 flags(void) { return gWorld.myst_flags[sCell]; }
bool8 myst_done(void) { return (flags() & MF_DONE) != 0; }
int myst_kind(void) { return sKind; }

void myst_censer_pos(int i, int* tx, int* ty) {
    *tx = cx() + (i - 1) * 3;
    *ty = i == 1 ? MAX(2, cy() - 3) : cy();
}

static int clue_x(void) { return cx() - 2; }
static int clue_y(void) { return sH - 3; }
static int reward_y(void) { return sKind == MK_TORCHES ? cy() + 2 : cy(); }

static int wave_count(void) { return 2 + (sSize == MS_LARGE); }

static int progress_slots(void) {
    if (sKind == MK_WAVES) return wave_count();
    if (sKind == MK_CHEST || sKind == MK_POTS || sKind == MK_MINIBOSS) return 1;
    if (sKind == MK_SWITCHES) return sSize == MS_SMALL ? 3 : 4;
    if (sKind == MK_BOULDERS) return sSize == MS_LARGE ? 4 : 3;
    if (sKind == MK_TORCHES) return 3;
    return sKind == MK_SURVIVE ? 4 : 0;
}

static void show_progress(int count) {
    int slots = progress_slots();
    count = MIN(count, slots);
    for (int i = sProgress; i < count; i++)
        room_change_overlay(cx() - 1 + i, clue_y(), MT_MYST_PROGRESS_LIT);
    sProgress = count;
}

static const char* clue_text(void) {
    if (myst_done())
        return "The chest's gift has been claimed.";
    if (flags() & MF_WON)
        return "The chest is ready. Walk up to its front to open it.";
    switch (sKind) {
        case MK_POTS:
            return "Find the jar with the bright seal. Face it and press R to lift it. That reveals the chest.";
        case MK_CHEST:
            return "The chest is locked. Stand on its brass floor latch, then walk up to the chest from below.";
        case MK_NPC:
            return "Press A near the keeper. A piece of heart costs ten gilt.";
        case MK_FAIRY:
            return "Stand in the spring. Its water restores your hearts.";
        case MK_WAVES:
            if (gWorld.cells[sCell].role == ROLE_KEYITEM)
                return "Defeat both waves with your sword. Each lights a seal. Open the chest for the Grail Lamp.";
            return sSize == MS_LARGE ? "Defeat all three waves. Each lights one seal and the last opens the exit." :
                                      "Defeat both waves. Each lights one seal and the last opens the exit.";
        case MK_SURVIVE:
            return "Stay alive while the four seals light. Roll past the attacks. The last seal opens the exit.";
        case MK_MINIBOSS:
            if (gWorld.cells[sCell].role == ROLE_KEYITEM)
                return "Defeat the captain and its guards. Dodge its windup, then strike as it recovers. The chest holds the Petal Cloak.";
            return "Defeat the captain and its guards. Dodge its windup, then strike as it recovers. The chest appears when all three fall.";
        case MK_SWITCHES:
            if (gWorld.cells[sCell].role == ROLE_KEYITEM)
                return "Stand on every raised brass plate. Each stays down. Open the chest for the Blightseeds.";
            return "Stand on every raised brass plate. Each stays down. The last plate reveals the chest.";
        case MK_TORCHES:
            return "Find three hollow sparks. Face each censer with the Grail Lamp or aim the Fire Rod.|The last flame reveals a chest. The Forest wave trial holds the Lamp.";
        case MK_BOULDERS:
            return (gPl.items & ITEM_GAUNTLET)
                ? "Face each heavy stone and press R to lift it. Throw it away with R again. Lift them all to reveal the chest."
                : "You need the Root Gauntlet from a Forest chest. Come back with it and lift each heavy stone with R.";
        default: return "The passage behind you leads back to the Forest.";
    }
}

/* the plain floor at (x, y): shaded toward the walls it lies beside */
static int edge_bits(int x, int y) {
    return (y == 2 ? 1 : 0) | (x == sW - 2 ? 2 : 0) | (y == sH - 2 ? 4 : 0) | (x == 1 ? 8 : 0);
}

u16 myst_ground(int x, int y) {
    const Style* st = &kStyle[sStyle];
    int b = edge_bits(x, y);
    return b ? st->edge + b - 1 : st->floor0;
}

static bool8 is_open_floor(int x, int y) {
    return x >= 1 && y >= 2 && x <= sW - 2 && y <= sH - 2 && room_type(x, y) == TT_FLOOR && room_get_overlay(x, y) == MT_NONE;
}

/* the lane from the way out up to the middle stays clear */
static bool8 in_lane(int x, int y) {
    return x >= cx() - 2 && x <= cx() + 1 && y >= sH - 4;
}

static void set_door(bool8 shut) {
    const Style* st = &kStyle[sStyle];
    sDoorShut = shut;
    room_change(cx() - 1, sH - 1, shut ? st->crown : st->exit);
    room_change(cx(), sH - 1, shut ? st->crown : st->exit);
    room_change_overlay(cx() - 1, sH - 1, shut ? MT_MYST_EXIT_GRATE : MT_NONE);
    room_change_overlay(cx(), sH - 1, shut ? MT_MYST_EXIT_GRATE : MT_NONE);
}

static void place_chest(int x, int y, bool8 open) {
    const Style* st = &kStyle[sStyle];
    room_change(x, y, open ? myst_ground(x, y) : st->fchest);
    room_change_overlay(x, y, open ? MT_MYST_CHEST_OPEN : MT_MYST_CHEST);
}

void myst_build(int cell) {
    u8 m = gWorld.myst[cell];
    const Style* st;
    int x, y, i;
    bool8 done = (gWorld.myst_flags[cell] & MF_DONE) != 0;
    bool8 won = (gWorld.myst_flags[cell] & MF_WON) != 0;
    bool8 resolved = done || won;
    sCell = cell;
    sKind = MYST_KIND(m);
    sSize = MYST_SIZE(m);
    sStyle = MYST_STYLE(m);
    st = &kStyle[sStyle];
    sW = kSize[sSize][0];
    sH = kSize[sSize][1];
    rng_seed(&sR, hash32(gWorld.seed, cell * 131 + 7));
    sPhase = sTimer = sWave = sCount = sTotal = sProgress = 0;
    sBriefing = !done && !won && !(gWorld.myst_flags[cell] & MF_SEEN);
    int layout = sKind==MK_FAIRY ? CH_POOL :
                 (sKind==MK_WAVES || sKind==MK_SURVIVE || sKind==MK_MINIBOSS) && sSize!=MS_SMALL ?
                 CH_ARENA : CH_ALTAR;
    chamber_begin(sStyle,layout,hash32(gWorld.seed,cell));
    room_clear(sW, sH, st->wall);
    for (y = 0; y < sH; y++)
        for (x = 0; x < sW; x++) {
            room_set_overlay(x, y, MT_NONE);
            if (x >= 1 && x <= sW - 2 && y >= 2 && y <= sH - 2)
                room_set(x, y, edge_bits(x, y) ? myst_ground(x, y) : (rng_range(&sR, 14) == 0) ? st->floor1 : st->floor0);
            else if (y == 1 && x >= 1 && x <= sW - 2)
                room_set(x, y, st->face);
            else if (y == sH - 1 && x >= 1 && x <= sW - 2)
                room_set(x, y, st->crown);
        }
    /* Furnished side alcoves frame the interactive floor. Keeping the
       supports on the perimeter leaves two routes past the central prize. */
    for (i = 0; i < 2; i++) {
        x = i ? sW - 2 : 1;
        room_set(x, 3, st->prop);
        room_set(x, 4, st->glow);
        if (sSize != MS_SMALL) {
            room_set(x, sH - 4, st->prop);
            room_set(x, sH - 5, st->glow);
        }
    }
    const int slots = progress_slots();
    room_set_overlay(clue_x(), clue_y(), MT_MYST_LECTERN);
    for (i = 0; i < slots; i++)
        room_set_overlay(cx() - 1 + i, clue_y(),
                         (won || done) ? MT_MYST_PROGRESS_LIT : MT_MYST_PROGRESS_DARK);
    if (slots && !won && !done)
        room_set_overlay(cx(), reward_y(), MT_MYST_REWARD_DAIS);
    /* the event's furniture */
    switch (sKind) {
        case MK_POTS: {
            static const s8 at[6][2] = { { -3, -2 }, { 0, -2 }, { 3, -2 }, { -3, 2 }, { 0, 2 }, { 3, 2 } };
            int prize = rng_range(&sR, 6);
            for (i = 0; i < 6; i++) {
                x = cx() + at[i][0];
                y = cy() + at[i][1];
                if (x < 1 || x > sW - 2 || y < 2 || y > sH - 2)
                    continue;
                if (resolved)
                    continue;
                room_set(x, y, st->flift);
                room_set_overlay(x, y, i == prize ? MT_MYST_SEALED_POT : MT_MYST_POT);
                if (i == prize) {
                    sPrizeX = x;
                    sPrizeY = y;
                }
            }
            break;
        }
        case MK_CHEST:
            if (!resolved) {
                room_set(cx(), cy(), st->fchest);
                room_set_overlay(cx(), cy(), MT_MYST_LATCHED_CHEST);
                room_set(cx() + 2, cy() + 1, st->fsw);
            }
            room_set_overlay(cx() + 2, cy() + 1, resolved ? MT_MYST_SWITCH_DOWN : MT_MYST_SWITCH);
            sTotal = 1;
            break;
        case MK_FAIRY:
            room_set_overlay(cx(), cy(), MT_MYST_SPRING); /* the spring is drawn over the floor */
            break;
        case MK_SWITCHES: {
            static const s8 at[4][2] = { { 3, 1 }, { -3, 1 }, { 3, -3 }, { -3, -3 } };
            sTotal = (sSize == MS_SMALL) ? 3 : 4;
            for (i = 0; i < sTotal; i++) {
                x = cx() + at[i][0];
                y = cy() + at[i][1];
                if (y < 2)
                    y = 2;
                room_set(x, y, resolved ? myst_ground(x, y) : st->fsw);
                room_set_overlay(x, y, resolved ? MT_MYST_SWITCH_DOWN : MT_MYST_SWITCH);
            }
            break;
        }
        case MK_TORCHES: {
            sTotal = 3;
            for (i = 0; i < sTotal; i++) {
                myst_censer_pos(i, &x, &y);
                bool8 lit = resolved || (flags() & MF_CENSER(i));
                room_set(x, y, lit ? MT_TORCH_LIT : MT_TORCH);
                if (lit)
                    room_set_overlay(cx() - 1 + sProgress++, clue_y(), MT_MYST_PROGRESS_LIT);
            }
            break;
        }
        case MK_BOULDERS: {
            static const s8 at[4][2] = { { -3, -2 }, { 3, -2 }, { -3, 2 }, { 3, 2 } };
            sTotal = (sSize == MS_LARGE) ? 4 : 3;
            for (i = 0; i < sTotal; i++)
                if (!resolved)
                    room_set(cx() + at[i][0], cy() + at[i][1], MT_BOULDER);
            break;
        }
        default:
            break;
    }
    if (resolved && slots)
        place_chest(cx(), reward_y(), done);
    /* Inlaid edges lead from the entry plaque to the objective without
       interrupting the running lanes or covering interactive overlays. */
    for (y = reward_y() + 1; y < sH - 1; y++) {
        if (is_open_floor(cx() - 1, y))
            room_set_overlay(cx() - 1, y, MT_MYST_AISLE_WEST);
        if (is_open_floor(cx(), y))
            room_set_overlay(cx(), y, MT_MYST_AISLE_EAST);
    }
    /* Optional gauntlets seal the exit. Required trials permit retreat and
       retry, so an unprepared player can return without forfeiting the run. */
    set_door(!done && !won && gWorld.cells[cell].role != ROLE_KEYITEM && (sKind == MK_WAVES || sKind == MK_SURVIVE || sKind == MK_MINIBOSS));
    room_render();
}

void myst_start_pos(int* px, int* py) {
    *px = cx() * 16;
    *py = (sH - 2) * 16 + 12;
}

/* Reject the entry lane, props and occupied floor before admitting a
   challenger. The exhaustive fallback avoids a lucky empty wave. */
static bool8 spawn_space(int x, int y, int radius) {
    int px = x * 16 + 8, py = y * 16 + 14;
    if (!is_open_floor(x, y) || in_lane(x, y) ||
        (ABS(px - PX(gPlayer->x)) < radius && ABS(py - PX(gPlayer->y)) < radius))
        return FALSE;
    for (int i = 1; i < ACTOR_MAX; i++) {
        const Actor* actor = &gActors[i];
        if (actor->kind == AK_ENEMY &&
            ABS(px - PX(actor->x)) < 14 && ABS(py - PX(actor->y)) < 14)
            return FALSE;
    }
    return TRUE;
}

static Actor* spawn_at(int type, int x, int y) {
    int px = x * 16 + 8, py = y * 16 + 14;
    Actor* actor = enemy_spawn(type, px, py);
    if (actor)
        fx_spawn(FX_PUFF, px, py - 8);
    return actor;
}

static Actor* spawn_one(int type) {
    for (int i = 0; i < 12; i++) {
        int x = 1 + rng_range(&sR, sW - 2), y = 2 + rng_range(&sR, sH - 3);
        if (spawn_space(x, y, 42))
            return spawn_at(type, x, y);
    }
    for (int y = 2; y < sH - 1; y++)
        for (int x = 1; x < sW - 1; x++)
            if (spawn_space(x, y, 28))
                return spawn_at(type, x, y);
    return NULL;
}

static int wave_type(int index) {
    const Cell* c = &gWorld.cells[sCell];
    return enemy_pick_type(c->theme, c->stage, hash32(gWorld.seed, sCell * 53 + sWave * 7 + index));
}

static void finish(void) {
    if (flags() & MF_WON)
        return;
    gWorld.myst_flags[sCell] |= MF_WON;
    sPhase = 9;
    show_progress(progress_slots());
    set_door(FALSE);
    place_chest(cx(), reward_y(), FALSE);
    fx_spawn(FX_SPARK, cx() * 16 + 8, reward_y() * 16 + 8);
    sfx_play(SFX_SECRET);
}

static void fight_wave(bool8 captain) {
    if (sPhase == 0) {
        if (++sTimer < 38)
            return;
        sPhase = 1;
        sTimer = 0;
        sCount = 0;
        sTotal = captain ? 3 : 2 + sSize + sWave;
    }
    if (sCount < sTotal) {
        int type = captain ? (sCount == 0 ? EN_KNIGHT : EN_BEETLE) : wave_type(sCount);
        Actor* enemy = spawn_one(type);
        if (enemy) {
            if (captain && sCount == 0) {
                enemy->hp = 20;
                enemy->damage = 4;
            }
            sCount++;
        }
        return;
    }
    if (enemies_alive() != 0) {
        sTimer = 0;
        return;
    }
    if (captain || ++sTimer >= 30) {
        sWave++;
        show_progress(sWave);
        if (captain || sWave >= wave_count())
            finish();
        else {
            sPhase = 0;
            sTimer = 12;
        }
    }
}

void myst_enter(void) {
    gWorld.myst_flags[sCell] |= MF_SEEN;
    sPhase = 0;
    sTimer = 0;
    sWave = 0;
    sCount = 0;
    if (sKind == MK_NPC)
        npc_spawn(NPC_STRANGER, cx() * 16 + 8, cy() * 16 + 14);
    if (myst_done() || (flags() & MF_WON))
        sPhase = 9;
}

static int survive_limit(void) {
    return (sSize == MS_SMALL) ? 15 * 60 : (sSize == MS_MEDIUM) ? 20 * 60 : 25 * 60;
}

void myst_update(void) {
    Actor* a = gPlayer;
    int i;
    if (sBriefing && a->state == PS_NORMAL) {
        sBriefing = FALSE;
        textbox_open(clue_text());
        return;
    }
    if (sPhase == 9) {
        /* the spring keeps giving */
        if (sKind == MK_FAIRY && room_get_overlay(PX(a->x) >> 4, (PX(a->y) - 4) >> 4) == MT_MYST_SPRING && gPl.hp < gPl.hp_max && (gFrame & 15) == 0) {
            player_heal(2);
            if ((gFrame & 31) == 0)
                sfx_play(SFX_HEART);
        }
        return;
    }
    switch (sKind) {
        case MK_WAVES:
            fight_wave(FALSE);
            break;
        case MK_SURVIVE:
            sTimer++;
            if ((sTimer % 90) == 30 && enemies_alive() < 3 + sSize)
                spawn_one(wave_type(sTimer / 90));
            show_progress(sTimer * 4 / survive_limit());
            if (sTimer >= survive_limit()) {
                for (i = 1; i < ACTOR_MAX; i++)
                    if (gActors[i].kind == AK_ENEMY)
                        enemy_kill(&gActors[i]);
                finish();
            }
            break;
        case MK_MINIBOSS:
            fight_wave(TRUE);
            break;
        case MK_CHEST:
        case MK_SWITCHES: {
            int tx = PX(a->x) >> 4, ty = (PX(a->y) - 4) >> 4;
            if (!a->z && a->state != PS_JUMP && a->state != PS_FALL &&
                room_get_overlay(tx, ty) == MT_MYST_SWITCH) {
                room_change_overlay(tx, ty, MT_MYST_SWITCH_DOWN);
                room_change(tx, ty, myst_ground(tx, ty));
                room_plate_press_feedback(tx * 16 + 8, ty * 16 + 8);
                show_progress(++sCount);
                if (sCount >= sTotal)
                    finish();
            }
            break;
        }
        case MK_TORCHES: {
            int left = room_torches_unlit();
            if (left == 0)
                finish();
            else if (sTotal - left > sProgress)
                show_progress(sTotal - left);
            break;
        }
        case MK_FAIRY: {
            int tx = PX(a->x) >> 4, ty = (PX(a->y) - 4) >> 4;
            if (room_get_overlay(tx, ty) == MT_MYST_SPRING && gPl.hp < gPl.hp_max) {
                player_heal(gPl.hp_max);
                sfx_play(SFX_HEART);
                fx_spawn(FX_SPARK, PX(a->x), PX(a->y) - 16);
                textbox_open("The water is kind. Every heart on the stalk beats full.");
                sPhase = 9;
            }
            break;
        }
        default:
            break;
    }
}

bool8 myst_try_interact(void) {
    int x = PX(gPlayer->x), y = PX(gPlayer->y) - 4;
    bool8 by_clue = ABS(x - (clue_x() * 16 + 8)) <= 16 && ABS(y - (clue_y() * 16 + 8)) <= 16;
    bool8 by_lock = sKind == MK_CHEST && !(flags() & (MF_WON | MF_DONE)) &&
                    ABS(x - (cx() * 16 + 8)) <= 18 && ABS(y - (reward_y() * 16 + 8)) <= 22;
    if (!by_clue && !by_lock)
        return FALSE;
    sBriefing = FALSE;
    textbox_open(clue_text());
    return TRUE;
}

static void give_prize(void) {
    if (gWorld.cells[sCell].role == ROLE_KEYITEM) {
        game_give_key_item(sCell);
        gWorld.myst_flags[sCell] |= MF_DONE;
        return;
    }
    switch (sSize) {
        case MS_SMALL:
            gPl.gilt += 10;
            textbox_open("Ten gilt, dusty, and a hush in the dark.");
            break;
        case MS_MEDIUM:
            player_heart_piece();
            textbox_open("A " INK_HIGH "piece of heart" INK_BASE ", warm in the cold. Four make a whole.");
            break;
        default:
            gPl.keys++;
            gPl.gilt += 20;
            textbox_open("A " INK_HIGH "small key" INK_BASE ", and twenty gilt beside it. Somewhere a lock remembers.");
            break;
    }
    if (gPl.gilt > 999)
        gPl.gilt = 999;
    journal_note_owned();
    gWorld.myst_flags[sCell] |= MF_DONE;
    trading_card_reward(CARD_REWARD_CHEST, AREA_MYST, sCell);
    sfx_play(SFX_CHEST);
}

void myst_chest_opened(int tx, int ty) {
    if (myst_done() || !(flags() & MF_WON) || tx != cx() || ty != reward_y() ||
        room_get_overlay(tx, ty) != MT_MYST_CHEST)
        return;
    room_change(tx, ty, myst_ground(tx, ty));
    room_change_overlay(tx, ty, MT_MYST_CHEST_OPEN);
    give_prize();
}

void myst_tile_cleared(int tx, int ty) {
    if (sPhase == 9 || myst_done())
        return;
    if (sKind == MK_TORCHES) {
        for (int i = 0; i < sTotal; i++) {
            int x, y;
            myst_censer_pos(i, &x, &y);
            if (x == tx && y == ty && room_get(x, y) == MT_TORCH_LIT)
                gWorld.myst_flags[sCell] |= MF_CENSER(i);
        }
    }
    if (sKind == MK_POTS && tx == sPrizeX && ty == sPrizeY)
        finish();
    if (sKind == MK_BOULDERS) {
        int x, y, left = 0;
        for (y = 0; y < sH; y++)
            for (x = 0; x < sW; x++)
                if (room_get(x, y) == MT_BOULDER)
                    left++;
        show_progress(sTotal - left);
        if (left == 0)
            finish();
    }
}

bool8 myst_stranger_trade(void) {
    if (myst_done() || gPl.gilt < 10)
        return FALSE;
    gPl.gilt -= 10;
    player_heart_piece();
    gWorld.myst_flags[sCell] |= MF_DONE;
    trading_card_reward(CARD_REWARD_EVENT, AREA_MYST, sCell);
    sfx_play(SFX_SECRET);
    return TRUE;
}
