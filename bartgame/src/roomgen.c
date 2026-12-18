/* BARTGAME: a forest room from a maze cell. Deterministic from the world
   seed and cell index, so returning with an item restores the same place.

   A coarse clearing/corridor plan reserves a connected route between the
   doors. Tile-scale ellipses soften the clearings; continuous meandering
   watersheds widen into pond basins; crossings extend to protected dry
   banks, and terraced ground has ramps and falls rather than random ledges.
   Shores, verges and path-edge families blend materials afterwards.

   A reserved route is distinct from its dirt artwork: grass can conceal
   one exit's lane, and a tempting dirt spur can lead to an optional pocket.
   Those pockets are walled glades with bomb, candle or cape access. They
   never contain mandatory progress. Required mouths, actors and objects
   are placed only on the entry component, and mandatory mouths have a
   deterministic fallback when random wall-face trials find nothing. */
#include "gba.h"
#include "util.h"
#include "room.h"
#include "world.h"
#include "roomgen.h"
#include "myst.h"
#include "react.h"
#include "room_shapes.h"
#if BART_FOREST_VARIANT == 32
#include "forest_paths.h"
#endif

RoomSpots gSpots;
static Rng sR;
static u8 sReach[FOREST_W * FOREST_H];

#define W FOREST_W
#define H FOREST_H

/* the carve mask: what a tile will be before it is dressed */
enum { M_WALL, M_FLOOR, M_WATER, M_BRIDGE_H, M_BRIDGE_V, M_LEDGE, M_RAMP, M_FALL };
static int sTerraceRow; /* the cliff's row, or -1 */
static u8 sMask[H][W];
/* the paths: which way they run where they run, and their middle line */
#define P_H 1
#define P_V 2
#define P_MID 4
#define P_BANK 16 /* dry bridge landing: never dressed with solids */
#define P_HIDDEN 8 /* a traversable lane whose worn trail has grown over */
static u8 sPath[H][W];
/* the room's trail (the blight's vein in a blighted room) and whether it
   is blighted, for the helpers that put ground down */
static u16 sTrail;
static bool8 sBlighted;
static u8 sStage;
static bool8 reached(int x, int y);
#if BART_FOREST_VARIANT == 32
/* Review telemetry only. Semantic room/save structures retain their ABI. */
u16 gForestCohesionInfo[16];
static u8 sCoWater[H][W] EWRAM_BSS;
enum { CO_GLADE, CO_BROOK, CO_POND, CO_HOLLOW, CO_RUIN, CO_HEART };
#endif
#if BART_FOREST_VARIANT >= 6
static u8 sEntryX,sEntryY;
#endif


/* ------------------------------------------------------------ helpers -- */
static bool8 inside(int x, int y) {
    return x >= 0 && y >= 0 && x < W && y < H;
}

/* the carvable part: the border stays, two rows thick on top so the
   wall's face shows under the canopy */
static bool8 interior(int x, int y) {
    return x >= 1 && y >= 2 && x <= W - 2 && y <= H - 2;
}

static u8 type_at(int x, int y) {
    return inside(x, y) ? room_type(x, y) : TT_SOLID;
}

static bool8 passable(int x, int y) {
    u8 t = type_at(x, y);
    return t == TT_FLOOR || t == TT_SLOW || t == TT_HURT || t == TT_THORN || t == TT_DOOR_OPEN || t == TT_STAIRS;
}

static bool8 watery(u8 m) {
    return m == M_WATER || m == M_FALL;
}

/* door opening tiles per side: two metatiles */
void roomgen_gate_tiles(int side, int* x0, int* y0, int* x1, int* y1) {
    switch (side) {
        case SIDE_N: *x0 = W / 2 - 1; *x1 = W / 2; *y0 = 1; *y1 = 1; break;
        case SIDE_S: *x0 = W / 2 - 1; *x1 = W / 2; *y0 = H - 1; *y1 = H - 1; break;
        case SIDE_E: *x0 = W - 1; *x1 = W - 1; *y0 = H / 2 - 1; *y1 = H / 2; break;
        default: *x0 = 0; *x1 = 0; *y0 = H / 2 - 1; *y1 = H / 2; break;
    }
}

/* where the player stands when arriving from a side, in pixels */
void roomgen_door_pos(int side, int* px, int* py) {
    switch (side) {
        case SIDE_N: *px = W * 8; *py = 2 * 16 + 20; break;
        case SIDE_S: *px = W * 8; *py = (H - 1) * 16 - 4; break;
        case SIDE_E: *px = (W - 1) * 16 - 6; *py = H * 8 + 8; break;
        default: *px = 1 * 16 + 6; *py = H * 8 + 8; break;
    }
}

/* Near a door, or in the lane a player walks along when entering: a
   chest there opens itself as the hero arrives, a torch there blocks the
   door. The lane is the four tiles wide the door is centred on, for the
   first six tiles into the room. */
static bool8 near_door(int x, int y) {
    int s, x0, y0, x1, y1;
    for (s = 0; s < 4; s++) {
        roomgen_gate_tiles(s, &x0, &y0, &x1, &y1);
        if (ABS(x - x0) <= 3 && ABS(y - y0) <= 3)
            return TRUE;
        if (ABS(x - x1) <= 3 && ABS(y - y1) <= 3)
            return TRUE;
    }
    if (x >= W / 2 - 2 && x <= W / 2 + 1 && (y <= 6 || y >= H - 7))
        return TRUE;
    if (y >= H / 2 - 2 && y <= H / 2 + 1 && (x <= 6 || x >= W - 7))
        return TRUE;
    return FALSE;
}

static bool8 is_floor(int x, int y) {
    return interior(x, y) && type_at(x, y) == TT_FLOOR && room_get_overlay(x, y) == MT_NONE;
}

/* plain ground, nothing drawn on it yet: the tiles the dressing may take */
static bool8 is_plain(int x, int y) {
    u16 t;
    if (!is_floor(x, y))
        return FALSE;
    t = room_get(x, y);
    if(sPath[y][x] & P_BANK) return FALSE;
    return t < MT_MOSS_FLOWERS2 || (t >= MT_BLIGHT_GROUND0 && t <= MT_BLIGHT_FLOOR) || t == MT_BLIGHT_FLOOR2 || t == MT_MOSS_SHADE ||
           (t >= MT_SHORE_1 && t <= MT_VERGE_F);
}

/* a w by h block of plain ground, away from the doors */
static bool8 fits_plain(int x, int y, int w, int h) {
    int dx, dy;
    for (dy = 0; dy < h; dy++)
        for (dx = 0; dx < w; dx++)
            if (!is_plain(x + dx, y + dy) || near_door(x + dx, y + dy))
                return FALSE;
    return TRUE;
}

/* a painting that spans tiles: base + i row-major on the ground */
static void stamp_ground(int x, int y, int w, int h, u16 base) {
    int dx, dy;
    for (dy = 0; dy < h; dy++)
        for (dx = 0; dx < w; dx++)
            room_set(x + dx, y + dy, base + dy * w + dx);
}

/* 3x3 of floor around (x,y) */
static bool8 clear3(int x, int y) {
    int dx, dy;
    for (dy = -1; dy <= 1; dy++)
        for (dx = -1; dx <= 1; dx++)
            if (!is_floor(x + dx, y + dy))
                return FALSE;
    return TRUE;
}

/* The visible portal rises almost three metatiles above its threshold.
   Keep its frame in existing canopy rather than painting it over a lane,
   another landmark or the top edge of the room. No collision is expanded. */
static bool8 mouth_frame_space(int mx, int my) {
    int x,y;
    if (mx < 2 || mx >= W-2 || my < 4 || my >= H-3)
        return FALSE;
    for (y=my-2;y<=my;y++) for (x=mx-1;x<=mx+1;x++) {
        u16 ov=room_get_overlay(x,y);
        if (sMask[y][x]!=M_WALL ||
            (ov!=MT_NONE && ov!=MT_SPARKLE && ov!=MT_SPARKLE_WHITE && ov!=MT_BLIGHT_MIST))
            return FALSE;
    }
    return TRUE;
}

/* Could a solid stand here without cutting the ground in two? The floor
   round it must form a single run round the ring of eight, so whatever
   went through this tile can go round it instead. */
static bool8 simple_spot(int x, int y) {
    static const s8 ring[8][2] = { { -1, -1 }, { 0, -1 }, { 1, -1 }, { 1, 0 }, { 1, 1 }, { 0, 1 }, { -1, 1 }, { -1, 0 } };
    int i, runs = 0, orth = 0;
    if (!is_floor(x, y) || near_door(x, y))
        return FALSE;
    for (i = 0; i < 8; i++) {
        bool8 f = is_floor(x + ring[i][0], y + ring[i][1]);
        bool8 g = is_floor(x + ring[(i + 1) & 7][0], y + ring[(i + 1) & 7][1]);
        if (f && !g)
            runs++;
        if ((i & 1) && f)
            orth++;
    }
    return runs == 1 && orth >= 1;
}

/* The same test for a w by h block: the floor round it must form a
   single run round its ring. */
static bool8 simple_block(int x, int y, int w, int h) {
    int ring[32][2], n = 0, i, runs = 0, any = 0;
    int rx0 = x - 1, ry0 = y - 1, rx1 = x + w, ry1 = y + h;
    for (i = rx0; i < rx1; i++) { ring[n][0] = i; ring[n][1] = ry0; n++; }
    for (i = ry0; i < ry1; i++) { ring[n][0] = rx1; ring[n][1] = i; n++; }
    for (i = rx1; i > rx0; i--) { ring[n][0] = i; ring[n][1] = ry1; n++; }
    for (i = ry1; i > ry0; i--) { ring[n][0] = rx0; ring[n][1] = i; n++; }
    for (i = 0; i < n; i++) {
        bool8 f = is_floor(ring[i][0], ring[i][1]);
        bool8 g = is_floor(ring[(i + 1) % n][0], ring[(i + 1) % n][1]);
        if (f && !g)
            runs++;
        if (f)
            any = 1;
    }
    return runs == 1 && any;
}

/* ------------------------------------------------------------ carving -- */
static void carve(int x, int y) {
    if (interior(x, y) && sMask[y][x] == M_WALL)
        sMask[y][x] = M_FLOOR;
}

/* ------------------------------------------------------------- chunks -- */
/* The room is planned on a grid of 3x3-tile chunks, ten across and
   seven down over the carvable part (x 1..30, y 2..22). Every chunk is
   a piece from a bank: forest, open ground, a path of some width running
   out of one side or more, water, a plank bridge, a cliff with or
   without its ramp. The plan is laid in strokes that span chunks, so a
   lake, a river, a cliff or a path is a shape and never a scatter of
   tiles, and the pieces along a stroke are chosen to meet: a path's
   band always holds the middle line, a bridge is the middle line over
   water, a cliff's ledge row is the chunk's last row with a landing
   forced under it. Then each chunk is expanded into the mask and the
   tile passes (shores, verges, trail edges, the canopy's faces) finish
   the seams. */
#define CW 10
#define CH 7
#define CX0 1
#define CY0 2
enum { K_FOREST, K_OPEN, K_PATH, K_WATER, K_BRIDGE, K_CLIFF, K_CLIFF_RAMP };
#define C_N 1
#define C_E 2
#define C_S 4
#define C_W 8
typedef struct {
    u8 kind;
    u8 conn;  /* C_*: the sides a path runs out of this chunk */
    u8 width; /* a path's: 1, 2 or 3 tiles */
    u8 shift; /* a two-wide band takes the middle and the low (0) or high (1) line */
    u8 lake;  /* water of a lake, else of a river */
} Chunk;
static Chunk sChunk[CH][CW];
typedef struct {
    s8 x, y, w, h;
} CRect;
static CRect sClear[4];
static int sClearCount;
static bool8 sWater;

static bool8 cinside(int cx, int cy) {
    return cx >= 0 && cy >= 0 && cx < CW && cy < CH;
}

static Chunk* chunk(int cx, int cy) {
    return &sChunk[cy][cx];
}

static u8 ckind(int cx, int cy) {
    return cinside(cx, cy) ? sChunk[cy][cx].kind : K_FOREST;
}

static bool8 cwatery(int cx, int cy) {
    u8 k = ckind(cx, cy);
    return k == K_WATER || k == K_BRIDGE;
}

/* a path runs out of this chunk by side (a C_* bit): forest becomes a
   path of some width, water a bridge, open ground keeps a trail */
static void cjoin(int cx, int cy, int side) {
    static const u8 widths[6] = { 1, 1, 2, 2, 2, 3 };
    Chunk* k = chunk(cx, cy);
    if (k->kind == K_FOREST) {
        k->kind = K_PATH;
        k->width = widths[rng_range(&sR, 6)];
        k->shift = rng_next(&sR) & 1;
    } else if (k->kind == K_WATER) {
        k->kind = K_BRIDGE;
    }
    k->conn |= side;
}

static void door_chunk(int cx, int cy, int conn) {
    Chunk* k = chunk(cx, cy);
    k->kind = K_PATH;
    k->width = 3;
    k->conn |= conn;
}

/* A winding path of chunks from a to b: mostly along the longer axis
   left, but wandering; over water it keeps its axis, so planks run
   straight. */
static void cpath(int x0, int y0, int x1, int y1) {
    int x = x0, y = y0, guard = 0, lock = -1;
    while ((x != x1 || y != y1) && guard++ < 100) {
        int ax = ABS(x1 - x), ay = ABS(y1 - y), nx = x, ny = y, s;
        bool8 horiz;
        if (lock == 0 && ax)
            horiz = TRUE;
        else if (lock == 1 && ay)
            horiz = FALSE;
        else if (ax == 0)
            horiz = FALSE;
        else if (ay == 0)
            horiz = TRUE;
        else
            horiz = (rng_range(&sR, 4) < 3) ? (ax >= ay) : (ax < ay);
        if (horiz)
            nx += (x1 > x) ? 1 : -1;
        else
            ny += (y1 > y) ? 1 : -1;
        s = horiz ? ((nx > x) ? 1 : 3) : ((ny > y) ? 2 : 0);
        cjoin(x, y, 1 << s);
        cjoin(nx, ny, 1 << ((s + 2) & 3));
        lock = cwatery(nx, ny) ? (horiz ? 0 : 1) : -1;
        x = nx;
        y = ny;
    }
}

/* a rectangle of chunks inside the forest's rim, over no other clearing */
static bool8 crect_free(int x, int y, int w, int h) {
    int i, j;
    if (x < 1 || y < 1 || x + w > CW - 1 || y + h > CH - 1)
        return FALSE;
    for (j = y; j < y + h; j++)
        for (i = x; i < x + w; i++)
            if (sChunk[j][i].kind != K_FOREST)
                return FALSE;
    return TRUE;
}

static void add_clearing(int x, int y, int w, int h) {
    int i, j;
    for (j = y; j < y + h; j++)
        for (i = x; i < x + w; i++)
            sChunk[j][i].kind = K_OPEN;
    sClear[sClearCount].x = x;
    sClear[sClearCount].y = y;
    sClear[sClearCount].w = w;
    sClear[sClearCount].h = h;
    sClearCount++;
}

/* A river one chunk wide meandering across the room, through open ground
   and under the trees where ground lies beside it. A path it meets must
   cross it, and does, on planks; a path running along it, or a cliff,
   sends the river elsewhere. */
static void river(bool8 vertical) {
    int tries;
    for (tries = 0; tries < 6; tries++) {
        int len = vertical ? CH : CW, i, ok = 1, lim = (vertical ? CW : CH) - 2;
        int pos = vertical ? 2 + rng_range(&sR, CW - 4) : 1 + rng_range(&sR, CH - 2);
        s8 at[CW];
        for (i = 0; i < len; i++) {
            if (i && (i & 1) == 0)
                pos += (int)rng_range(&sR, 3) - 1;
            pos = CLAMP(pos, 1, lim);
            at[i] = pos;
        }
        for (i = 0; i < len && ok; i++) {
            int cx = vertical ? at[i] : i, cy = vertical ? i : at[i];
            Chunk* k = chunk(cx, cy);
            if (k->kind == K_PATH || k->kind == K_BRIDGE) {
                int across = vertical ? (C_E | C_W) : (C_N | C_S), along = vertical ? (C_N | C_S) : (C_E | C_W);
                if (!(k->conn & across) || (k->conn & along))
                    ok = 0;
            } else if (k->kind == K_OPEN && (k->conn & (vertical ? (C_N | C_S) : (C_E | C_W)))) {
                ok = 0;
            } else if (k->kind == K_CLIFF || k->kind == K_CLIFF_RAMP) {
                ok = 0;
            }
        }
        if (!ok)
            continue;
        for (i = 0; i < len; i++) {
            int cx = vertical ? at[i] : i, cy = vertical ? i : at[i];
            Chunk* k = chunk(cx, cy);
            switch (k->kind) {
                case K_FOREST: {
                    u8 a = vertical ? ckind(cx - 1, cy) : ckind(cx, cy - 1);
                    u8 b = vertical ? ckind(cx + 1, cy) : ckind(cx, cy + 1);
                    if (a != K_FOREST || b != K_FOREST)
                        k->kind = K_WATER;
                    break;
                }
                case K_OPEN: k->kind = k->conn ? K_BRIDGE : K_WATER; break;
                case K_PATH: k->kind = K_BRIDGE; break;
                default: break;
            }
        }
        sWater = TRUE;
        return;
    }
}

/* A cliff across the room: along one row of chunks, open ground with
   ground under it ends in a ledge the hero drops from, and where a path
   runs down through it a ramp carries the path. A path running along the
   row, or water in it, sends the cliff to another row. */
static void terrace(void) {
    static const u8 rows[4] = { 1, 2, 4, 5 };
    int tries, cx;
    for (tries = 0; tries < 4; tries++) {
        int r = rows[rng_range(&sR, 4)], n = 0, ok = 1;
        for (cx = 0; cx < CW && ok; cx++) {
            Chunk* k = chunk(cx, r);
            u8 below = ckind(cx, r + 1);
            bool8 ground_below = (below == K_OPEN || below == K_PATH);
            if (k->kind == K_WATER || k->kind == K_BRIDGE)
                ok = 0;
            else if (k->kind == K_PATH && ((k->conn & (C_E | C_W)) || !ground_below))
                ok = 0;
            else if ((k->kind == K_OPEN || k->kind == K_PATH) && ground_below)
                n++;
        }
        if (!ok || n < 2)
            continue;
        for (cx = 0; cx < CW; cx++) {
            Chunk* k = chunk(cx, r);
            u8 below = ckind(cx, r + 1);
            if (below != K_OPEN && below != K_PATH)
                continue;
            if (k->kind == K_PATH)
                k->kind = K_CLIFF_RAMP;
            else if (k->kind == K_OPEN)
                k->kind = (k->conn & (C_N | C_S)) ? K_CLIFF_RAMP : K_CLIFF;
        }
        sTerraceRow = CY0 + r * 3 + 1;
        return;
    }
}

/* the plan: doors, clearings and their lakes, the paths between, then a
   river or a cliff */
static void plan(const Cell* c, bool8 arena, bool8 entry) {
    int s, i, nodes[4][2], nn = 0;
    memset(sChunk, 0, sizeof(sChunk));
    sClearCount = 0;
    sWater = FALSE;
    /* the doors: a landing three deep, the width of its two chunks */
    for (s = 0; s < 4; s++) {
        if (c->gate[s] == GATE_WALL)
            continue;
        if (s == SIDE_N) {
            door_chunk(4, 0, C_N | C_S); door_chunk(5, 0, C_N | C_S);
            nodes[nn][0] = 4 + (rng_next(&sR) & 1); nodes[nn][1] = 0;
        } else if (s == SIDE_S) {
            door_chunk(4, CH - 1, C_N | C_S); door_chunk(5, CH - 1, C_N | C_S);
            nodes[nn][0] = 4 + (rng_next(&sR) & 1); nodes[nn][1] = CH - 1;
        } else if (s == SIDE_E) {
            door_chunk(CW - 1, 3, C_E | C_W);
            nodes[nn][0] = CW - 1; nodes[nn][1] = 3;
        } else {
            door_chunk(0, 3, C_E | C_W);
            nodes[nn][0] = 0; nodes[nn][1] = 3;
        }
        nn++;
    }
    /* the clearings: rectangles of open chunks */
    if (arena) {
        add_clearing(1, 1, CW - 2, CH - 2);
    } else if (entry) {
        add_clearing(3, 2, 4, 3);
        {
            int x = (rng_next(&sR) & 1) ? 1 : CW - 3, y = 1 + rng_range(&sR, 2);
            if (crect_free(x, y, 2, 2))
                add_clearing(x, y, 2, 2);
        }
    } else {
        int want = 3 + rng_range(&sR, 2), tries;
        for (tries = 0; tries < 60 && sClearCount < want; tries++) {
            int w = 2 + rng_range(&sR, 2), h = 2 + rng_range(&sR, 2), x, y;
            if (sClearCount == 0 && (rng_next(&sR) & 1))
                w++;
            x = 1 + rng_range(&sR, CW - 1 - w);
            y = 1 + rng_range(&sR, CH - 1 - h);
            if (crect_free(x, y, w, h))
                add_clearing(x, y, w, h);
        }
        /* Profile32 fits one connected water landform after expansion. */
#if BART_FOREST_VARIANT != 32
        /* a lake in the heart of a wide clearing, a ring of ground round it */
        for (i = 0; i < sClearCount; i++) {
            CRect* r = &sClear[i];
            int ix, iy, iw, ih, x, y;
            if (r->w < 3 || !(c->arch == ARCH_POND || rng_range(&sR, 3) == 0))
                continue;
            ix = r->x + 1;
            iw = r->w - 2;
            if (r->h >= 3) {
                iy = r->y + 1;
                ih = r->h - 2;
            } else {
                iy = r->y;
                ih = r->h;
            }
            for (y = iy; y < iy + ih; y++)
                for (x = ix; x < ix + iw; x++) {
                    sChunk[y][x].kind = K_WATER;
                    sChunk[y][x].lake = 1;
                }
            sWater = TRUE;
        }
#endif
    }
    /* paths: each door to its nearest clearing, the clearings in a chain,
       one more link for a loop when there are three */
    for (i = 0; i < nn; i++) {
        int best = 0, bd = 1 << 30, k;
        for (k = 0; k < sClearCount; k++) {
            int d = ABS(nodes[i][0] - (sClear[k].x + sClear[k].w / 2)) + ABS(nodes[i][1] - (sClear[k].y + sClear[k].h / 2));
            if (d < bd) {
                bd = d;
                best = k;
            }
        }
        cpath(nodes[i][0], nodes[i][1], sClear[best].x + sClear[best].w / 2, sClear[best].y + sClear[best].h / 2);
    }
    for (i = 0; i + 1 < sClearCount; i++)
        cpath(sClear[i].x + sClear[i].w / 2, sClear[i].y + sClear[i].h / 2, sClear[i + 1].x + sClear[i + 1].w / 2, sClear[i + 1].y + sClear[i + 1].h / 2);
#if BART_FOREST_VARIANT != 32
    if (sClearCount >= 3 && (rng_next(&sR) & 1))
        cpath(sClear[0].x + sClear[0].w / 2, sClear[0].y + sClear[0].h / 2, sClear[2].x + sClear[2].w / 2, sClear[2].y + sClear[2].h / 2);
#endif
    /* here and there a path opens into a pocket of glade and closes again */
    {
        int cx, cy;
        for (cy = 1; cy < CH - 1; cy++)
            for (cx = 1; cx < CW - 1; cx++) {
                Chunk* k = chunk(cx, cy);
                if (k->kind == K_PATH && k->width < 3 && rng_range(&sR, 4) == 0)
                    k->kind = K_OPEN;
            }
    }
    /* a river, or a cliff: never both */
    /* Water is drawn as a continuous tile-scale watershed after expansion,
       so a river cannot break into disconnected three-tile squares. */
#if BART_FOREST_VARIANT != 32
    if (!arena && !entry && !sWater && (c->arch == ARCH_RUINS || c->arch == ARCH_BONEYARD || rng_range(&sR, 3) == 0))
        terrace();
#endif
}

/* does line i of three lie in a band of this width? the middle always does */
static bool8 in_band(int i, int w, int shift) {
    return w == 3 || i == 1 || (w == 2 && i == (shift ? 2 : 0));
}

/* every chunk into the mask: the kinds' shapes, the paths' bands and
   their middle lines as trails */
static void expand(void) {
    int cx, cy, dx, dy;
    for (cy = 0; cy < CH; cy++) {
        for (cx = 0; cx < CW; cx++) {
            Chunk* k = chunk(cx, cy);
            int ox = CX0 + cx * 3, oy = CY0 + cy * 3;
            int w = (k->kind == K_BRIDGE) ? 1 : k->width;
            for (dy = 0; dy < 3; dy++) {
                for (dx = 0; dx < 3; dx++) {
                    u8 m = M_WALL, p = 0;
                    bool8 ew = (k->conn & (C_E | C_W)) != 0, ns = (k->conn & (C_N | C_S)) != 0;
                    bool8 along_h = (dx == 1 || (dx == 0 && (k->conn & C_W)) || (dx == 2 && (k->conn & C_E)));
                    bool8 along_v = (dy == 1 || (dy == 0 && (k->conn & C_N)) || (dy == 2 && (k->conn & C_S)));
                    bool8 h = ew && in_band(dy, w, k->shift) && along_h;
                    bool8 v = ns && in_band(dx, w, k->shift) && along_v;
                    bool8 midh = ew && dy == 1 && along_h, midv = ns && dx == 1 && along_v;
                    switch (k->kind) {
                        case K_OPEN:
                            m = M_FLOOR;
                            if (midh || midv)
                                p = P_MID;
                            break;
                        case K_PATH:
                            if (h || v) {
                                m = M_FLOOR;
                                p = (h ? P_H : 0) | (v ? P_V : 0) | ((midh || midv) ? P_MID : 0);
                            }
                            break;
                        case K_WATER:
                            m = M_WATER;
                            break;
                        case K_BRIDGE:
                            m = midh ? M_BRIDGE_H : midv ? M_BRIDGE_V : M_WATER;
                            break;
                        case K_CLIFF:
                            m = (dy == 2) ? M_LEDGE : M_FLOOR;
                            if (midh && dy != 2)
                                p = P_MID;
                            break;
                        case K_CLIFF_RAMP:
                            m = (dy == 2) ? ((dx == 1) ? M_RAMP : M_LEDGE) : M_FLOOR;
                            if (dx == 1)
                                p = P_MID | P_V;
                            else if (midh && dy != 2)
                                p = P_MID;
                            break;
                        default:
                            break;
                    }
                    sMask[oy + dy][ox + dx] = m;
                    sPath[oy + dy][ox + dx] = p;
                }
            }
        }
    }
    /* a lake's corners are nicked round; the ground under a cliff is a
       landing the ledges drop onto */
    for (cy = 0; cy < CH; cy++) {
        for (cx = 0; cx < CW; cx++) {
            Chunk* k = chunk(cx, cy);
            int ox = CX0 + cx * 3, oy = CY0 + cy * 3;
            if (k->kind == K_WATER && k->lake) {
                bool8 n = cwatery(cx, cy - 1), e = cwatery(cx + 1, cy), s = cwatery(cx, cy + 1), w = cwatery(cx - 1, cy);
                if (!n && !w) sMask[oy][ox] = M_FLOOR;
                if (!n && !e) sMask[oy][ox + 2] = M_FLOOR;
                if (!s && !w) sMask[oy + 2][ox] = M_FLOOR;
                if (!s && !e) sMask[oy + 2][ox + 2] = M_FLOOR;
            }
            if ((k->kind == K_CLIFF || k->kind == K_CLIFF_RAMP) && cy + 1 < CH)
                for (dx = 0; dx < 3; dx++)
                    if (sMask[oy + 3][ox + dx] == M_WALL)
                        sMask[oy + 3][ox + dx] = M_FLOOR;
            /* a clearing's outer corners are rounded off by the trees,
               a path's bends are rounded in */
            if (k->kind == K_OPEN) {
                bool8 n = ckind(cx, cy - 1) == K_FOREST, e = ckind(cx + 1, cy) == K_FOREST;
                bool8 s = ckind(cx, cy + 1) == K_FOREST, w = ckind(cx - 1, cy) == K_FOREST;
                if (n && w && !sPath[oy][ox]) sMask[oy][ox] = M_WALL;
                if (n && e && !sPath[oy][ox + 2]) sMask[oy][ox + 2] = M_WALL;
                if (s && w && !sPath[oy + 2][ox]) sMask[oy + 2][ox] = M_WALL;
                if (s && e && !sPath[oy + 2][ox + 2]) sMask[oy + 2][ox + 2] = M_WALL;
            }
            if (k->kind == K_PATH && k->width < 3) {
                if ((k->conn & (C_N | C_E)) == (C_N | C_E)) sMask[oy][ox + 2] = M_FLOOR;
                if ((k->conn & (C_N | C_W)) == (C_N | C_W)) sMask[oy][ox] = M_FLOOR;
                if ((k->conn & (C_S | C_E)) == (C_S | C_E)) sMask[oy + 2][ox + 2] = M_FLOOR;
                if ((k->conn & (C_S | C_W)) == (C_S | C_W)) sMask[oy + 2][ox] = M_FLOOR;
            }
        }
    }
}

/* Organic clearings are the broad volumes of a landscape, not a grid of
   identical square rooms. Corridors keep their reserved middle line. */
static void shape_clearings(void) {
    int i, x, y;
    for (i = 0; i < sClearCount; i++) {
        CRect* r = &sClear[i];
        int cx = CX0 + r->x * 3 + r->w * 3 / 2;
        int cy = CY0 + r->y * 3 + r->h * 3 / 2;
        int rx = r->w * 3 / 2 + 1, ry = r->h * 3 / 2 + 1;
        for (y = MAX(2, cy - ry); y <= MIN(H - 2, cy + ry); y++) {
            for (x = MAX(1, cx - rx); x <= MIN(W - 2, cx + rx); x++) {
                int dx = x - cx, dy = y - cy;
                int d = dx * dx * ry * ry + dy * dy * rx * rx;
                int limit = rx * rx * ry * ry;
                if (sMask[y][x] == M_WALL && d < limit * 4 / 5)
                    sMask[y][x] = M_FLOOR;
                else if (sMask[y][x] == M_FLOOR && !(sPath[y][x] & P_MID) && d > limit &&
                         x >= CX0 + r->x * 3 && x < CX0 + (r->x + r->w) * 3 &&
                         y >= CY0 + r->y * 3 && y < CY0 + (r->y + r->h) * 3)
                    sMask[y][x] = M_WALL;
            }
        }
    }
}

#if BART_FOREST_VARIANT == 32
/* Real door corridors lie between the old chunk centerlines. Reserve them
   before fitting water, so an apparent perpendicular crossing can never
   become a long plank following the stream during the later entry pass. */
static void cohesion_reserve_doors(const Cell* c) {
    int s;
    for(s=0;s<4;s++)if(c->gate[s]!=GATE_WALL) {
        int x0,y0,x1,y1,k;
        roomgen_gate_tiles(s,&x0,&y0,&x1,&y1);
        for(k=1;k<=6;k++) {
            int dx=s==SIDE_W?k:s==SIDE_E?-k:0,dy=s==SIDE_N?k:s==SIDE_S?-k:0;
            int x=x0+dx,y=y0+dy;
            carve(x,y);
            if(interior(x,y))sPath[y][x]|=P_MID|((s==SIDE_N||s==SIDE_S)?P_V:P_H);
            x=x1+dx;y=y1+dy;carve(x,y);
            if(interior(x,y))sPath[y][x]|=P_MID|((s==SIDE_N||s==SIDE_S)?P_V:P_H);
        }
    }
}

/* A channel is one landform, not a collection of water stamps. A candidate
   must cross reserved paths perpendicularly, with existing dry land on both
   ends of every deck. The outer forest wall remains completely untouched. */
static bool8 cohesion_brook(int cell) {
    int attempt;
    for(attempt=0;attempt<36;attempt++) {
        u32 h=hash32(gWorld.seed,cell*917+attempt*71+3191);
        bool8 vertical=(h&1)!=0;
        int length=vertical?H-4:W-2,limit=vertical?W:H;
        static const s8 bend[24]={0,0,1,1,2,2,2,1,1,0,0,-1,-1,-2,-2,-2,-1,-1,0,0,1,1,1,0};
        int width=2+((h>>3)&1),base=5+(h>>6)%(limit-width-10);
        int i,j,crossings=0,ok=1;
        gForestCohesionInfo[11]++;
        memset(sCoWater,0,sizeof(sCoWater));
        for(i=0;i<length;i++) {
            int phase=i*24/length;
            int pos=CLAMP(base+bend[(phase+(h>>20))%24],3,limit-width-4);
            int broad=width+(phase>=8&&phase<=13?1:0);
            for(j=0;j<broad;j++) {
                int x=vertical?pos+j:i+1,y=vertical?i+2:pos+j;
                sCoWater[y][x]=1;
            }
        }
        for(i=2;i<H-1 && ok;i++)for(j=1;j<W-1 && ok;j++) {
            if(!sCoWater[i][j] || !(sPath[i][j]&P_MID))continue;
            int dx=vertical?1:0,dy=vertical?0:1;
            int along=vertical?P_V:P_H,across=vertical?P_H:P_V;
            /* Open chunks carry only P_MID: infer their actual centerline. */
            bool8 cross=(sPath[i][j]&across)!=0;
            bool8 follows=(sPath[i][j]&along)!=0;
            if(vertical) {
                cross|=(sPath[i][j-1]&P_MID) && (sPath[i][j+1]&P_MID);
                follows|=(sPath[i-1][j]&P_MID) && (sPath[i+1][j]&P_MID);
            } else {
                cross|=(sPath[i-1][j]&P_MID) && (sPath[i+1][j]&P_MID);
                follows|=(sPath[i][j-1]&P_MID) && (sPath[i][j+1]&P_MID);
            }
            if(!cross || follows){ok=0;break;}
            int sign;
            for(sign=-1;sign<=1;sign+=2) {
                int x=j,y=i;
                do{x+=dx*sign;y+=dy*sign;}while(interior(x,y)&&sCoWater[y][x]);
                if(!interior(x,y)||sMask[y][x]!=M_FLOOR){ok=0;break;}
            }
            crossings++;
        }
        if(!ok || !crossings)continue;
        for(i=2;i<H-1;i++)for(j=1;j<W-1;j++)if(sCoWater[i][j]) {
            if(sPath[i][j]&P_MID)
                sMask[i][j]=vertical?M_BRIDGE_H:M_BRIDGE_V;
            else sMask[i][j]=M_WATER;
        }
        sWater=TRUE;gForestCohesionInfo[1]=CO_BROOK;
        return TRUE;
    }
    return FALSE;
}

/* A closed pond sits beside the travel lane. Its ellipse is slightly
   unequal, and may tuck below the forest's edge, but never swallows a path
   or opens a room-boundary escape. No single-tile puddle is manufactured. */
static bool8 cohesion_pond(int cell) {
    int attempt;
    for(attempt=0;attempt<80;attempt++) {
        u32 h=hash32(gWorld.seed,cell*733+attempt*127+859);
        int rx=attempt<40?3:2,ry=2+((h>>4)&1);
        int cx=4+(h>>7)%(W-8),cy=5+(h>>13)%(H-10);
        int x,y,count=0,floor=0,ok=1;
        gForestCohesionInfo[11]++;
        memset(sCoWater,0,sizeof(sCoWater));
        for(y=cy-ry;y<=cy+ry;y++)for(x=cx-rx;x<=cx+rx;x++) {
            int dx=x-cx,dy=y-cy;
            if(dx*dx*ry*ry+dy*dy*rx*rx>rx*rx*ry*ry)continue;
            if(!interior(x,y)||near_door(x,y)||(sPath[y][x]&P_MID)) {ok=0;continue;}
            if(sMask[y][x]!=M_FLOOR && sMask[y][x]!=M_WALL){ok=0;continue;}
            sCoWater[y][x]=1;count++;floor+=sMask[y][x]==M_FLOOR;
        }
        if(!ok || count<13 || floor*4<count*3)continue;
        for(y=2;y<H-1;y++)for(x=1;x<W-1;x++)if(sCoWater[y][x])sMask[y][x]=M_WATER;
        sWater=TRUE;gForestCohesionInfo[1]=CO_POND;
        return TRUE;
    }
    return FALSE;
}

static void cohesion_landform(const Cell* c,bool8 arena,bool8 entry) {
    int cell=(int)(c-gWorld.cells);
    u32 h=hash32(gWorld.seed,cell*191+5099);
    int motif=arena?CO_HEART:c->arch==ARCH_RUINS?CO_RUIN:
              c->arch==ARCH_BONEYARD || (c->arch==ARCH_THICKET && c->stage)?CO_HOLLOW:CO_GLADE;
    memset(gForestCohesionInfo,0,sizeof(gForestCohesionInfo));
    gForestCohesionInfo[0]=1;gForestCohesionInfo[1]=motif;
    gForestCohesionInfo[13]=c->arch;gForestCohesionInfo[14]=c->stage;gForestCohesionInfo[15]=cell;
    cohesion_reserve_doors(c);
    if(arena || entry)return;
    if(c->arch==ARCH_POND || h%5<2) {
        if((h&8) && cohesion_brook(cell))return;
        if(cohesion_pond(cell))return;
        if(c->arch==ARCH_POND)cohesion_brook(cell);
    }
}

static u16 cohesion_floor(int x,int y) {
    u32 h=hash32(gWorld.seed,(x/3)*193+(y/3)*977+gForestCohesionInfo[15]*73);
    u32 fine=hash32(gWorld.seed,x*1297+y*487+gForestCohesionInfo[15]*31);
    if(sBlighted)return h%7==0 && fine%3==0?MT_BLIGHT_FLOOR2:MT_BLIGHT_FLOOR;
    return MT_MOSS0+((h%11==0||h%13==0)&&fine%3==0?1+(fine>>8)%2:0);
}
#endif

/* A river is one continuous band, two or three tiles wide, whose banks
   drift by at most one tile per row. Try orientations/locations that cross
   a path rather than run along it: every plank has land at both ends. */
static void watershed(const Cell* c, bool8 arena, bool8 entry) {
#if BART_FOREST_VARIANT == 32
    cohesion_landform(c,arena,entry);
#else
    int tries, i, j;
    if (arena || entry || sTerraceRow >= 0 ||
        (c->arch != ARCH_POND && hash32(gWorld.seed, c->dist + 719) % 4))
        return;
    for (tries = 0; tries < 12; tries++) {
        bool8 vertical = (hash32(gWorld.seed, c->dist * 17 + tries) & 1) != 0;
        int length = vertical ? H - 4 : W - 2;
        int limit = vertical ? W : H;
        int width = 2 + (tries & 1), ok = 1;
        int pos = 4 + hash32(gWorld.seed, c->dist * 43 + tries) % (limit - 9);
        s8 at[W];
        for (i = 0; i < length; i++) {
            if (i && i % 4 == 0)
                pos += (int)(hash32(gWorld.seed, tries * 997 + i * 31 + c->dist) % 3) - 1;
            pos = CLAMP(pos, 3, limit - width - 3);
            at[i] = pos;
            for (j = 0; j < width; j++) {
                int x = vertical ? pos + j : i + 1;
                int y = vertical ? i + 2 : pos + j;
                if (sMask[y][x] == M_LEDGE || sMask[y][x] == M_RAMP ||
                    ((sPath[y][x] & P_MID) && !(sPath[y][x] & (vertical ? P_H : P_V))))
                    ok = 0;
            }
        }
        if (!ok)
            continue;
        for (i = 0; i < length; i++) {
            for (j = 0; j < width; j++) {
                int x = vertical ? at[i] + j : i + 1;
                int y = vertical ? i + 2 : at[i] + j;
                if (sPath[y][x] & P_MID)
                    sMask[y][x] = vertical ? M_BRIDGE_H : M_BRIDGE_V;
                else
                    sMask[y][x] = M_WATER;
            }
        }
        if(c->arch==ARCH_POND) {
            int mid=length*2/3;
            int bx=vertical ? at[mid]+width/2 : mid+1;
            int by=vertical ? mid+2 : at[mid]+width/2;
            int x,y;
            for(y=MAX(3,by-3);y<=MIN(H-3,by+3);y++)
                for(x=MAX(2,bx-4);x<=MIN(W-3,bx+4);x++) {
                    int dx=x-bx,dy=y-by;
                    if(dx*dx*9+dy*dy*16>144 || (sPath[y][x]&P_MID) ||
                       sMask[y][x]==M_LEDGE || sMask[y][x]==M_RAMP) continue;
                    sMask[y][x]=M_WATER;
                }
        }
        sWater = TRUE;
        return;
    }
#endif
}

/* Trails are suggestions, not a graph overlay. Occasionally one arrival
   lane has been reclaimed by grass. A few fading sections suggest the
   route, but the dirt never reveals every junction. Physical floor and
   the reserved lane remain, so dressing cannot close the hidden route. */
static void trail_story(const Cell* c, bool8 arena, bool8 entry) {
    int x, y, side, active[4], n = 0;
    u32 clue = hash32(gWorld.seed, c->dist * 59 + c->arch * 13 + 881);
    if (arena || entry)
        return;
    for (side = 0; side < 4; side++)
        if (c->gate[side] != GATE_WALL)
            active[n++] = side;
    if (n < 2 || clue % 4 == 0)
        return;
    side = active[(clue >> 4) % n];
    for (y = 2; y < H - 1; y++)
        for (x = 1; x < W - 1; x++) {
            int d = side == SIDE_N ? y : side == SIDE_S ? H - 1 - y : side == SIDE_W ? x : W - 1 - x;
            if (d >= 2 && d < 9 && (sPath[y][x] & P_MID) && !(sPath[y][x] & P_BANK) && sMask[y][x] == M_FLOOR)
                sPath[y][x] |= P_HIDDEN;
        }
}

/* Finish every crossing as a bridge between real banks. The old chunk
   corners could leave a plank ending in water. Extend that same crossing
   axis through its channel, then reserve a dry landing against dressing. */
static void bridge_landings(void) {
    int x,y,dir;
    for(y=2;y<H-1;y++) for(x=1;x<W-1;x++) {
        u8 m=sMask[y][x];
        bool8 horizontal=m==M_BRIDGE_H;
        if(m!=M_BRIDGE_H && m!=M_BRIDGE_V) continue;
        for(dir=-1;dir<=1;dir+=2) {
            int dx=horizontal ? dir : 0,dy=horizontal ? 0 : dir;
            int tx=x+dx,ty=y+dy;
            while(interior(tx,ty) && (watery(sMask[ty][tx]) || sMask[ty][tx]==m)) {
                sMask[ty][tx]=m;
                sPath[ty][tx]|=P_MID|(horizontal ? P_H : P_V);
                tx+=dx;ty+=dy;
            }
            if(interior(tx,ty)) {
                if(sMask[ty][tx]==M_WALL || sMask[ty][tx]==M_LEDGE)
                    sMask[ty][tx]=M_FLOOR;
                sPath[ty][tx]|=P_MID|P_BANK|(horizontal ? P_H : P_V);
            }
        }
    }
}

#if BART_FOREST_VARIANT == 32
static u8 cohesion_uv(bool8 vertical,int u,int v) {
    return vertical?sMask[v][u]:sMask[u][v];
}

static void cohesion_uv_set(bool8 vertical,int u,int v,u8 mask,u8 path) {
    int x=vertical?u:v,y=vertical?v:u;
    sMask[y][x]=mask;sPath[y][x]=path;
}

/* Nearby parallel lanes share one crossing. Their dry banks connect to that
   deck before any furniture exists; this is a real route change, not wood
   painted over water to hide an unsafe or disconnected crossing. */
static void cohesion_join_crossings(void) {
    int axis;
    for(axis=0;axis<2;axis++) {
        bool8 vertical=axis!=0;
        int ulim=vertical?W:H,vlim=vertical?H:W,u,v;
        u8 deck=vertical?M_BRIDGE_V:M_BRIDGE_H;
        for(u=2;u<ulim-4;u++)for(v=3;v<vlim-3;v++) {
            if(cohesion_uv(vertical,u,v)!=deck || cohesion_uv(vertical,u,v-1)==deck)continue;
            int end=v,u2;
            while(end+1<vlim-2 && cohesion_uv(vertical,u,end+1)==deck)end++;
            for(u2=u+2;u2<=u+3 && u2<ulim-2;u2++) {
                int match=-1,j;
                for(j=v;j<=end;j++)if(cohesion_uv(vertical,u2,j)==deck){match=j;break;}
                if(match<0)continue;
                int a=match,b=match;
                while(a>2 && cohesion_uv(vertical,u2,a-1)==deck)a--;
                while(b<vlim-3 && cohesion_uv(vertical,u2,b+1)==deck)b++;
                int lo=MIN(v,a),hi=MAX(end,b),ok=1;
                if(lo<3 || hi>=vlim-3)continue;
                for(j=u;j<=u2;j++)
                    if(watery(cohesion_uv(vertical,j,lo-1)) || watery(cohesion_uv(vertical,j,hi+1)))ok=0;
                if(!ok)continue;
                for(j=a;j<=b;j++)cohesion_uv_set(vertical,u2,j,M_WATER,0);
                for(j=lo;j<=hi;j++)cohesion_uv_set(vertical,u,j,deck,P_MID|(vertical?P_V:P_H));
                for(j=u;j<=u2;j++) {
                    cohesion_uv_set(vertical,j,lo-1,M_FLOOR,P_BANK|P_MID|(vertical?P_H:P_V));
                    cohesion_uv_set(vertical,j,hi+1,M_FLOOR,P_BANK|P_MID|(vertical?P_H:P_V));
                }
                v=lo;end=hi;
            }
        }
    }
}
#endif

/* Water pours off the cliff: in a run of ledges four or more long, two
   ledges become a fall, a pool of water gathers on the high ground
   behind them and a churned pool on the low ground under them, as far
   as the ground allows. One or two a cliff. */
static void add_waterfalls(void) {
    int ty = sTerraceRow, made = 0, want = 1 + (int)(rng_next(&sR) & 1), guard = 0;
    if (ty < 0)
        return;
    while (made < want && guard++ < 30) {
        int fx = 2 + rng_range(&sR, W - 6), k, ok = 1, dy;
        for (k = -1; k <= 2; k++)
            if (sMask[ty + 1][fx + k] != M_LEDGE)
                ok = 0;
        if (!ok)
            continue;
        sMask[ty + 1][fx] = M_FALL;
        sMask[ty + 1][fx + 1] = M_FALL;
        for (k = 0; k < 2; k++) {
            if (sMask[ty][fx + k] == M_FLOOR && !(sPath[ty][fx + k] & P_MID))
                sMask[ty][fx + k] = M_WATER;
            for (dy = 2; dy <= 3; dy++) {
                if (ty + dy >= H - 1 || sMask[ty + dy][fx + k] != M_FLOOR || (sPath[ty + dy][fx + k] & P_MID))
                    break;
                sMask[ty + dy][fx + k] = M_WATER;
            }
        }
        made++;
    }
}

/* ----------------------------------------------------------- dressing -- */
/* The floor: mostly plain grass, so the sprites read; the blight, the
   flowers, the tall grass and the bones are accents. */
/* The grass and its accents. The blight shows in it by depth: none in
   the living wood, a stain here and there from the first stage on, and
   patches of stained ground in the sick rooms (lay_rot). */
static u16 moss_pick(int stage) {
    int r = rng_range(&sR, 40);
    if (r < 33)
        return MT_MOSS0 + rng_range(&sR, 3);
    if (r < 35)
        return stage ? ((r & 1) ? MT_MOSS_BLIGHT2 : MT_MOSS_BLIGHT) : MT_MOSS0 + (r & 1);
    if (r < 37)
        return MT_MOSS_FLOWERS;
    if (r < 38)
        return MT_MOSS_FLOWERS2;
    if (r < 39)
        return MT_TALL_GRASS;
    return MT_BONES;
}

/* The blighted rooms' floor: the blight floor, now and then pitted, its
   pits glowing; their trail is the vein. */
static u16 blight_pick(void) {
    return (rng_range(&sR, 8) == 0) ? MT_BLIGHT_FLOOR2 : MT_BLIGHT_FLOOR;
}

/* a free-standing tree: 2x3, crown on the overlay, trunks solid. Both
   trunks must stand without closing a way. */
static bool8 place_tree_kind(int x, int y, u16 crown, u16 trunk) {
    int dx, dy;
    u16 was;
    if (x < 1 || y < 2 || x + 1 > W - 2 || y + 2 > H - 2)
        return FALSE;
    for (dy = 0; dy < 2; dy++)
        for (dx = 0; dx < 2; dx++)
            if (!is_floor(x + dx, y + dy))
                return FALSE;
    if (!simple_spot(x, y + 2) || near_door(x + 1, y + 2))
        return FALSE;
    was = room_get(x, y + 2);
    room_set(x, y + 2, trunk);
    if (!simple_spot(x + 1, y + 2)) {
        room_set(x, y + 2, was);
        return FALSE;
    }
    room_set(x + 1, y + 2, trunk + 1);
    room_set_overlay(x, y, crown);
    room_set_overlay(x + 1, y, crown + 1);
    room_set_overlay(x, y + 1, crown + 2);
    room_set_overlay(x + 1, y + 1, crown + 3);
    return TRUE;
}

/* a living tree: one in three with a lantern hung in it */
static bool8 place_tree(int x, int y) {
    int roll=rng_range(&sR,12);
    if ((sStage==1 && roll==0) || (sStage==2 && roll<6))
        return place_tree_kind(x,y,MT_SICKTREE_0,MT_SICKTREE_4);
    if (roll<3) return place_tree_kind(x,y,MT_BIRCH_0,MT_BIRCH_4);
    if (roll<6) return place_tree_kind(x,y,MT_FIR_0,MT_FIR_4);
    if (roll<8) return place_tree_kind(x,y,MT_TREE2_0,MT_TREE2_4);
    return place_tree_kind(x,y,MT_TREE_TOP_NW,MT_TREE_TRUNK_W);
}

/* a tree of 3x4, a great tree or the blight's: a 3x3 crown on the
   overlay over anything, a row of roots on plain ground, the trunk solid
   where it closes no way */
static bool8 place_big_tree(int x, int y, u16 base) {
    int dx, dy;
    if (x < 1 || y < 2 || x + 2 > W - 2 || y + 3 > H - 2)
        return FALSE;
    for (dy = 0; dy < 3; dy++)
        for (dx = 0; dx < 3; dx++)
            if (room_get_overlay(x + dx, y + dy) != MT_NONE || near_door(x + dx, y + dy))
                return FALSE;
    if (!is_plain(x, y + 3) || !is_plain(x + 1, y + 3) || !is_plain(x + 2, y + 3) || !simple_spot(x + 1, y + 3))
        return FALSE;
    for (dy = 0; dy < 3; dy++)
        for (dx = 0; dx < 3; dx++)
            room_set_overlay(x + dx, y + dy, base + dy * 3 + dx);
    room_set(x, y + 3, base + 9);
    room_set(x + 1, y + 3, base + 10);
    room_set(x + 2, y + 3, base + 11);
    return TRUE;
}

static bool8 place_great_tree(int x, int y) {
    return place_big_tree(x, y, (rng_next(&sR) & 1) ? MT_GTREE2_0 : MT_GTREE_0);
}

/* n solid pieces of w by h on plain ground, each where it closes no way */
static void scatter_block(u16 base, int w, int h, int n, int tries) {
    int i;
    for (i = 0; i < tries && n > 0; i++) {
        int x = 2 + rng_range(&sR, W - 4 - w), y = 3 + rng_range(&sR, H - 5 - h);
        if (fits_plain(x, y, w, h) && simple_block(x, y, w, h)) {
            stamp_ground(x, y, w, h, base);
            n--;
        }
    }
}

/* n ground paintings of w by h on plain ground */
static void scatter_ground(u16 base, int w, int h, int n, int tries) {
    int i;
    for (i = 0; i < tries && n > 0; i++) {
        int x = 2 + rng_range(&sR, W - 4 - w), y = 3 + rng_range(&sR, H - 5 - h);
        if (fits_plain(x, y, w, h)) {
            stamp_ground(x, y, w, h, base);
            n--;
        }
    }
}

/* n rocks, each of one of three shapes: sunk in moss, buried flat,
   stacked */
static void scatter_rocks(int n, int tries) {
    static const u16 kinds[3] = { MT_ROCK, MT_ROCK2, MT_ROCK3 };
    int i;
    for (i = 0; i < tries && n > 0; i++) {
        int x = 2 + rng_range(&sR, W - 4), y = 3 + rng_range(&sR, H - 5);
        if (is_plain(x, y) && simple_spot(x, y)) {
            room_set(x, y, kinds[rng_range(&sR, 3)]);
            n--;
        }
    }
}

/* n solid things on the grass, each where it narrows a way but never
   closes one */
static void scatter_solid(u16 mt, int n, int tries) {
#if BART_FOREST_VARIANT >= 6
    /* Logs occupy the full two-cell body their artwork advertises. Existing
       fit/connectivity guards protect paths, pockets and event approaches. */
    if(mt==MT_LOG) {
        scatter_block(MT_HLOG_0,2,1,n,tries);
        return;
    }
#endif
    int i;
    for (i = 0; i < tries && n > 0; i++) {
        int x = 2 + rng_range(&sR, W - 4), y = 3 + rng_range(&sR, H - 5);
        if (is_plain(x, y) && simple_spot(x, y)) {
            room_set(x, y, mt);
            n--;
        }
    }
}

/* n ground accents on plain grass: the trail and the water keep */
static void scatter_floor(u16 mt, int n) {
    int i;
    for (i = 0; i < n; i++) {
        int x = 2 + rng_range(&sR, W - 4), y = 3 + rng_range(&sR, H - 5);
        if (is_plain(x, y))
            room_set(x, y, mt);
    }
}

/* The grass's edge at (x, y), or 0 where it meets only grass: a shore
   on the sides water lies (or a nick where it lies at a corner only); a
   verge on the sides the canopy stands or a cliff drops. */
static u16 grass_edge(int x, int y) {
    int wm, dm, xm;
    wm = (watery(sMask[y - 1][x]) ? 1 : 0) | (watery(sMask[y][x + 1]) ? 2 : 0) | (watery(sMask[y + 1][x]) ? 4 : 0) | (watery(sMask[y][x - 1]) ? 8 : 0);
    if (wm)
        return MT_SHORE_1 + wm - 1;
    dm = (watery(sMask[y - 1][x - 1]) ? 1 : 0) | (watery(sMask[y - 1][x + 1]) ? 2 : 0) | (watery(sMask[y + 1][x + 1]) ? 4 : 0) | (watery(sMask[y + 1][x - 1]) ? 8 : 0);
    if (dm)
        return MT_SHORE_C1 + dm - 1;
    xm = ((sMask[y - 1][x] == M_WALL || sMask[y - 1][x] == M_LEDGE) ? 1 : 0) | (sMask[y][x + 1] == M_WALL ? 2 : 0) |
         (sMask[y + 1][x] == M_WALL ? 4 : 0) | (sMask[y][x - 1] == M_WALL ? 8 : 0);
    return xm ? MT_VERGE_1 + xm - 1 : 0;
}

/* grass, or grass at an edge */
static bool8 grass_family(u16 t) {
    return t <= MT_MOSS_BLIGHT2 || (t >= MT_SHORE_1 && t <= MT_VERGE_F);
}

/* after the mask changed late (an alcove dug): the canopy's faces and
   crowns, and the grass's edges, drawn again round it */
static void refresh_edges(int x0, int y0, int x1, int y1) {
    int x, y;
    for (y = MAX(y0, 1); y <= MIN(y1, H - 2); y++)
        for (x = MAX(x0, 1); x <= MIN(x1, W - 2); x++) {
            u16 t = room_get(x, y);
            if (sMask[y][x] == M_WALL) {
                bool8 below = sMask[y + 1][x] != M_WALL && sMask[y + 1][x] != M_FALL;
                bool8 above = sMask[y - 1][x] != M_WALL && sMask[y - 1][x] != M_WATER;
                if (below)
                    room_set(x, y, sBlighted ? MT_BLIGHT_WALL : MT_CANOPY_S);
                else if (above)
                    room_set(x, y, sBlighted ? MT_CANOPY_BLIGHT : MT_CANOPY_N);
                else if (t == MT_CANOPY_S || t == MT_CANOPY_N || t == MT_BLIGHT_WALL)
                    room_set(x, y, sBlighted ? MT_CANOPY_BLIGHT : MT_CANOPY);
            } else if (!sBlighted && sMask[y][x] == M_FLOOR && !(sPath[y][x] & P_MID) && grass_family(t)) {
                u16 e = grass_edge(x, y);
                room_set(x, y, e ? e : MT_MOSS0 + ((x + y) % 3));
            }
        }
}

/* a pocket dug two tiles into the wall beside a path, a bush or a
   boulder across its mouth, a hoard inside */
static void dig_alcove(int cell) {
    static const s8 d[4][2] = { { 0, -1 }, { 0, 1 }, { -1, 0 }, { 1, 0 } };
    int i, kind = 1 + hash32(gWorld.seed, cell * 313 + 29) % 3;
    int length = kind == 3 ? 2 : 1;
    for (i = 0; i < 160; i++) {
        int x = 3 + rng_range(&sR, W - 6), y = 4 + rng_range(&sR, H - 8);
        int k = rng_range(&sR, 4), dx = d[k][0], dy = d[k][1];
        int ix = x + (length + 1) * dx, iy = y + (length + 1) * dy;
        int n, ok = 1;
        if (!is_plain(x,y) || !reached(x,y) || near_door(x,y) || !interior(ix,iy))
            continue;
        /* The neck and hoard are entirely in virgin canopy, and a wall
           encloses both flanks and the back: no free route round a gate. */
        for (n = 1; n <= length + 1; n++) {
            int tx=x+n*dx, ty=y+n*dy;
            if (!interior(tx,ty) || !inside(tx+dy,ty+dx) || !inside(tx-dy,ty-dx) ||
                sMask[ty][tx]!=M_WALL || type_at(tx,ty)!=TT_SOLID ||
                sMask[ty+dx][tx+dy]!=M_WALL || type_at(tx+dy,ty+dx)!=TT_SOLID ||
                sMask[ty-dx][tx-dy]!=M_WALL || type_at(tx-dy,ty-dx)!=TT_SOLID)
                ok=0;
        }
        if (!inside(ix+dx,iy+dy) || sMask[iy+dy][ix+dx]!=M_WALL || type_at(ix+dx,iy+dy)!=TT_SOLID)
            ok=0;
        if (!ok)
            continue;
        for (n=1;n<=length;n++) {
            int tx=x+n*dx,ty=y+n*dy;
            bool8 opened=(gWorld.cells[cell].opened & CELL_POCKET_OPEN)!=0;
            sMask[ty][tx]=M_FLOOR;
            room_set(tx,ty,kind==3 ? MT_PIT : opened ? sTrail : kind==1 ? MT_CRACK : MT_WEB);
            room_set_overlay(tx,ty,MT_NONE);
        }
        /* Where the forest is thick enough, the alcove opens into a
           two-by-two glade beyond its neck. Check its whole outer ring
           before opening it: an optional item never gains a free bypass. */
        {
            int sign=(hash32(gWorld.seed,cell*19)&1) ? 1 : -1;
            int px=dy*sign,py=dx*sign,a,b,wide=1;
            for(b=0;b<2;b++) for(a=0;a<2;a++) {
                int tx=ix+a*px+b*dx,ty=iy+a*py+b*dy,k2;
                if(!interior(tx,ty) || sMask[ty][tx]!=M_WALL || type_at(tx,ty)!=TT_SOLID) {wide=0;continue;}
                for(k2=0;k2<4;k2++) {
                    int nx=tx+d[k2][0],ny=ty+d[k2][1];
                    if(!inside(nx,ny)) {wide=0;continue;}
                    /* The one front edge is the intended gate neck. */
                    if(nx==ix-dx && ny==iy-dy) continue;
                    if(sMask[ny][nx]!=M_WALL || type_at(nx,ny)!=TT_SOLID) wide=0;
                }
            }
            if(wide) for(b=0;b<2;b++) for(a=0;a<2;a++) {
                int tx=ix+a*px+b*dx,ty=iy+a*py+b*dy;
                sMask[ty][tx]=M_FLOOR;
                room_set(tx,ty,sBlighted ? MT_BLIGHT_FLOOR : MT_MOSS0+(a+b)%3);
                room_set_overlay(tx,ty,MT_NONE);
            }
        }
        sMask[iy][ix]=M_FLOOR;
        room_set(ix,iy,sBlighted ? MT_BLIGHT_FLOOR : MT_MOSS0);
        room_set_overlay(ix,iy,(gWorld.cells[cell].opened & CELL_LOOTED) ? MT_NONE : MT_SPARKLE);
        /* The tempting dirt spur points into optional content, not
           necessarily to the next mandatory gate. The clue can mislead. */
        room_set(x,y,sTrail);
        for(n=1;n<=4;n++) {
            int tx=x-n*dx,ty=y-n*dy;
            if(!interior(tx,ty) || !is_floor(tx,ty)) break;
            if(sPath[ty][tx]&P_MID) {
                int j;
                for(j=1;j<n;j++) room_set(x-j*dx,y-j*dy,sTrail);
                break;
            }
        }
        gSpots.treasure.x=ix; gSpots.treasure.y=iy;
        gSpots.has_treasure=1;
        gSpots.pocket_gate.x=x+dx; gSpots.pocket_gate.y=y+dy;
        gSpots.pocket_kind=kind;
        refresh_edges(MIN(x,ix)-1,MIN(y,iy)-1,MAX(x,ix)+1,MAX(y,iy)+1);
        return;
    }
}

/* ------------------------------------------------- the chunk dressing -- */
/* What stands on open ground is laid by the chunk, as a designed piece:
   a tree, a ring of bushes, a fall of rocks, a ruined wall between its
   pillars, a colonnade, a hedge of thorns, two dead trees and their
   bones, a cluster of crystals, a lantern among flowers, a meadow, a
   clover patch, a hollow log by its stump, a great boulder, a tree on
   its rock, a fairy ring, a pool. Each thing checks it closes no way.
   Only what reads alone on a tile is still scattered alone: bushes,
   rocks, posts, stumps, logs, pillars, flowers and grass. */
enum { V_PLAIN, V_MEADOW, V_TREE, V_BUSHES, V_ROCKS, V_RUIN, V_COLONNADE, V_THORNS, V_DEAD, V_CRYSTAL,
       V_LANTERN, V_CLOVER, V_LOG, V_GBOULDER, V_TREEROCK, V_SHROOMRING, V_POOL };

/* plain ground that is not the trail and not a door's lane */
static bool8 plain_free(int x, int y) {
    return is_plain(x, y) && !(sPath[y][x] & P_MID) && !near_door(x, y);
}

static bool8 plain_block(int x, int y, int w, int h) {
    int dx, dy;
    for (dy = 0; dy < h; dy++)
        for (dx = 0; dx < w; dx++)
            if (!plain_free(x + dx, y + dy))
                return FALSE;
    return TRUE;
}

static void solid_at(int x, int y, u16 mt) {
    if (plain_free(x, y) && simple_spot(x, y))
        room_set(x, y, mt);
}

static void floor_at(int x, int y, u16 mt) {
    if (plain_free(x, y))
        room_set(x, y, mt);
}

static void block_at(int x, int y, int w, int h, u16 base, bool8 solid) {
    if (plain_block(x, y, w, h) && (!solid || simple_block(x, y, w, h)))
        stamp_ground(x, y, w, h, base);
}

static int pick_variant(const Cell* c, bool8 blighted) {
    int r = rng_range(&sR, 16);
    if (blighted)
        return r < 4 ? V_DEAD : r < 8 ? V_CRYSTAL : r < 10 ? V_POOL : r < 12 ? V_TREE : V_PLAIN;
    switch (c->arch) {
        case ARCH_GROVE: return r < 7 ? V_TREE : r < 9 ? V_LOG : r < 11 ? V_BUSHES : r < 12 ? V_TREEROCK : r < 13 ? V_CLOVER : V_PLAIN;
        case ARCH_RUINS: return r < 5 ? V_RUIN : r < 7 ? V_COLONNADE : r < 9 ? V_ROCKS : r < 11 ? V_TREE : r < 12 ? V_GBOULDER : V_PLAIN;
        case ARCH_THICKET: return r < 5 ? V_THORNS : r < 9 ? V_BUSHES : r < 11 ? V_TREE : r < 12 ? V_LOG : V_PLAIN;
        case ARCH_BONEYARD: return r < 5 ? V_DEAD : r < 7 ? V_POOL : r < 9 ? V_ROCKS : r < 10 ? V_TREE : r < 11 ? V_GBOULDER : V_PLAIN;
        case ARCH_POND: return r < 3 ? V_ROCKS : r < 5 ? V_LANTERN : r < 7 ? V_CLOVER : r < 9 ? V_TREE : r < 10 ? V_MEADOW : V_PLAIN;
        default:
            return r < 4 ? V_TREE : r < 6 ? V_BUSHES : r < 7 ? V_ROCKS : r < 8 ? V_LANTERN : r < 9 ? V_CLOVER : r < 10 ? V_LOG : r < 11 ? V_MEADOW : r < 12 ? V_GBOULDER : r < 13 ? V_TREEROCK : V_PLAIN;
    }
}

static void dress_chunk(int cx, int cy, int v, bool8 blighted) {
    static const u16 rocks[3] = { MT_ROCK, MT_ROCK2, MT_ROCK3 };
    int ox = CX0 + cx * 3, oy = CY0 + cy * 3, r = rng_range(&sR, 2);
    switch (v) {
        case V_MEADOW: block_at(ox, oy, 3, 3, MT_MEADOW_0, FALSE); break;
        case V_TREE:
            if (blighted)
                place_tree_kind(ox + r, oy, MT_BTREE_0, MT_BTREE_4);
            else
                place_tree(ox + r, oy);
            break;
        case V_BUSHES:
            solid_at(ox, oy, MT_BUSH); solid_at(ox + 2, oy + 1, MT_BUSH); solid_at(ox + 1, oy + 2, MT_BUSH);
            break;
        case V_ROCKS:
            solid_at(ox, oy, rocks[rng_range(&sR, 3)]); solid_at(ox + 2, oy + 1, rocks[rng_range(&sR, 3)]); solid_at(ox + 1, oy + 2, MT_ROCK_SMALL);
            break;
        case V_RUIN:
            solid_at(ox, oy, MT_PILLAR); solid_at(ox + 1, oy, MT_RUIN_WALL); solid_at(ox + 2, oy, MT_PILLAR);
            floor_at(ox, oy + 2, MT_MOSSY_STONE); floor_at(ox + 2, oy + 1, MT_MOSSY_STONE);
            break;
        case V_COLONNADE:
            solid_at(ox, oy, MT_PILLAR); solid_at(ox + 2, oy, MT_PILLAR); solid_at(ox, oy + 2, MT_PILLAR); solid_at(ox + 2, oy + 2, MT_PILLAR);
            floor_at(ox + 1, oy + 1, MT_MOSSY_STONE);
            break;
        case V_THORNS:
            if (r) {
                floor_at(ox, oy, MT_THORN); floor_at(ox + 1, oy, MT_THORN); floor_at(ox + 2, oy, MT_THORN);
            } else {
                floor_at(ox, oy, MT_THORN); floor_at(ox, oy + 1, MT_THORN); floor_at(ox, oy + 2, MT_THORN);
            }
            break;
        case V_DEAD:
            solid_at(ox, oy, MT_DEAD_TREE); solid_at(ox + 2, oy + 1, MT_DEAD_TREE);
            floor_at(ox + 1, oy + 2, blighted ? MT_BLIGHT_FLOOR2 : MT_BONES); floor_at(ox, oy + 2, blighted ? MT_BLIGHT_FLOOR : MT_BONES);
            break;
        case V_CRYSTAL:
            solid_at(ox + 1, oy, MT_BLIGHT_CRYSTAL); solid_at(ox, oy + 1, MT_BLIGHT_CRYSTAL); solid_at(ox + 2, oy + 1, MT_BLIGHT_CRYSTAL);
            floor_at(ox + 1, oy + 1, MT_BLIGHT_VEIN); floor_at(ox + 1, oy + 2, MT_BLIGHT_VEIN);
            break;
        case V_LANTERN:
            solid_at(ox + 1, oy + 1, MT_LANTERN_POST);
            floor_at(ox, oy, MT_MOSS_FLOWERS); floor_at(ox + 2, oy + 2, MT_MOSS_FLOWERS2);
            break;
        case V_CLOVER:
            block_at(ox + r, oy + r, 2, 2, MT_CLOVER_0, FALSE);
            floor_at(ox + 2 - r * 2, oy + 2 - r * 2, MT_MOSS_FLOWERS);
            break;
        case V_LOG:
            block_at(ox, oy + 1, 2, 1, MT_HLOG_0, TRUE);
            solid_at(ox + 2, oy, MT_STUMP);
            break;
        case V_GBOULDER: block_at(ox + r, oy + r, 2, 2, MT_GBOULDER_0, TRUE); break;
        case V_TREEROCK: block_at(ox + r, oy + r, 2, 2, MT_TREEROCK_0, TRUE); break;
        case V_SHROOMRING: block_at(ox + r, oy + r, 2, 2, MT_SHROOMRING_0, FALSE); break;
        case V_POOL:
            floor_at(ox + 1, oy + 1, MT_BLIGHT_POOL); floor_at(ox + 2, oy, blighted ? MT_BLIGHT_FLOOR2 : MT_BONES);
            break;
        default: break;
    }
}

/* Clusters follow shade and banks. A little litter in the clearing is
   deliberate; a random checkerboard of every possible prop is not. */
static void undergrowth(const Cell* c) {
    int patch;
    for(patch=0;patch<8;patch++) {
        int x=2+rng_range(&sR,W-4),y=3+rng_range(&sR,H-5),dx,dy;
        bool8 bank=watery(sMask[y][x-1]) || watery(sMask[y][x+1]) ||
                   sMask[y-1][x]==M_WALL || sMask[y+1][x]==M_WALL;
        if(!bank && patch>2) continue;
        for(dy=-1;dy<=1;dy++) for(dx=-1;dx<=1;dx++) {
            if(!plain_free(x+dx,y+dy) || (ABS(dx)+ABS(dy)>1 && (rng_next(&sR)&1))) continue;
            if(c->stage>=2 && rng_range(&sR,3)<c->stage-1)
                floor_at(x+dx,y+dy,MT_SICK_BONES);
            else
                floor_at(x+dx,y+dy,bank ? MT_FERN_PATCH : MT_LEAF_LITTER);
        }
    }
}

/* ------------------------------------------------------- reachability -- */
/* flood from (sx, sy) over passable tiles into sReach */
static void flood_reach(int sx, int sy) {
    static u16 q[W * H];
    int qh = 0, qt = 0;
    memset(sReach, 0, sizeof(sReach));
    if (!passable(sx, sy))
        return;
    sReach[sy * W + sx] = 1;
    q[qt++] = sy * W + sx;
    while (qh < qt) {
        int c = q[qh++];
        int x = c % W, y = c / W;
        static const s8 d[4][2] = { { 0, -1 }, { 1, 0 }, { 0, 1 }, { -1, 0 } };
        int i;
        for (i = 0; i < 4; i++) {
            int nx = x + d[i][0], ny = y + d[i][1];
            if (nx < 0 || ny < 0 || nx >= W || ny >= H)
                continue;
            if (sReach[ny * W + nx] || !passable(nx, ny))
                continue;
            sReach[ny * W + nx] = 1;
            q[qt++] = ny * W + nx;
        }
    }
}

static bool8 reached(int x, int y) {
    return sReach[y * W + x];
}

#if BART_FOREST_VARIANT >= 6
/* Furniture must not occupy an earlier landmark or the place where Bloom
   stands to use it. In particular, a chest cannot fill a mouth's threshold. */
static bool8 required_reserved(int x,int y) {
    int i;
#if BART_FOREST_VARIANT == 32
    if(inside(x,y) && (sPath[y][x]&P_BANK))return TRUE;
#endif
    if(gSpots.has_mouth && ABS(x-gSpots.mouth.x)<=1 &&
       y>=gSpots.mouth.y-2 && y<=gSpots.mouth.y+2)return TRUE;
    if(gSpots.has_chest && x==gSpots.chest.x &&
       y>=gSpots.chest.y && y<=gSpots.chest.y+1)return TRUE;
    if(gSpots.has_npc && x==gSpots.npc.x &&
       y>=gSpots.npc.y-1 && y<=gSpots.npc.y+2)return TRUE;
    if((gSpots.has_relic
#if BART_FOREST_VARIANT == 32
        || gWorld.cells[gForestCohesionInfo[15]].role==ROLE_RELIC
#endif
       ) && x==gSpots.relic.x && y==gSpots.relic.y)return TRUE;
    if(gSpots.has_shrine && x==gSpots.shrine.x &&
       y>=gSpots.shrine.y && y<=gSpots.shrine.y+1)return TRUE;
    for(i=0;i<gSpots.torch_count;i++)
        if(x==gSpots.torches[i].x && y>=gSpots.torches[i].y &&
           y<=gSpots.torches[i].y+1)return TRUE;
    return FALSE;
}

static bool8 scan_fronted_spot(Spot* out) {
    int x,y;
    for(y=3;y<H-2;y++)for(x=2;x<W-2;x++)
        if(!required_reserved(x,y) && !required_reserved(x,y+1) &&
           reached(x,y) && reached(x,y+1) && is_floor(x,y+1) && simple_spot(x,y)) {
            out->x=x;out->y=y;return TRUE;
        }
    return FALSE;
}

/* A rare tiny entry component can have no south-facing furniture site.
   Open at most one 3x3 clearing touching its existing reached floor. A
   narrow bank may instead fit a 2x2 nook or a single wall-cell recess above
   existing floor. The future solid object replaces an already-solid cell,
   so it cannot remove the clearing's connection to the entry component.
   This runs before optional item pockets exist; it never edits perimeter gates,
   water/cliffs, earlier landmarks, their approaches, or authored crowns. */
static bool8 open_fronted_clearing(Spot* out,bool8 door_margin) {
    static const s8 shape[3][4]={{-1,-1,1,1},{0,0,1,1},{0,0,0,1}};
    int x,y,dx,dy,pass,bx=-1,by=-1,best=1000;
    int left=0,top=0,right=0,bottom=0;
    for(pass=0;pass<3 && bx<0;pass++) {
      left=shape[pass][0];top=shape[pass][1];right=shape[pass][2];bottom=shape[pass][3];
      for(y=3;y<H-2;y++)for(x=2;x<W-2;x++) {
        int changes=0,touches=0,okay=1;
        /* Unlike normal floor placement, the centre is already solid and
           cannot consume an arrival lane. Allow a recess inside the broad
           decorative door margin, but never on the reserved path itself. */
        if((!door_margin && near_door(x,y)) ||
           (sPath[y][x]&(P_MID|P_BANK)) || type_at(x,y)!=TT_SOLID)continue;
        for(dy=top;dy<=bottom && okay;dy++)for(dx=left;dx<=right;dx++) {
            int tx=x+dx,ty=y+dy;
            u16 mt=room_get(tx,ty),ov=room_get_overlay(tx,ty);
            u8 type=type_at(tx,ty);
            if(!interior(tx,ty) || required_reserved(tx,ty) ||
               (ov!=MT_NONE && ov!=MT_SPARKLE && ov!=MT_SPARKLE_WHITE && ov!=MT_BLIGHT_MIST) ||
               (type!=TT_FLOOR && type!=TT_SOLID && type!=TT_LIFT1 && type!=TT_LIFT2)) {
                okay=0;break;
            }
            if((dx || dy) && reached(tx,ty) && type==TT_FLOOR)touches=1;
            if(type!=TT_FLOOR || metatile_coll[mt])changes++;
        }
        if(okay && touches && changes<best){best=changes;bx=x;by=y;}
      }
    }
    if(bx<0)return FALSE;
    for(dy=top;dy<=bottom;dy++)for(dx=left;dx<=right;dx++) {
        int tx=bx+dx,ty=by+dy;
        if(type_at(tx,ty)!=TT_FLOOR || metatile_coll[room_get(tx,ty)]) {
            room_set(tx,ty,sTrail);
            room_set_overlay(tx,ty,MT_NONE);
            sMask[ty][tx]=M_FLOOR;
        }
    }
    flood_reach(sEntryX,sEntryY);
    out->x=bx;out->y=by;
    return reached(bx,by) && reached(bx,by+1);
}

/* The fallback mouth joins the actual entry component directly. Routing
   both ends through the centre could cross the future mouth cell, then be
   cut when that cell became solid. Preserve the entire frame while finding
   the nearest existing component; no optional pocket has been placed yet. */
static void connect_mouth_approach(int mx,int my) {
    static const s8 step[4][2]={{0,-1},{1,0},{0,1},{-1,0}};
    static u8 from[W*H];
    static u16 queue[W*H];
    int head=0,tail=0,start=(my+1)*W+mx,end=-1,k,last_back=0;
    memset(from,255,sizeof(from));
    from[start]=4;queue[tail++]=start;
    while(head<tail) {
        int at=queue[head++],x=at%W,y=at/W;
        if(reached(x,y)){end=at;break;}
        for(k=0;k<4;k++) {
            int nx=x+step[k][0],ny=y+step[k][1],next=ny*W+nx;
            u8 type;
            if(!interior(nx,ny) || (ABS(nx-mx)<=1 && ny>=my-2 && ny<=my) ||
               from[next]!=255)continue;
            type=type_at(nx,ny);
            if(type==TT_MYST || type==TT_CRACK || type==TT_WEB || type==TT_PIT ||
               type==TT_DOOR || type==TT_EXIT || type==TT_STAIRS)continue;
            from[next]=k^2;queue[tail++]=next;
        }
    }
    while(end>=0) {
        int x=end%W,y=end/W,back=from[end];
        if(!passable(x,y)) {
            bool8 water=type_at(x,y)==TT_WATER;
            int axis=back<4 ? back : last_back;
            bool8 vertical=axis==0 || axis==2;
            room_set(x,y,water ? (vertical?MT_BRIDGE_V:MT_BRIDGE) : sTrail);
            room_set_overlay(x,y,MT_NONE);
            sMask[y][x]=water ? (vertical?M_BRIDGE_V:M_BRIDGE_H) : M_FLOOR;
            sPath[y][x]|=P_MID|(vertical?P_V:P_H);
        }
        if(end==start)break;
        last_back=back;
        end=(y+step[back][1])*W+x+step[back][0];
    }
}
#endif

/* Find a reached spot, not near a door. mode 0: any floor (a monster
   stands anywhere); 1: a solid may stand there; 2: 3x3 of floor. */
static bool8 find_spot(Spot* out, int tries, int mode) {
    int i;
    for (i = 0; i < tries; i++) {
        int x = 2 + rng_range(&sR, W - 4), y = 3 + rng_range(&sR, H - 5);
        if (!reached(x, y) || near_door(x, y))
            continue;
#if BART_FOREST_VARIANT >= 6
        if(mode && (required_reserved(x,y) || required_reserved(x,y+1)))continue;
#endif
        if (!is_floor(x, y) || (mode && (sPath[y][x] & P_BANK)))
            continue;
        if (mode == 2 && !clear3(x, y))
            continue;
        if (mode == 1 && !simple_spot(x, y))
            continue;
        out->x = x;
        out->y = y;
        return TRUE;
    }
    return FALSE;
}

/* carve passable tiles toward the room center from a blocked spot: the
   repair step when the flood misses a door. Water gets planks. */
static void carve_to_center(int x, int y) {
    int cx = W / 2, cy = H / 2;
    while (x != cx || y != cy) {
        bool8 horiz = (x != cx);
        if (interior(x, y) && !passable(x, y)) {
            bool8 water=room_type(x,y)==TT_WATER;
            room_set(x, y, water ? (horiz ? MT_BRIDGE : MT_BRIDGE_V) : sTrail);
            sMask[y][x]=water ? (horiz ? M_BRIDGE_H : M_BRIDGE_V) : M_FLOOR;
            sPath[y][x]|=P_MID|(horiz ? P_H : P_V);
            room_set_overlay(x, y, MT_NONE);
        }
        if (horiz)
            x += (cx > x) ? 1 : -1;
        else
            y += (cy > y) ? 1 : -1;
    }
    if (!passable(cx, cy)) {
        room_set(cx, cy, sTrail);
        sMask[cy][cx]=M_FLOOR;
        sPath[cy][cx]|=P_MID;
        room_set_overlay(cx, cy, MT_NONE);
    }
}

/* A spot for something opened or lit from the south: a chest, a censer.
   Clearance first, then any spot that blocks nothing, always with open,
   reached ground in front of it; then the room's middle. */
static void ensure_spot(Spot* out);
static void ensure_fronted_spot(Spot* out) {
    int k;
    for (k = 0; k < 400; k++)
        if (find_spot(out, 1, 2) && is_floor(out->x, out->y + 1) && reached(out->x, out->y + 1))
            return;
    for (k = 0; k < 600; k++)
        if (find_spot(out, 1, 1) && is_floor(out->x, out->y + 1) && reached(out->x, out->y + 1))
            return;
#if BART_FOREST_VARIANT >= 6
    if(scan_fronted_spot(out) || open_fronted_clearing(out,TRUE))return;
#endif
    ensure_spot(out);
}

/* A spot for someone to talk to: clearance round them and two tiles of
   open, reached ground below, where the hero stands to speak. */
static void ensure_npc_spot(Spot* out) {
    int k;
    for (k = 0; k < 400; k++)
        if (find_spot(out, 1, 2) && is_floor(out->x, out->y + 2) && reached(out->x, out->y + 1) && reached(out->x, out->y + 2))
            return;
    ensure_fronted_spot(out);
}

/* Censers reserve their south approach and the gardener's speaking lane.
   Moving a coincident censer two tiles south used to put it in front of an
   unchecked stump. Later censers could also claim an earlier approach. */
static bool8 quest_torch_reserved(int x,int y) {
    int i;
#if BART_FOREST_VARIANT == 32
    if(inside(x,y) && (sPath[y][x]&P_BANK))return TRUE;
#endif
    if(x==gSpots.npc.x && y>=gSpots.npc.y-1 && y<=gSpots.npc.y+2)
        return TRUE;
    for(i=0;i<gSpots.torch_count;i++)
        if(x==gSpots.torches[i].x && y>=gSpots.torches[i].y && y<=gSpots.torches[i].y+1)
            return TRUE;
    if(gSpots.has_mouth && ABS(x-gSpots.mouth.x)<=1 &&
       y>=gSpots.mouth.y-2 && y<=gSpots.mouth.y+1)
        return TRUE;
    return FALSE;
}

static void quest_flood(const Cell* c) {
    int s;
    for(s=0;s<4;s++) if(c->gate[s]!=GATE_WALL) {
        int x0,y0,x1,y1;
        roomgen_gate_tiles(s,&x0,&y0,&x1,&y1);
        flood_reach(x0+(s==SIDE_W ? 1 : s==SIDE_E ? -1 : 0),
                    y0+(s==SIDE_N ? 1 : s==SIDE_S ? -1 : 0));
        return;
    }
    flood_reach(W/2,H/2);
}

static bool8 quest_torch_access(const Cell* c,Spot t,bool8 second) {
    int i;
    if(!reached(t.x,t.y+1) || !reached(gSpots.npc.x,gSpots.npc.y+1) ||
       (second && !reached(gSpots.npc.x,gSpots.npc.y+2)))
        return FALSE;
    if(gSpots.has_mouth && !reached(gSpots.mouth.x,gSpots.mouth.y+1))
        return FALSE;
    for(i=0;i<gSpots.torch_count;i++)
        if(!reached(gSpots.torches[i].x,gSpots.torches[i].y+1))
            return FALSE;
    for(i=0;i<4;i++) if(c->gate[i]!=GATE_WALL) {
        int x0,y0,x1,y1;
        roomgen_gate_tiles(i,&x0,&y0,&x1,&y1);
        if(!reached(x0+(i==SIDE_W ? 1 : i==SIDE_E ? -1 : 0),
                    y0+(i==SIDE_N ? 1 : i==SIDE_S ? -1 : 0)))
            return FALSE;
    }
    return TRUE;
}

static bool8 quest_try_torch(const Cell* c,Spot t,bool8 second) {
    u16 old;
    bool8 okay;
    if(near_door(t.x,t.y) || quest_torch_reserved(t.x,t.y) ||
       !is_floor(t.x,t.y+1) || !reached(t.x,t.y+1))
        return FALSE;
    if(!is_floor(t.x,t.y) || !reached(t.x,t.y)) {
        return FALSE;
    }
    old=room_get(t.x,t.y);
    /* The accepted placement order is deterministic on return. */
    bool8 lit = (c->flags & CF_QUEST_DONE) || (c->role_arg & (1u << gSpots.torch_count));
    room_set(t.x,t.y,lit ? MT_TORCH_LIT : MT_TORCH);
    quest_flood(c);
    okay=quest_torch_access(c,t,second);
    if(okay) {
        gSpots.torches[gSpots.torch_count++]=t;
        return TRUE;
    }
    room_set(t.x,t.y,old);
    quest_flood(c);
    return FALSE;
}

static void place_quest_torches(const Cell* c) {
    int i,k,x,y;
    bool8 second;
    quest_flood(c);
    second=reached(gSpots.npc.x,gSpots.npc.y+2);
    for(i=0;i<4;i++) {
        bool8 placed=FALSE;
        /* Random broad clearings retain the usual distributed layout. */
        for(k=0;k<1000 && !placed;k++) {
            Spot t;
            if(find_spot(&t,1,k<400 ? 2 : 1))
                placed=quest_try_torch(c,t,second);
        }
        /* Exhaust the finite existing floor before abandoning a candidate;
           no unchecked relocation or terrain carving is needed. */
        for(y=3;y<H-3 && !placed;y++) for(x=2;x<W-2 && !placed;x++) {
            Spot t={x,y};
            placed=quest_try_torch(c,t,second);
        }
#if BART_FOREST_VARIANT >= 6
        if(!placed) {
            Spot t;
            if(open_fronted_clearing(&t,FALSE))placed=quest_try_torch(c,t,second);
        }
#endif
    }
}

/* A spot for something the run depends on. Tries for clearance, then
   for a spot that blocks nothing, then opens the room's middle. */
static void ensure_spot(Spot* out) {
    if (find_spot(out, 300, 2))
        return;
    if (find_spot(out, 500, 1))
        return;
    int cx = W / 2, cy = H / 2, dx, dy;
    for (dy = -1; dy <= 1; dy++)
        for (dx = -1; dx <= 1; dx++) {
            room_set(cx + dx, cy + dy, sTrail);
            room_set_overlay(cx + dx, cy + dy, MT_NONE);
        }
    out->x = cx;
    out->y = cy;
}

/* The mask alone, for the map: the same seed, plan, expansion, door
   lanes and falls as the build, and nothing after. It overwrites the
   generator's scratch, which nothing reads once a room is built. */
void roomgen_preview(int cell, const u8** mask, const u8** path) {
    Cell* c = &gWorld.cells[cell];
    int s;
#if BART_FOREST_VARIANT == 32
    u16 previous_cohesion[16];
    memcpy(previous_cohesion,gForestCohesionInfo,sizeof(previous_cohesion));
#endif
    bool8 arena = (c->arch == ARCH_ARENA), entry = (c->arch == ARCH_ENTRY);
    rng_seed(&sR, hash32(gWorld.seed, cell * 7919 + 13));
    memset(sMask, 0, sizeof(sMask));
    memset(sPath, 0, sizeof(sPath));
    sTerraceRow = -1;
    plan(c, arena, entry);
    expand();
    shape_clearings();
    watershed(c, arena, entry);
    for (s = 0; s < 4; s++) {
        int x0, y0, x1, y1, k;
        if (c->gate[s] == GATE_WALL)
            continue;
        roomgen_gate_tiles(s, &x0, &y0, &x1, &y1);
        for (k = 1; k <= 6; k++) {
            int ox = (s == SIDE_E) ? -k : (s == SIDE_W) ? k : 0;
            int oy = (s == SIDE_N) ? k : (s == SIDE_S) ? -k : 0;
            carve(x0 + ox, y0 + oy);
            carve(x1 + ox, y1 + oy);
            if (interior(x0 + ox, y0 + oy) && watery(sMask[y0 + oy][x0 + ox]))
                sMask[y0 + oy][x0 + ox] = (s == SIDE_N || s == SIDE_S) ? M_BRIDGE_V : M_BRIDGE_H;
            if (interior(x1 + ox, y1 + oy) && watery(sMask[y1 + oy][x1 + ox]))
                sMask[y1 + oy][x1 + ox] = (s == SIDE_N || s == SIDE_S) ? M_BRIDGE_V : M_BRIDGE_H;
            if (interior(x0 + ox, y0 + oy))
                sPath[y0 + oy][x0 + ox] |= P_MID;
            if (interior(x1 + ox, y1 + oy))
                sPath[y1 + oy][x1 + ox] |= P_MID;
        }
    }
    add_waterfalls();
    bridge_landings();
#if BART_FOREST_VARIANT == 32
    cohesion_join_crossings();
#endif
    trail_story(c, arena, entry);
    *mask = &sMask[0][0];
    *path = &sPath[0][0];
#if BART_FOREST_VARIANT == 32
    memcpy(gForestCohesionInfo,previous_cohesion,sizeof(previous_cohesion));
#endif
}

/* ---------------------------------------------------------- the build -- */
/* ------------------------------------------------------------ the rot -- */
/* The blight breaking through a sick room's grass: a few soft blobs of
   the stained ground, kept only where every tile round is ground off
   the trail (so no edge of grass is broken), never a strip one tile
   wide, now and then a tile of it lit. Laid last, over nothing that was
   put down. */
static bool8 grassy(u16 t) {
    return t <= MT_TALL_GRASS;
}

static void lay_rot(int stage) {
    static u8 rot[H][W];
    s8 bx[6], by[6];
    u8 br[6];
    int n, k, x, y;
    if (stage < 1)
        return;
    n = (stage >= 2) ? 4 + rng_range(&sR, 3) : 1 + rng_range(&sR, 2);
    /* each blob's heart on open grass */
    for (k = 0; k < n; k++) {
        int t;
        for (t = 0; t < 40; t++) {
            bx[k] = 2 + rng_range(&sR, W - 4);
            by[k] = 3 + rng_range(&sR, H - 5);
            if (grassy(gRoom.underlay[by[k] * ROOM_MAX_W + bx[k]]))
                break;
        }
        br[k] = (stage >= 2) ? 4 + rng_range(&sR, 3) : 3 + rng_range(&sR, 2);
    }
    memset(rot, 0, sizeof(rot));
    for (y = 1; y < H - 1; y++)
        for (x = 1; x < W - 1; x++) {
            int f = rng_range(&sR, 64) - 32;
            for (k = 0; k < n; k++) {
                int dx = x - bx[k], dy = y - by[k], r2 = br[k] * br[k], d2 = dx * dx + dy * dy;
                if (d2 < r2)
                    f += (r2 - d2) * 256 / r2;
            }
            if (f >= 128 && grassy(gRoom.underlay[y * ROOM_MAX_W + x]) && room_get_overlay(x, y) == MT_NONE)
                rot[y][x] = 1;
        }
    for (y = 1; y < H - 1; y++)
        for (x = 1; x < W - 1; x++) {
            int dx, dy, ok = rot[y][x];
            for (dy = -1; dy <= 1 && ok; dy++)
                for (dx = -1; dx <= 1; dx++)
                    if (sMask[y + dy][x + dx] != M_FLOOR || (sPath[y + dy][x + dx] & P_MID))
                        ok = 0;
            if (ok)
                rot[y][x] = 2;
        }
    /* no strips one tile wide: a patch is a patch */
    for (k = 0; k < 3; k++)
        for (y = 1; y < H - 1; y++)
            for (x = 1; x < W - 1; x++)
                if (rot[y][x] == 2 && ((rot[y - 1][x] != 2 && rot[y + 1][x] != 2) || (rot[y][x - 1] != 2 && rot[y][x + 1] != 2)))
                    rot[y][x] = 1;
    for (y = 1; y < H - 1; y++)
        for (x = 1; x < W - 1; x++) {
            u16 mt=room_get(x,y),paint=MT_NONE;
            if (stage >= 2 && rot[y][x]) {
                static const u16 edge[16] = {
                    MT_ROT_00, MT_ROT_10, MT_ROT_20, MT_ROT_30,
                    MT_ROT_40, MT_ROT_50, MT_ROT_60, MT_ROT_70,
                    MT_ROT_80, MT_ROT_90, MT_ROT_A0, MT_ROT_B0,
                    MT_ROT_C0, MT_ROT_D0, MT_ROT_E0, MT_ROT_F0
                };
                int sides=(!rot[y-1][x]?1:0)|(!rot[y][x+1]?2:0)|
                          (!rot[y+1][x]?4:0)|(!rot[y][x-1]?8:0);
                int blocked=(sides&9?1:0)|(sides&3?2:0)|(sides&6?4:0)|(sides&12?8:0);
                int corners=((!rot[y-1][x-1]?1:0)|(!rot[y-1][x+1]?2:0)|
                             (!rot[y+1][x+1]?4:0)|(!rot[y+1][x-1]?8:0)) & ~blocked;
                int bit,rank=1,offset=0;
                /* Families contain the allowed corner submasks in ascending
                   order, so compress only corner bits not consumed by sides. */
                for(bit=1;bit<16;bit<<=1) if(!(blocked&bit)) {
                    if(corners&bit)offset+=rank;
                    rank<<=1;
                }
                paint=edge[sides]+offset;
            } else if (rot[y][x] == 2) {
                paint=(rng_range(&sR,8)==0)?MT_BLIGHT_GROUND2:MT_BLIGHT_GROUND0+(rng_next(&sR)&1);
            }
            if(paint!=MT_NONE) {
                if(metatile_prop[mt])gRoom.underlay[y*ROOM_MAX_W+x]=paint;
                else room_set(x,y,paint);
            }
        }
}

bool8 roomgen_blighted(int cell) {
    const Cell* c = &gWorld.cells[cell];
    return (c->stage >= 3) || (c->arch == ARCH_ARENA);
}

#if BART_FOREST_VARIANT >= 6
static bool8 log_floor(u16 mt) {
    return mt!=MT_NONE && metatile_type[mt]==TT_FLOOR &&
           metatile_coll[mt]==0 && !metatile_prop[mt];
}

/* Late required corridors and event repairs take precedence over furniture.
   If they consume one half of a log, remove the other half too. Recreating
   the missing half would put a solid obstacle back into the repaired route. */
static void finish_log_pairs(void) {
    static const s8 step[4][2]={{0,1},{0,-1},{1,0},{-1,0}};
    int x,y,k;
    for(y=0;y<H;y++)for(x=0;x<W;x++) {
        u16 mt=room_get(x,y),floor;
        if((mt!=MT_HLOG_0 || room_get(x+1,y)==MT_HLOG_1) &&
           (mt!=MT_HLOG_1 || room_get(x-1,y)==MT_HLOG_0))continue;
        floor=gRoom.underlay[y*ROOM_MAX_W+x];
        if(!log_floor(floor)) {
            for(k=0;k<4;k++) {
                u16 neighbor=room_get(x+step[k][0],y+step[k][1]);
                if(log_floor(neighbor)){floor=neighbor;break;}
            }
        }
        if(!log_floor(floor))floor=sBlighted?MT_BLIGHT_FLOOR:MT_MOSS0;
        room_set(x,y,floor);
    }
}

static bool8 arch_event_clear(int x,int y) {
    int i;
    if((gSpots.has_chest && ABS(x-gSpots.chest.x)<=2 && ABS(y-gSpots.chest.y)<=2) ||
       (gSpots.has_npc && ABS(x-gSpots.npc.x)<=2 && ABS(y-gSpots.npc.y)<=2) ||
       ((gSpots.has_relic
#if BART_FOREST_VARIANT == 32
         || gWorld.cells[gForestCohesionInfo[15]].role==ROLE_RELIC
#endif
        ) && ABS(x-gSpots.relic.x)<=2 && ABS(y-gSpots.relic.y)<=2) ||
       (gSpots.has_shrine && ABS(x-gSpots.shrine.x)<=2 && ABS(y-gSpots.shrine.y)<=2) ||
       (gSpots.has_mouth && ABS(x-gSpots.mouth.x)<=2 && ABS(y-gSpots.mouth.y)<=2) ||
       (gSpots.has_treasure && ABS(x-gSpots.treasure.x)<=2 && ABS(y-gSpots.treasure.y)<=2))return FALSE;
    for(i=0;i<gSpots.torch_count;i++)
        if(ABS(x-gSpots.torches[i].x)<=2 && ABS(y-gSpots.torches[i].y)<=2)return FALSE;
    return TRUE;
}

/* A raised root arch crosses a real lower trail. Its two overlay cells have
   zero collision. The upper wood is scenery, not an invented second route. */
static void place_root_arch(int cell) {
    int x,y,bx=-1,by=-1;
    u32 best=0xffffffff;
    for(y=3;y<H-3;y++)for(x=2;x<W-3;x++) {
        u16 a=room_get(x,y),b=room_get(x+1,y);
        if(metatile_type[a]!=TT_FLOOR || metatile_type[b]!=TT_FLOOR ||
           metatile_prop[a] || metatile_prop[b] || near_door(x,y) || near_door(x+1,y) ||
           room_get_overlay(x,y)!=MT_NONE || room_get_overlay(x+1,y)!=MT_NONE ||
           room_type(x-1,y)!=TT_SOLID || room_type(x+2,y)!=TT_SOLID ||
           !(sPath[y][x]&P_MID) || !(sPath[y][x+1]&P_MID) ||
           !arch_event_clear(x,y) || !arch_event_clear(x+1,y))continue;
        /* At least one complete lower lane must really pass through both
           ports. A one-row opening ending at a wall is only scenery. The
           visible span may be wider than its narrower usable lower route. */
        int dx,dy,lanes=0;
        for(dx=0;dx<2;dx++) {
            int clear=TRUE;
            for(dy=-1;dy<=1;dy++) {
                u16 mt=room_get(x+dx,y+dy),ov=room_get_overlay(x+dx,y+dy);
                if(metatile_coll[mt] || (metatile_type[mt]!=TT_FLOOR && metatile_type[mt]!=TT_DOOR_OPEN) ||
                   metatile_prop[mt] || (ov!=MT_NONE && metatile_coll[ov])) {clear=FALSE;break;}
            }
            if(clear)lanes|=1<<dx;
        }
        if(!lanes)continue;
        u32 rank=hash32(gWorld.seed,cell*19381+y*W+x);
        if(rank<best){best=rank;bx=x;by=y;}
    }
    if(bx>=0) {
        room_set_overlay(bx,by,MT_F2_ARCH_0);
        room_set_overlay(bx+1,by,MT_F2_ARCH_1);
    }
}
#endif

/* Frame a few clearing edges with a complete twisted tree. Each source
   part replaces an already-solid wall quarter-for-quarter; no walkable
   ground, overlay, event or layout RNG is touched. */
static bool8 blight_wall_skin(u16 mt) {
    return mt == MT_CANOPY_BLIGHT || mt == MT_CANOPY_BLIGHT2 ||
           mt == MT_BLIGHT_WALL || mt == MT_BLIGHT_WALL2 || mt == MT_BLIGHT_WALL_LIT;
}

static void skin_blight_trees(int cell) {
    int count, x, y, dx, dy, lastx = -99, lasty = -99;
    for (count = 0; count < 2; count++) {
        int bx = -1, by = -1;
        u32 best = 0xffffffff;
        for (y = 3; y < H - 1; y++) {
            for (x = 1; x < W - 2; x++) {
                bool8 clear = 1;
                u32 rank;
                if (ABS(x - lastx) + ABS(y - lasty) < 10 ||
                    !blight_wall_skin(room_get(x, y)) || !blight_wall_skin(room_get(x + 1, y)) ||
                    !is_floor(x, y + 1) || !is_floor(x + 1, y + 1))
                    continue;
                for (dy = -2; dy <= 0 && clear; dy++)
                    for (dx = 0; dx < 2; dx++)
                        if (!blight_wall_skin(room_get(x + dx, y + dy)) ||
                            room_get_overlay(x + dx, y + dy) != MT_NONE)
                            clear = 0;
                if (!clear)
                    continue;
                rank = hash32(gWorld.seed, cell * 12289 + y * W + x);
                if (rank < best) { best = rank; bx = x; by = y; }
            }
        }
        if (bx < 0)
            break;
        for (dy = 0; dy < 3; dy++)
            for (dx = 0; dx < 2; dx++)
                room_set(bx + dx, by - 2 + dy, MT_FOREST_BLIGHT_TREE0 + dy * 2 + dx);
        lastx = bx;
        lasty = by;
    }
}

#if BART_FOREST_VARIANT == 32
static bool8 cohesion_plain(int x,int y) {
    if(!interior(x,y) || !is_floor(x,y) || near_door(x,y) || (sPath[y][x]&(P_MID|P_BANK)))return FALSE;
    u16 mt=room_get(x,y);
    return is_plain(x,y) || (mt>=MT_FOREST_ROT0&&mt<=MT_FOREST_ROT7) ||
        (mt>=MT_ROT_00&&mt<=MT_ROT_F0);
}

static void cohesion_accent(int x,int y,u16 mt) {
    if(!cohesion_plain(x,y))return;
    room_set(x,y,mt);gForestCohesionInfo[7]++;
}

static bool8 cohesion_solid(int x,int y,u16 mt) {
    if(!cohesion_plain(x,y) || !simple_spot(x,y))return FALSE;
    room_set(x,y,mt);gForestCohesionInfo[6]++;
    return TRUE;
}

static bool8 cohesion_wet(int x,int y) {
    if(!inside(x,y))return FALSE;
    return watery(sMask[y][x]) || sMask[y][x]==M_BRIDGE_H || sMask[y][x]==M_BRIDGE_V;
}

/* Ecology grows in small related groups. Open travel ground is deliberately
   quiet; a stone, branch or blossom is a consequence of a bank or root edge. */
static void cohesion_dress(const Cell* c,bool8 arena) {
    int cell=(int)(c-gWorld.cells),attempt,clusters=0,want=arena?4:7;
    memset(sCoWater,0,sizeof(sCoWater));
    if(gForestCohesionInfo[1]==CO_RUIN) {
        for(attempt=0;attempt<80;attempt++) {
            u32 h=hash32(gWorld.seed,cell*1301+attempt*193+919);
            int x=3+h%(W-8),y=5+(h>>8)%(H-10);
            if(sMask[y-1][x]!=M_WALL || !plain_block(x,y,3,1) || !simple_block(x,y,3,1))continue;
            room_set(x,y,MT_PILLAR);room_set(x+1,y,MT_RUIN_WALL);room_set(x+2,y,MT_PILLAR);
            cohesion_accent(x,y+1,MT_MOSSY_STONE);cohesion_accent(x+2,y+1,MT_MOSSY_STONE);
            cohesion_accent(x+1,y+2,MT_LEAF_LITTER);
            gForestCohesionInfo[5]++;gForestCohesionInfo[6]+=3;
            sCoWater[y][x+1]=1;clusters++;
            break;
        }
    }
    for(attempt=0;attempt<200 && clusters<want;attempt++) {
        u32 h=hash32(gWorld.seed,cell*1879+attempt*277+991);
        int x=3+h%(W-6),y=4+(h>>8)%(H-7),dx,dy,close=0;
        bool8 bank=cohesion_wet(x-1,y)||cohesion_wet(x+1,y)||cohesion_wet(x,y-1)||cohesion_wet(x,y+1);
        bool8 shade=sMask[y-1][x]==M_WALL||sMask[y+1][x]==M_WALL||sMask[y][x-1]==M_WALL||sMask[y][x+1]==M_WALL;
        if(!cohesion_plain(x,y) || (!bank&&!shade))continue;
        for(dy=MAX(2,y-3);dy<=MIN(H-2,y+3);dy++)for(dx=MAX(1,x-3);dx<=MIN(W-2,x+3);dx++)
            if(sCoWater[dy][dx])close=1;
        if(close)continue;
        sCoWater[y][x]=1;clusters++;gForestCohesionInfo[5]++;
        if(bank) {
            if((h>>17)&1)cohesion_solid(x,y,c->stage>=2?MT_SICK_ROCK:MT_ROCK_SMALL);
            cohesion_accent(x-1,y+1,MT_FERN_PATCH);
            cohesion_accent(x,y+1,MT_FERN_PATCH);
            cohesion_accent(x+1,y,((h>>19)&1)?MT_MOSS_FLOWERS:MT_LEAF_LITTER);
        } else {
            int kind=(h>>17)%5;
            if(kind==0 && plain_block(x,y,2,1) && simple_block(x,y,2,1)) {
                stamp_ground(x,y,2,1,MT_HLOG_0);gForestCohesionInfo[6]+=2;
                cohesion_solid(x+2,y-1,c->stage>=2?MT_SICK_STUMP:MT_STUMP);
            } else if(kind==1 && !arena) {
                if(place_tree(x,y-2))gForestCohesionInfo[6]+=2;
            } else if(kind<4)cohesion_solid(x,y,c->stage>=2?MT_SICK_STUMP:MT_BUSH);
            cohesion_accent(x-1,y+1,MT_LEAF_LITTER);
            cohesion_accent(x,y+1,c->arch==ARCH_BONEYARD?MT_SICK_BONES:MT_LEAF_LITTER);
            cohesion_accent(x+1,y+1,c->stage>=2?MT_FERN_PATCH:MT_MOSS_FLOWERS);
            if(gForestCohesionInfo[1]==CO_HOLLOW)cohesion_accent(x-1,y,MT_TALL_GRASS);
        }
    }
    if(arena) {
        /* A few connected infections frame the Heart instead of isolated
           one-cell pools punctuating the central combat floor. */
        cohesion_solid(W/2-8,H/2-4,MT_BLIGHT_CRYSTAL);
        cohesion_solid(W/2-7,H/2-3,MT_BLIGHT_CRYSTAL);
        cohesion_solid(W/2+7,H/2+3,MT_BLIGHT_CRYSTAL);
        cohesion_accent(W/2-8,H/2-3,MT_FOREST_BLIGHT_VEIN0);
    }
}

static bool8 cohesion_route_near(int x,int y,int radius) {
    int xx,yy;
    for(yy=MAX(1,y-radius);yy<=MIN(H-2,y+radius);yy++)
        for(xx=MAX(1,x-radius);xx<=MIN(W-2,x+radius);xx++) {
            u16 mt=room_get(xx,yy);
            if(ABS(xx-x)+ABS(yy-y)<=radius &&
               (mt==MT_PATH || (mt>=MT_PEDGE_1&&mt<=MT_PEDGE_F) ||
                mt==MT_BRIDGE || mt==MT_BRIDGE_V))return TRUE;
        }
    return FALSE;
}

static int cohesion_feature_distance(int x,int y) {
    int best=99,d;
    if(gSpots.has_mouth){d=ABS(x-gSpots.mouth.x)+ABS(y-(gSpots.mouth.y+1));best=MIN(best,d);}
    if(gSpots.has_chest){d=ABS(x-gSpots.chest.x)+ABS(y-gSpots.chest.y);best=MIN(best,d);}
    if(gSpots.has_npc){d=ABS(x-gSpots.npc.x)+ABS(y-gSpots.npc.y);best=MIN(best,d);}
    if(gSpots.has_relic || gWorld.cells[gForestCohesionInfo[15]].role==ROLE_RELIC) {
        d=ABS(x-gSpots.relic.x)+ABS(y-gSpots.relic.y);best=MIN(best,d);
    }
    if(gSpots.has_shrine){d=ABS(x-gSpots.shrine.x)+ABS(y-gSpots.shrine.y);best=MIN(best,d);}
    if(gSpots.has_treasure){d=ABS(x-gSpots.pocket_gate.x)+ABS(y-gSpots.pocket_gate.y);best=MIN(best,d);}
    return best;
}

static bool8 cohesion_actor_reserved(int x,int y) {
    int i;
    if(required_reserved(x,y))return TRUE;
    if(gWorld.cells[gForestCohesionInfo[15]].role==ROLE_RELIC &&
       ABS(x-gSpots.relic.x)<=1 && ABS(y-gSpots.relic.y)<=1)return TRUE;
    if(gSpots.has_boss && ABS(x-gSpots.boss.x)<=2 && ABS(y-gSpots.boss.y)<=2)return TRUE;
    for(i=0;i<gSpots.spawn_count;i++)
        if(ABS(x-gSpots.spawns[i].x)<=1 && ABS(y-gSpots.spawns[i].y)<=1)return TRUE;
    if(gSpots.has_treasure && ABS(x-gSpots.treasure.x)<=1 && ABS(y-gSpots.treasure.y)<=1)return TRUE;
    /* A future tool still needs the room-side launch/bomb/flame approach.
       Ordinary-floor connectivity alone cannot see through its closed gate. */
    if(gSpots.has_treasure && ABS(x-gSpots.pocket_gate.x)<=1 && ABS(y-gSpots.pocket_gate.y)<=1)return TRUE;
    return FALSE;
}

/* Lamps frame a crossing or point to a feature, never decorate arbitrary
   grass. Optional content can receive a lamp even when the dirt stops short. */
static void cohesion_lights(int cell) {
    int attempt,made=0;
    Spot at[3];
    for(attempt=0;attempt<240 && made<3;attempt++) {
        u32 h=hash32(gWorld.seed,cell*1543+attempt*73+1409);
        int x=2+h%(W-4),y=3+(h>>8)%(H-5),i,close=0;
        int feature=cohesion_feature_distance(x,y);
        bool8 crossing=room_get(x,y-1)==MT_BRIDGE || room_get(x,y+1)==MT_BRIDGE ||
            room_get(x-1,y)==MT_BRIDGE_V || room_get(x+1,y)==MT_BRIDGE_V;
        bool8 clue=feature>=2 && feature<=4;
        if(!crossing && !clue && (!cohesion_route_near(x,y,1) || h%3))continue;
        if(!cohesion_plain(x,y)||cohesion_actor_reserved(x,y)||!reached(x,y)||!simple_spot(x,y))continue;
        for(i=0;i<made;i++)if(ABS(x-at[i].x)+ABS(y-at[i].y)<7)close=1;
        if(close)continue;
        room_set(x,y,MT_LANTERN_POST);at[made].x=x;at[made].y=y;made++;
        gForestCohesionInfo[8]++;gForestCohesionInfo[6]++;
        if(clue && !cohesion_route_near(x,y,1))gForestCohesionInfo[12]++;
    }
}

/* The fluid continues beneath the first solid forest row. This is a
   display substrate only: neither source nor outlet opens a boundary. */
static void cohesion_sources(void) {
    int x,y;
    if(gForestCohesionInfo[1]!=CO_BROOK)return;
    for(y=2;y<H-1;y++) {
        if(cohesion_wet(1,y) && forest_v2_canopy_kind[room_get(0,y)])gRoom.underlay[y*ROOM_MAX_W]=MT_WATER;
        if(cohesion_wet(W-2,y) && forest_v2_canopy_kind[room_get(W-1,y)])gRoom.underlay[y*ROOM_MAX_W+W-1]=MT_WATER;
    }
    for(x=1;x<W-1;x++) {
        if(cohesion_wet(x,2)) {
            if(forest_v2_canopy_kind[room_get(x,1)])gRoom.underlay[ROOM_MAX_W+x]=MT_WATER;
            if(forest_v2_canopy_kind[room_get(x,0)])gRoom.underlay[x]=MT_WATER;
        }
        if(cohesion_wet(x,H-2) && forest_v2_canopy_kind[room_get(x,H-1)])gRoom.underlay[(H-1)*ROOM_MAX_W+x]=MT_WATER;
    }
}

static void cohesion_measure(void) {
    int x,y,head,tail;
    u16 queue[W*H];
    memset(sCoWater,0,sizeof(sCoWater));
    gForestCohesionInfo[2]=gForestCohesionInfo[3]=gForestCohesionInfo[4]=0;
    gForestCohesionInfo[9]=gForestCohesionInfo[10]=0;
    for(y=0;y<H;y++)for(x=0;x<W;x++) {
        u16 mt=room_get(x,y);
        if(mt==MT_BRIDGE||mt==MT_BRIDGE_V){sCoWater[y][x]=1;gForestCohesionInfo[3]++;}
        else if(metatile_type[mt]==TT_WATER){sCoWater[y][x]=1;gForestCohesionInfo[2]++;}
        if(mt==MT_PATH || (mt>=MT_PEDGE_1 && mt<=MT_PEDGE_F))gForestCohesionInfo[9]++;
        if(sMask[y][x]==M_LEDGE)gForestCohesionInfo[10]++;
    }
    for(y=0;y<H;y++)for(x=0;x<W;x++)if(sCoWater[y][x]==1) {
        gForestCohesionInfo[4]++;head=tail=0;queue[tail++]=y*W+x;sCoWater[y][x]=2;
        while(head<tail) {
            int q=queue[head++],xx=q%W,yy=q/W,k;
            static const s8 d[4][2]={{0,-1},{1,0},{0,1},{-1,0}};
            for(k=0;k<4;k++) {
                int nx=xx+d[k][0],ny=yy+d[k][1];
                if(!inside(nx,ny)||sCoWater[ny][nx]!=1)continue;
                sCoWater[ny][nx]=2;queue[tail++]=ny*W+nx;
            }
        }
    }
}
#endif

static void roomgen_build_internal(int cell, bool8 render) {
    Cell* c = &gWorld.cells[cell];
    int x, y, s, i;
    rng_seed(&sR, hash32(gWorld.seed, cell * 7919 + 13));
    memset(&gSpots, 0, sizeof(gSpots));
    memset(sMask, 0, sizeof(sMask));
    memset(sPath, 0, sizeof(sPath));
    sTerraceRow = -1;
    bool8 blighted = roomgen_blighted(cell);
    sBlighted = blighted;
    sStage = c->stage;
#if BART_FOREST_VARIANT == 32
    sTrail = MT_PATH;
#else
    sTrail = blighted ? MT_BLIGHT_VEIN : MT_PATH;
#endif
    bool8 arena = (c->arch == ARCH_ARENA), entry = (c->arch == ARCH_ENTRY);

    room_clear(W, H, MT_CANOPY);
    for (y = 0; y < H; y++)
        for (x = 0; x < W; x++)
            room_set_overlay(x, y, MT_NONE);

    /* the plan in chunks, then the mask from it */
    plan(c, arena, entry);
    expand();
    shape_clearings();
    watershed(c, arena, entry);

    /* the door corridors: two wide and six deep from each opening, a
       trail, so the lane a hero walks in by is always open to where the
       chunk paths take over */
    for (s = 0; s < 4; s++) {
        int x0, y0, x1, y1, k;
        if (c->gate[s] == GATE_WALL)
            continue;
        roomgen_gate_tiles(s, &x0, &y0, &x1, &y1);
        for (k = 1; k <= 6; k++) {
            int ox = (s == SIDE_E) ? -k : (s == SIDE_W) ? k : 0;
            int oy = (s == SIDE_N) ? k : (s == SIDE_S) ? -k : 0;
            carve(x0 + ox, y0 + oy);
            carve(x1 + ox, y1 + oy);
            if (interior(x0 + ox, y0 + oy) && watery(sMask[y0 + oy][x0 + ox]))
                sMask[y0 + oy][x0 + ox] = (s == SIDE_N || s == SIDE_S) ? M_BRIDGE_V : M_BRIDGE_H;
            if (interior(x1 + ox, y1 + oy) && watery(sMask[y1 + oy][x1 + ox]))
                sMask[y1 + oy][x1 + ox] = (s == SIDE_N || s == SIDE_S) ? M_BRIDGE_V : M_BRIDGE_H;
            if (interior(x0 + ox, y0 + oy))
                sPath[y0 + oy][x0 + ox] |= P_MID | ((s == SIDE_N || s == SIDE_S) ? P_V : P_H);
            if (interior(x1 + ox, y1 + oy))
                sPath[y1 + oy][x1 + ox] |= P_MID | ((s == SIDE_N || s == SIDE_S) ? P_V : P_H);
        }
    }
    add_waterfalls();
    bridge_landings();
#if BART_FOREST_VARIANT == 32
    cohesion_join_crossings();
#endif
    trail_story(c, arena, entry);

    /* lay the ground */
    for (y = 0; y < H; y++) {
        for (x = 0; x < W; x++) {
            u16 mt;
            switch (sMask[y][x]) {
                case M_FLOOR:
                    if ((sPath[y][x] & (P_MID | P_HIDDEN)) == P_MID)
                        mt = sTrail;
                    else
#if BART_FOREST_VARIANT == 32
                        mt = cohesion_floor(x,y);
#else
                        mt = blighted ? blight_pick() : moss_pick(c->stage);
#endif
                    break;
                case M_WATER: {
                    /* banks where ground lies beside it; lilies only on open water */
                    int bank = ((y == 0 || !watery(sMask[y - 1][x])) ? 1 : 0) | ((x == W - 1 || !watery(sMask[y][x + 1])) ? 2 : 0) |
                               ((y == H - 1 || !watery(sMask[y + 1][x])) ? 4 : 0) | ((x == 0 || !watery(sMask[y][x - 1])) ? 8 : 0);
                    if (y > 0 && sMask[y - 1][x] == M_FALL) {
                        mt = MT_WATER_FOAM; /* the churn under a fall */
                    } else if (bank) {
                        mt = MT_WATER + bank;
                    } else {
                        /* open water: ground at a corner nicks it */
                        int diag = ((y == 0 || x == 0 || sMask[y - 1][x - 1] != M_WATER) ? 1 : 0) |
                                   ((y == 0 || x == W - 1 || sMask[y - 1][x + 1] != M_WATER) ? 2 : 0) |
                                   ((y == H - 1 || x == W - 1 || sMask[y + 1][x + 1] != M_WATER) ? 4 : 0) |
                                   ((y == H - 1 || x == 0 || sMask[y + 1][x - 1] != M_WATER) ? 8 : 0);
                        mt = diag ? MT_WATER_C1 + diag - 1 : (rng_range(&sR, 5) == 0) ? MT_WATER_LILY : MT_WATER;
                    }
                    break;
                }
                case M_BRIDGE_H: mt = MT_BRIDGE; break;
                case M_BRIDGE_V: mt = MT_BRIDGE_V; break;
                case M_LEDGE: mt = MT_LEDGE_S; break;
                case M_FALL: mt = MT_WATERFALL; break;
                case M_RAMP: mt = sTrail; break;
                default: mt = MT_CANOPY; break;
            }
            if(metatile_prop[mt] && sMask[y][x]==M_FLOOR)
                gRoom.underlay[y*ROOM_MAX_W+x]=blighted?MT_BLIGHT_FLOOR:MT_MOSS0+hash32(gWorld.seed,y*W+x)%3;
            room_set(x, y, mt);
        }
    }
    /* lily rafts on the open water of the lakes: two by two of water with
       water all round, one raft to a lake, two to a room at most */
#if BART_FOREST_VARIANT != 32
    {
        int rafts = 0, lx = -99, ly = -99;
        for (y = 2; y < H - 3 && rafts < 2; y++)
            for (x = 1; x < W - 3 && rafts < 2; x++) {
                int dx, dy, ok = 1;
                if (ABS(x - lx) < 8 && ABS(y - ly) < 8)
                    continue;
                for (dy = -1; dy <= 2 && ok; dy++)
                    for (dx = -1; dx <= 2; dx++) {
                        if ((dx == -1 || dx == 2) && (dy == -1 || dy == 2))
                            continue;
                        if (!inside(x + dx, y + dy) || sMask[y + dy][x + dx] != M_WATER) {
                            ok = 0;
                            break;
                        }
                    }
                if (ok) {
                    stamp_ground(x, y, 2, 2, MT_RAFT_0);
                    rafts++;
                    lx = x;
                    ly = y;
                }
            }
    }
#endif
    /* the ends of a cliff */
    for (y = 2; y < H - 1; y++)
        for (x = 1; x < W - 1; x++)
            if (sMask[y][x] == M_LEDGE) {
                bool8 l = sMask[y][x - 1] == M_LEDGE, r = sMask[y][x + 1] == M_LEDGE;
                if (!l && r)
                    room_set(x, y, MT_LEDGE_S_W);
                else if (l && !r)
                    room_set(x, y, MT_LEDGE_S_E);
            }
    /* the transitions: no generic boundary is a hard line. Plain grass
       that meets water gets a shore on those sides (or a nick where
       water lies at a corner only); grass that meets the canopy, or
       stands under a cliff, gets a verge; a trail gets grass creeping
       over its edges where grass lies beside it. The pack draws them in
       the living grass only, so a blighted room has none. */
    for (y = 1; y < H - 1 && !blighted; y++)
        for (x = 1; x < W - 1; x++) {
            u16 t;
            if (sMask[y][x] != M_FLOOR)
                continue;
            t = room_get(x, y);
            if ((sPath[y][x] & (P_MID | P_HIDDEN)) == P_MID) {
                int pm = ((sMask[y - 1][x] == M_FLOOR && ((sPath[y - 1][x] & (P_MID | P_HIDDEN)) != P_MID)) ? 1 : 0) | ((sMask[y][x + 1] == M_FLOOR && ((sPath[y][x + 1] & (P_MID | P_HIDDEN)) != P_MID)) ? 2 : 0) |
                         ((sMask[y + 1][x] == M_FLOOR && ((sPath[y + 1][x] & (P_MID | P_HIDDEN)) != P_MID)) ? 4 : 0) | ((sMask[y][x - 1] == M_FLOOR && ((sPath[y][x - 1] & (P_MID | P_HIDDEN)) != P_MID)) ? 8 : 0);
                if (pm && t == MT_PATH)
                    room_set(x, y, MT_PEDGE_1 + pm - 1);
                continue;
            }
            if (t > MT_MOSS_BLIGHT2)
                continue;
            t = grass_edge(x, y);
            if (t)
                room_set(x, y, t);
        }

    /* the canopy: a face where ground lies below it, a lit crown where
       ground lies above it, lanterns hung over the ways */
    for (y = 0; y < H; y++) {
        for (x = 0; x < W; x++) {
            u16 mt;
            if (sMask[y][x] != M_WALL)
                continue;
            u8 below = (y + 1 < H) ? sMask[y + 1][x] : M_WALL;
            u8 above = (y > 0) ? sMask[y - 1][x] : M_WALL;
            u8 below2 = (y + 2 < H) ? sMask[y + 2][x] : M_WALL;
            if (below != M_WALL && below != M_FALL)
                /* a face over ground, and over water too: trunks at the water's edge */
                mt = blighted ? ((rng_range(&sR, 5) == 0) ? MT_BLIGHT_WALL_LIT : (rng_next(&sR) & 1) ? MT_BLIGHT_WALL : MT_BLIGHT_WALL2) : MT_CANOPY_S;
            else if (above != M_WALL && above != M_WATER)
                /* the pack draws no blighted crown: the sick canopy goes to the edge */
                mt = blighted ? MT_CANOPY_BLIGHT : MT_CANOPY_N;
            else if (blighted)
                mt = (rng_range(&sR, 3) == 0) ? MT_CANOPY_BLIGHT2 : MT_CANOPY_BLIGHT;
            else if (below == M_WALL && below2 != M_WALL && below2 != M_WATER && rng_range(&sR, 6) == 0 && (x < W / 2 - 2 || x > W / 2 + 1 || y > 1))
                mt = MT_CANOPY_LANTERN;
            else if (rng_range(&sR, 7) == 0)
                mt = MT_CANOPY_GLINT;
            else
                mt = (rng_next(&sR) & 1) ? MT_CANOPY : MT_CANOPY2;
            room_set(x, y, mt);
        }
    }

    /* door openings and their gates through the border */
    for (s = 0; s < 4; s++) {
        int g = c->gate[s];
        int x0, y0, x1, y1;
        if (g == GATE_WALL)
            continue;
        roomgen_gate_tiles(s, &x0, &y0, &x1, &y1);
        if (s == SIDE_N) {
            room_set(x0, 0, sTrail); room_set(x1, 0, sTrail);
            room_set(x0, 1, sTrail); room_set(x1, 1, sTrail);
        } else if (s == SIDE_S) {
            room_set(x0, H - 1, sTrail); room_set(x1, H - 1, sTrail);
        } else if (s == SIDE_E) {
            room_set(W - 1, y0, sTrail); room_set(W - 1, y1, sTrail);
        } else {
            room_set(0, y0, sTrail); room_set(0, y1, sTrail);
        }
        u16 gt = sTrail;
        bool8 open = world_gate_open(cell, s);
        switch (g) {
            case GATE_THORN: gt = MT_THORN; break;
            case GATE_CRACK: gt = open ? MT_DOOR_OPEN : MT_CRACK; break;
            case GATE_WEB: gt = open ? sTrail : MT_WEB; break;
            case GATE_LOCK: gt = open ? MT_DOOR_OPEN : MT_DOOR_LOCKED; break;
            case GATE_CHASM: gt = MT_PIT; break;
            case GATE_EXIT: gt = MT_STAIRS_DOWN; break;
            default: break;
        }
#if BART_FOREST_VARIANT >= 6
        if(open && (g==GATE_CRACK || g==GATE_WEB || g==GATE_LOCK))gt=sTrail;
#endif
        if (g != GATE_OPEN) {
            room_set(x0, y0, gt);
            room_set(x1, y1, gt);
            gRoom.underlay[y0*ROOM_MAX_W+x0]=sTrail;
            gRoom.underlay[y1*ROOM_MAX_W+x1]=sTrail;
            if (g == GATE_CHASM && s == SIDE_N) {
                /* a pit band through the whole opening, 1 deep */
                room_set(x0, 1, MT_PIT); room_set(x1, 1, MT_PIT);
                room_set(x0, 0, sTrail); room_set(x1, 0, sTrail);
            }
        }
    }

    /* dressing: a great tree or two whose crown lies over the forest
       above its roots; then every open chunk gets its piece; then what
       may stand alone on a tile, narrowing the ways but never closing
       one; then the ground's accents */
#if BART_FOREST_VARIANT == 32
    cohesion_dress(c,arena);
#else
    if (!arena && !blighted) {
        int want = (c->arch == ARCH_GROVE) ? 2 : (rng_range(&sR, 3) != 0) ? 1 : 0, k;
        for (k = 0; k < 40 && want > 0; k++) {
            int cx = rng_range(&sR, CW), cy = 1 + rng_range(&sR, CH - 1);
            if (ckind(cx, cy) == K_OPEN && ckind(cx, cy - 1) != K_WATER && place_great_tree(CX0 + cx * 3, CY0 + cy * 3 - 3))
                want--;
        }
    }
    if (!arena) {
        int cx, cy;
        for (cy = 0; cy < CH; cy++)
            for (cx = 0; cx < CW; cx++)
                if (ckind(cx, cy) == K_OPEN)
                    dress_chunk(cx, cy, pick_variant(c, blighted), blighted);
    }
    if (!blighted) {
        scatter_solid(MT_BUSH, 3 + rng_range(&sR, 3), 120);
        scatter_solid(MT_ROCK_SMALL, 1 + rng_range(&sR, 3), 80);
        scatter_rocks(1 + rng_range(&sR, 2), 60);
        scatter_solid(MT_STUMP, rng_range(&sR, 2), 40);
        scatter_solid(MT_LOG, rng_range(&sR, 2), 40);
        scatter_solid(MT_LANTERN_POST, rng_range(&sR, 2), 40);
        undergrowth(c);
        scatter_floor(MT_TALL_GRASS, 6);
        scatter_floor(MT_MOSS_FLOWERS, 5);
        scatter_floor(MT_MOSS_FLOWERS2, 3);
        if(c->stage>=2) {
            scatter_solid(MT_SICK_STUMP,2,50);
            scatter_solid(MT_SICK_ROCK,2,50);
        }
    } else {
        /* the pack draws stones and bones on grass: the blight keeps to its own */
        scatter_floor(MT_BLIGHT_FLOOR2, 3);
        scatter_solid(MT_SICK_ROCK,2,50);
        scatter_solid(MT_SICK_STUMP,2,50);
    }
    switch (blighted && !arena ? ARCH_COUNT : c->arch) {
        case ARCH_RUINS:
            scatter_solid(MT_PILLAR, 1 + rng_range(&sR, 2), 80);
            scatter_floor(MT_MOSSY_STONE, 10);
            if (rng_range(&sR, 3) == 0)
                scatter_solid(MT_STATUE, 1, 40);
            break;
        case ARCH_THICKET:
            scatter_solid(MT_BUSH, 3, 60);
            break;
        case ARCH_BONEYARD:
            scatter_floor(MT_BONES, 8);
            scatter_rocks(1, 40);
            break;
        case ARCH_POND:
            scatter_rocks(2, 40);
            scatter_floor(MT_MOSS_FLOWERS, 4);
            break;
        case ARCH_ARENA:
            room_set(W / 2 - 9, H / 2 - 5, MT_BLIGHT_CRYSTAL);
            room_set(W / 2 + 8, H / 2 - 5, MT_BLIGHT_CRYSTAL);
            room_set(W / 2 - 9, H / 2 + 5, MT_DEAD_TREE);
            room_set(W / 2 + 8, H / 2 + 5, MT_DEAD_TREE);
            scatter_floor(MT_BLIGHT_POOL, 2);
            break;
        case ARCH_ENTRY:
            scatter_floor(MT_MOSS_FLOWERS, 6);
            if (is_plain(W / 2 - 3, H / 2 + 4))
                room_set(W / 2 - 3, H / 2 + 4, MT_LANTERN_POST);
            if (is_plain(W / 2 + 2, H / 2 + 4))
                room_set(W / 2 + 2, H / 2 + 4, MT_LANTERN_POST);
            break;
        default:
            break;
    }
#endif

    /* keep the door approaches open: two tiles in from each opening */
    for (s = 0; s < 4; s++) {
        int x0, y0, x1, y1, k;
        if (c->gate[s] == GATE_WALL)
            continue;
        roomgen_gate_tiles(s, &x0, &y0, &x1, &y1);
        for (k = 1; k <= 2; k++) {
            int ox = (s == SIDE_E) ? -k : (s == SIDE_W) ? k : 0;
            int oy = (s == SIDE_N) ? k : (s == SIDE_S) ? -k : 0;
            int ax = x0 + ox, ay = y0 + oy, bx = x1 + ox, by = y1 + oy;
            if (interior(ax, ay) && (!passable(ax, ay) || room_get_overlay(ax, ay) != MT_NONE)) {
                room_set(ax, ay, sTrail);
                room_set_overlay(ax, ay, MT_NONE);
            }
            if (interior(bx, by) && (!passable(bx, by) || room_get_overlay(bx, by) != MT_NONE)) {
                room_set(bx, by, sTrail);
                room_set_overlay(bx, by, MT_NONE);
            }
        }
    }

    /* connectivity: flood from the first open door's inner tile, carve to
       any other door that is cut off */
    {
        int sx = -1, sy = -1, pass;
        for (s = 0; s < 4 && sx < 0; s++) {
            int x0, y0, x1, y1;
            if (c->gate[s] == GATE_WALL)
                continue;
            roomgen_gate_tiles(s, &x0, &y0, &x1, &y1);
            sx = x0 + ((s == SIDE_W) ? 1 : (s == SIDE_E) ? -1 : 0);
            sy = y0 + ((s == SIDE_N) ? 1 : (s == SIDE_S) ? -1 : 0);
        }
        if (sx < 0) {
            sx = W / 2;
            sy = H / 2;
        }
#if BART_FOREST_VARIANT >= 6
        sEntryX=sx;sEntryY=sy;
#endif
        for (pass = 0; pass < 3; pass++) {
            bool8 ok = TRUE;
            flood_reach(sx, sy);
            for (s = 0; s < 4; s++) {
                int x0, y0, x1, y1, ix, iy;
                if (c->gate[s] == GATE_WALL)
                    continue;
                roomgen_gate_tiles(s, &x0, &y0, &x1, &y1);
                ix = x0 + ((s == SIDE_W) ? 1 : (s == SIDE_E) ? -1 : 0);
                iy = y0 + ((s == SIDE_N) ? 1 : (s == SIDE_S) ? -1 : 0);
                if (!reached(ix, iy)) {
                    carve_to_center(ix, iy);
                    carve_to_center(sx, sy);
                    ok = FALSE;
                }
            }
            if (ok)
                break;
        }
        flood_reach(sx, sy);
    }

    /* the mystery's mouth: a face of the wall with reached ground below */
    if (gWorld.myst[cell]) {
        int tries, style = MYST_STYLE(gWorld.myst[cell]);
        for (tries = 0; tries < 400; tries++) {
            int mx = 2 + rng_range(&sR, W - 4), my = 4 + rng_range(&sR, H - 7);
            if (mouth_frame_space(mx,my) && sMask[my + 1][mx] == M_FLOOR && is_floor(mx, my + 1) && reached(mx, my + 1) && !near_door(mx, my + 1)) {
                room_set(mx, my, style == MY_CAVE ? MT_MOUTH_CAVE : style == MY_HOLLOW ? MT_MOUTH_HOLLOW : MT_MOUTH_THICKET);
                gSpots.mouth.x = mx;
                gSpots.mouth.y = my;
                gSpots.has_mouth = 1;
                break;
            }
        }
        if (!gSpots.has_mouth) {
            /* Guaranteed task access even when no random wall-face trial
               succeeded: connect a secluded face to the central clearing. */
            int mx = (hash32(gWorld.seed,cell) & 1) ? 4 : W-5, my = 4;
            int ax,ay;
#if BART_FOREST_VARIANT < 6
            int rx=W/2,ry=H/2;
#endif
            /* A whole native wall patch is preferable to widening a frame
               across traversable ground. Its approach can be connected
               without turning the surrounding frame into solid new cells. */
            for(ay=4;ay<H-3;ay++) for(ax=2;ax<W-2;ax++)
                if(mouth_frame_space(ax,ay) && ABS(ax-W/2)>=3 && !near_door(ax,ay+1)) {mx=ax;my=ay;}
#if BART_FOREST_VARIANT < 6
            for(ay=2;ay<H-1;ay++) for(ax=1;ax<W-1;ax++)
                if(reached(ax,ay)) {rx=ax;ry=ay;}
#endif
#if BART_FOREST_VARIANT >= 6
            connect_mouth_approach(mx,my);
#else
            carve_to_center(mx,my+1);
            carve_to_center(rx,ry);
#endif
            sMask[my][mx]=M_WALL;
            room_set(mx,my,style==MY_CAVE ? MT_MOUTH_CAVE : style==MY_HOLLOW ? MT_MOUTH_HOLLOW : MT_MOUTH_THICKET);
            room_set_overlay(mx,my,MT_NONE);
            gSpots.mouth.x=mx; gSpots.mouth.y=my; gSpots.has_mouth=1;
#if BART_FOREST_VARIANT >= 6
            flood_reach(sEntryX,sEntryY);
#else
            flood_reach(W/2,H/2);
#endif
        }
    }
    /* role objects */
    switch (c->role) {
        case ROLE_KEYITEM:
            /* Its reward is earned in the mandatory mystery, not handed
               out by a second free chest in the forest. */
            break;
        case ROLE_CHEST:
        case ROLE_KEYCHEST:
            ensure_fronted_spot(&gSpots.chest);
            gSpots.has_chest = 1;
            room_set(gSpots.chest.x, gSpots.chest.y, (c->flags & CF_CHEST_OPEN) ? MT_CHEST_OPEN : MT_CHEST);
            break;
        case ROLE_NPC_HUNT:
        case ROLE_NPC_FETCH:
            ensure_npc_spot(&gSpots.npc);
            gSpots.has_npc = 1;
            break;
        case ROLE_NPC_TORCH:
            ensure_npc_spot(&gSpots.npc);
            gSpots.has_npc = 1;
            place_quest_torches(c);
            break;
        case ROLE_RELIC:
            /* The pedestal and the layout draw are permanent. Skipping this
               placement after collection shifts the RNG stream and moves
               persistent pockets elsewhere when the player comes back. */
            ensure_spot(&gSpots.relic);
            room_set(gSpots.relic.x, gSpots.relic.y, MT_MOSSY_STONE);
#if BART_FOREST_VARIANT == 32
            /* Keep the permanent dais occupied for every placement pass.
               A spent relic must not admit a different monster candidate,
               advance layout RNG differently, or reseat nearby lamps. */
            room_set_overlay(gSpots.relic.x,gSpots.relic.y,MT_SPARKLE);
#endif
            if (!(c->flags & CF_RELIC_TAKEN)) {
                gSpots.has_relic = 1;
                room_set_overlay(gSpots.relic.x, gSpots.relic.y, MT_SPARKLE);
            }
            break;
        case ROLE_SHRINE:
            if (find_spot(&gSpots.shrine, 300, 2)) {
                gSpots.has_shrine = 1;
                room_set(gSpots.shrine.x, gSpots.shrine.y, MT_STATUE);
                room_set(gSpots.shrine.x, gSpots.shrine.y + 1, (c->flags & CF_SHRINE_USED) ? MT_MOSSY_STONE : MT_SHRINE_PLATE);
                room_set_overlay(gSpots.shrine.x, gSpots.shrine.y + 1, MT_SPARKLE);
            }
            break;
        case ROLE_GOAL:
            gSpots.boss.x = W / 2;
            gSpots.boss.y = H / 2 - 1;
            gSpots.has_boss = 1;
            break;
        default:
            break;
    }
#if BART_FOREST_VARIANT >= 6
    flood_reach(sEntryX,sEntryY);
#endif
    /* Side pockets never hold a mandatory reward. Their entrance is on
       the already-proved connected component, their interior deliberately
       inaccessible until the player returns with the corresponding item. */
    if (!arena && !entry && (hash32(gWorld.seed, cell * 73 + 211) % 5 < 4))
        dig_alcove(cell);
    /* monster spots: the rooms are bigger, so a few more */
    {
        int n = c->density + (c->density ? 2 : 0);
        for (i = 0; i < n && gSpots.spawn_count < 12; i++) {
            Spot sp;
            if (find_spot(&sp, 60, 0))
                gSpots.spawns[gSpots.spawn_count++] = sp;
        }
    }
    /* the map's marks for this cell */
    {
        u8* m = gWorld.mark[cell];
        memset(m, 0, MP_COUNT * 2);
        if (gSpots.has_mouth) { m[MP_MOUTH * 2] = gSpots.mouth.x + 1; m[MP_MOUTH * 2 + 1] = gSpots.mouth.y + 1; }
        if (gSpots.has_npc) { m[MP_NPC * 2] = gSpots.npc.x + 1; m[MP_NPC * 2 + 1] = gSpots.npc.y + 1; }
        if (gSpots.has_chest) { m[MP_CHEST * 2] = gSpots.chest.x + 1; m[MP_CHEST * 2 + 1] = gSpots.chest.y + 1; }
        if (gSpots.has_relic) { m[MP_RELIC * 2] = gSpots.relic.x + 1; m[MP_RELIC * 2 + 1] = gSpots.relic.y + 1; }
        if (gSpots.has_shrine) { m[MP_SHRINE * 2] = gSpots.shrine.x + 1; m[MP_SHRINE * 2 + 1] = gSpots.shrine.y + 1; }
    }
#if BART_FOREST_VARIANT == 32
    forest_paths_refine(cell,&sPath[0][0]);
#endif
    if (!blighted)
        lay_rot(c->stage);
    /* gold on the floor: the wood is rotten, but it shines; white stars
       over the living rooms, a mist over the rotten ones */
    for (i = 0; i < 12; i++) {
        int px = 2 + rng_range(&sR, W - 4), py = 3 + rng_range(&sR, H - 5);
        if (is_floor(px, py))
            room_set_overlay(px, py, MT_SPARKLE);
    }
    for (i = 0; i < (blighted ? 14 : 10); i++) {
        int px = 2 + rng_range(&sR, W - 4), py = 3 + rng_range(&sR, H - 5);
        if (is_floor(px, py))
            room_set_overlay(px, py, blighted ? MT_BLIGHT_MIST : MT_SPARKLE_WHITE);
    }
    /* Skin only after placement, spawn selection and map marks are finished.
       Coordinate hashes add variety without consuming the layout RNG. All
       replacements retain the original type and quarter collision mask. */
    for (y = 0; y < H; y++) {
        for (x = 0; x < W; x++) {
            u16 mt = room_get(x, y);
            u32 ink = hash32(gWorld.seed, cell * 7919 + y * W + x);
            if (mt == MT_BLIGHT_FLOOR || mt == MT_BLIGHT_FLOOR2) {
                int dx=x-W/2,dy=y-H/2;
                bool8 heart_vein=arena && ((ABS(dx*2+dy)%7==0) || (ABS(dx-dy*2)%9==0) ||
                                        (dx*dx+dy*dy>=25 && dx*dx+dy*dy<=36));
                room_set(x,y,heart_vein ? MT_FOREST_ROT7 : MT_FOREST_ROT0+ink%8);
            }
            else if (mt == MT_CANOPY || mt == MT_CANOPY2)
                room_set(x, y, MT_FOREST_CANOPY0 + ((x + (gWorld.seed & 1)) & 1) + 2 * ((y + ((gWorld.seed >> 1) & 1)) & 1));
            else if (blighted && mt == MT_PIT)
                room_set(x, y, MT_FOREST_BLIGHT_PIT);
            else if ((blighted || c->stage >= 2) && mt == MT_DEAD_TREE) {
                u16 base = gRoom.underlay[y * ROOM_MAX_W + x];
                if (base == MT_NONE || metatile_type[base] != TT_FLOOR)
                    gRoom.underlay[y * ROOM_MAX_W + x] = blighted ? MT_FOREST_ROT0 + ink % 8 : MT_MOSS0 + ink % 3;
                room_set(x, y, MT_FOREST_BLIGHT_DEAD_TREE);
            }
            else if ((blighted || c->stage >= 2) && mt == MT_BLIGHT_VEIN)
                room_set(x, y, MT_FOREST_BLIGHT_VEIN0 + ink % 8);
        }
    }
    if (blighted)
        skin_blight_trees(cell);
#if BART_FOREST_VARIANT >= 6
    finish_log_pairs();
    place_root_arch(cell);
#endif
#if BART_FOREST_VARIANT == 32
    cohesion_lights(cell);
    cohesion_sources();
    cohesion_measure();
    if(c->role==ROLE_RELIC && (c->flags&CF_RELIC_TAKEN))
        room_set_overlay(gSpots.relic.x,gSpots.relic.y,MT_NONE);
#endif
    if (render)
        room_render();
}

void roomgen_build(int cell) {
    roomgen_build_internal(cell, TRUE);
}

/* The same placement pass supplies map locations; no guessed central
   markers. This scratch snapshot is only used while the game is paused.
   Full builds write only this room's marks in World and do not spawn actors.
   Suppressing room_render keeps BG characters/maps and live animation intact.
   Generator scratch is disposable after a build, as for terrain preview. */
static Room sPreviewRoom EWRAM_BSS;
static bool8 (*sContentProbe)(int cell) EWRAM_BSS;
static bool8 sContentProbeResult EWRAM_BSS;
static u8 sContentMask[H][W] EWRAM_BSS;
static u8 sContentPath[H][W] EWRAM_BSS;
void roomgen_preview_details(int cell, u8* marks, const u8** mask, const u8** path) {
    RoomSpots previous_spots;
    u8 previous_marks[MP_COUNT * 2];
    Rng previous_rng;
#if BART_FOREST_VARIANT == 32
    u16 previous_cohesion[16];
#endif
    if (cell < 0 || cell >= CELLS) {
        memset(marks, 0, MP_COUNT * 2);
        if (mask) *mask = 0;
        if (path) *path = 0;
        return;
    }
    sPreviewRoom = gRoom;
    previous_spots = gSpots;
    memcpy(previous_marks, gWorld.mark[cell], sizeof(previous_marks));
    previous_rng = sR;
#if BART_FOREST_VARIANT == 32
    memcpy(previous_cohesion,gForestCohesionInfo,sizeof(previous_cohesion));
#endif
    roomgen_build_internal(cell, FALSE);
    if(sContentProbe)sContentProbeResult=sContentProbe(cell);
    memcpy(marks, gWorld.mark[cell], MP_COUNT * 2);
    if (mask) *mask = &sMask[0][0];
    if (path) *path = &sPath[0][0];
    memcpy(gWorld.mark[cell], previous_marks, sizeof(previous_marks));
    gRoom = sPreviewRoom;
    gRoomRevision++;gRoomTorchesDirty=1; /* invalidate restored-room query caches */
    gSpots = previous_spots;
    sR = previous_rng;
#if BART_FOREST_VARIANT == 32
    memcpy(gForestCohesionInfo,previous_cohesion,sizeof(previous_cohesion));
#endif
}

void roomgen_preview_events(int cell, u8* marks) {
    roomgen_preview_details(cell, marks, 0, 0);
}

bool8 roomgen_content_reserved(int x,int y) {
    if(!inside(x,y)||sPath[y][x])return TRUE;
    return roomgen_content_landmark_reserved(x,y);
}
bool8 roomgen_content_landmark_reserved(int x,int y) {
    if(!inside(x,y)||near_door(x,y))return TRUE;
#if BART_FOREST_VARIANT >= 6
    if(required_reserved(x,y))return TRUE;
#endif
    return FALSE;
}

bool8 roomgen_content_probe(int cell,bool8 (*probe)(int cell)) {
    Cell previous;u8 previous_myst,previous_dirty,marks[MP_COUNT*2];u32 revision;
    int x,y;bool8 result;
    if(cell<0||cell>=CELLS||!probe||sContentProbe)return FALSE;
    previous=gWorld.cells[cell];previous_myst=gWorld.myst_flags[cell];
    revision=gRoomRevision;previous_dirty=gRoomTorchesDirty;
    memcpy(sContentMask,sMask,sizeof(sMask));memcpy(sContentPath,sPath,sizeof(sPath));
    /* Admission is a seed-layout question. Later opened gates, claimed
       furniture or solved trials must not move the selected quest giver. */
    gWorld.cells[cell].opened=0;gWorld.cells[cell].flags=0;gWorld.myst_flags[cell]=0;
    sContentProbe=probe;sContentProbeResult=FALSE;
    roomgen_preview_details(cell,marks,0,0);
    result=sContentProbeResult;sContentProbe=0;
    gWorld.cells[cell]=previous;gWorld.myst_flags[cell]=previous_myst;
    memcpy(sMask,sContentMask,sizeof(sMask));memcpy(sPath,sContentPath,sizeof(sPath));
    /* room_clear on the temporary room also clears optional fine masks. */
    room_shapes_clear();
    for(y=0;y<gRoom.h;y++)for(x=0;x<gRoom.w;x++)room_shape_tile(x,y,room_get(x,y));
    gRoomRevision=revision;gRoomTorchesDirty=previous_dirty;
    return result;
}
