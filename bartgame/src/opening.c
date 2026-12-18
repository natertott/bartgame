/* The opening borrows both mode 4 pages before tiles_init. One page
   stays on screen while DMA draws the next into the other. The prompt
   lives in the 16K of OBJ tiles still available in bitmap modes. */
#include "gba.h"
#include "opening.h"
#include "sound.h"
#include "video.h"

#define PROMPT_TILE 512

/* tools/build_opening.py: lengths and offsets in 32-bit words. */
extern const u32 _binary_opening_bin_start[];

static const u32* draw_page(const u32* p, int page) {
    vu32* pixels = (vu32*)CHARBLOCK(0) + page * (0xa000 / 4);
    while (*p) {
        unsigned span = *p++;
        int words = span >> 16;
        dma3_copy32(p, pixels + (span & 0xffff), words * 4);
        p += words;
    }
    return p + 1;
}

void opening_play(void) {
    const u32* p = _binary_opening_bin_start;
    int duration = *p++;
    int hold = *p++;
    int presses = 0;
    int tick, page = 0;
    u16 control = DCNT_MODE4 | DCNT_BG2 | DCNT_OBJ | DCNT_OBJ_1D;
    dma3_copy32(p, MEM_PAL_OBJ, 32);
    p += 8;
    dma3_copy32(p, OBJ_TILE(PROMPT_TILE), 256);
    p += 64;

    REG_BG2CNT = BGCNT_PRIO(2);
    REG_BG2PA = REG_BG2PD = 256;
    REG_BG2PB = REG_BG2PC = 0;
    REG_BG2X = REG_BG2Y = 0;
    REG_BLDCNT = (3 << 6) | (1 << 2) | (1 << 5); /* BG2 and index 0 (backdrop) */
    dma3_copy32(p, MEM_PAL_BG, 512);
    p = draw_page(p + 128, page);
    for (tick = 0; tick < duration; tick++) {
        frame_wait();
        input_read();
        if (gKeysDown & KEY_A) {
            if (++presses == 3)
                break;
            gOam[0].attr0 = ATTR0_WIDE | ATTR0_Y(140);
            gOam[0].attr1 = ATTR1_SIZE(2) | ATTR1_X(204);
            gOam[0].attr2 = ATTR2_TILE(PROMPT_TILE);
            oam_flush();
        }
        intro_sound(tick);
        REG_BLDY = CLAMP(16 - (duration - tick) * 16 / 60, 0, 16);
        if (tick % hold == 0) {
            REG_DISPCNT = control | (page ? DCNT_PAGE1 : 0);
            if (tick + hold < duration) {
                page ^= 1;
                p = draw_page(p, page);
            }
        }
    }
    intro_silence();
    oam_clear();
    oam_flush();
    /* Show a black backdrop until the title is ready. */
    REG_DISPCNT = DCNT_MODE0;
    dma3_fill32(0, MEM_PAL_BG, 512);
    REG_BLDY = REG_BLDCNT = 0;
}
