/* Original BARTGAME soundtrack: native recorded mix streamed straight from
   ROM to the GBA FIFO. No runtime decoder, mixer, sample RAM or DMA3 use.
   Timer0=32768Hz; Timer1 counts actual consumed samples. A VBlank heartbeat
   keeps looping safe even while room construction blocks normal game logic.
   The PCM guard contains the loop continuation, so there is no silent tail.
   Pulse1/noise retain the existing gameplay SFX; pulse2/wave are used only before PCM starts. */
#include "gba.h"
#include "video.h"
#include "sound.h"
#include "original_music_data.h"

#define REG_FIFO_A REG32(0xA0)
#define REG_DMA1SAD REG32(0xBC)
#define REG_DMA1DAD REG32(0xC0)
#define REG_DMA1CNT REG32(0xC4)
#define REG_TM1CNT_L REG16(0x104)
#define REG_TM1CNT_H REG16(0x106)
#define PCM_CONTROL 0x0306u /* PSG100%, FIFO_A100%, A routed both speakers */
#define PCM_FIFO_RESET 0x0800u
#define PCM_DMA_CONTROL 0xB6400000u /* special,32bit,repeat,destination fixed */

/* Read-only capture diagnostics. These are never external control requests. */
volatile u16 gOriginalMusicBgm, gOriginalMusicTrack;
volatile u32 gOriginalMusicSamples, gOriginalMusicLoops, gOriginalMusicDmaOffset;

static const OriginalSong* sSong;
static u16 sSampleCounter;
static u8 sSfxTimer, sSfxCur, sPulseHeld, sNoiseHeld;
static void (*sPriorVBlankHook)(void);

static void music_channels_off(void) {
    REG_SOUND2CNT_L=0;
    REG_SOUND2CNT_H=0x8000;
    REG_SOUND3CNT_H=0;
}

/* Caller holds IRQ exclusion or is already inside VBlank. Only DMA1 and
   timers0/1 are touched; video DMA3 and profiler timers2/3 are independent. */
static void pcm_begin(const OriginalSong* song,u32 sample) {
    sample &= ~3u; /* DMA word alignment, at most3 samples (<0.1ms) backward */
    REG_TM0CNT_H=0;
    REG_TM1CNT_H=0;
    REG_DMA1CNT=0;
    REG_SOUNDBIAS=0x0200; /* synchronous9-bit32768Hz PWM */
    REG_SOUNDCNT_H=PCM_CONTROL|PCM_FIFO_RESET;
    REG_DMA1SAD=(u32)(song->pcm+sample);
    REG_DMA1DAD=REG_BASE+0xA0;
    REG_DMA1CNT=PCM_DMA_CONTROL;
    REG_TM1CNT_L=0;
    REG_TM1CNT_H=0x0084; /* enable, cascade from sample timer0 */
    sSampleCounter=0;
    gOriginalMusicSamples=sample;
    gOriginalMusicDmaOffset=sample;
    REG_TM0CNT_L=0xFE00;
    REG_TM0CNT_H=0x0080;
}

/* Runs once per physical VBlank, including logic overruns and modal menus.
   At32768 samples/sec a16-bit difference spans two seconds; VBlank samples
   it about60 times/sec, so ordinary counter wrap is unambiguous. */
void sound_vblank(void) {
    const OriginalSong* song=sSong;
    if (song) {
        u16 count=REG_TM1CNT_L;
        u32 position=gOriginalMusicSamples+(u16)(count-sSampleCounter);
        sSampleCounter=count;
        if (position>=song->samples) {
            position=song->loop_sample+(position-song->samples);
            gOriginalMusicLoops++;
            /* The musical guard has already played this overrun. Repoint at
               its corresponding loop position, never reset to the loop head. */
            pcm_begin(song,position);
        } else gOriginalMusicSamples=position;
    }
    if (sPriorVBlankHook) sPriorVBlankHook();
}

void sound_init(void) {
    REG_TM0CNT_H=0;
    REG_TM1CNT_H=0;
    REG_DMA1CNT=0;
    REG_SOUNDCNT_X=0x0080;
    REG_SOUNDCNT_L=0xFF77;
    REG_SOUNDCNT_H=PCM_FIFO_RESET|2;
    REG_SOUNDBIAS=0x0200;
    REG_SOUND1CNT_H=0;
    REG_SOUND1CNT_X=0x8000;
    REG_SOUND4CNT_L=0;
    REG_SOUND4CNT_H=0x8000;
    music_channels_off();
    sSong=NULL;
    sSampleCounter=0;
    sSfxTimer=sSfxCur=sPulseHeld=sNoiseHeld=0;
    gOriginalMusicBgm=gOriginalMusicTrack=0;
    gOriginalMusicSamples=gOriginalMusicLoops=gOriginalMusicDmaOffset=0;
    if (gVBlankHook!=sound_vblank) sPriorVBlankHook=gVBlankHook;
    gVBlankHook=sound_vblank;
}

static void ch1(u16 sweep, u16 env, u16 freq) {
    sPulseHeld=(env&0x0700)==0; /* period0 has no automatic decay */
    REG_SOUND1CNT_L = sweep;
    REG_SOUND1CNT_H = env;
    REG_SOUND1CNT_X = freq | 0x8000;
}

static void ch4(u16 env, u16 poly) {
    sNoiseHeld=(env&0x0700)==0;
    REG_SOUND4CNT_L = env;
    REG_SOUND4CNT_H = poly | 0x8000;
}

void sfx_play(int id) {
    int priority = id == SFX_PLATE ? SFX_MENU : id;
    if (sSfxTimer && priority < sSfxCur)
        return;
    sSfxCur = priority;
    sSfxTimer = 8;
    switch (id) {
        case SFX_SWORD: ch1(0x0039, 0xC180, 0x0600); break;
        case SFX_HURT: ch1(0x002E, 0xA1C0, 0x0400); ch4(0xA100, 0x0057); break;
        case SFX_ROLL: ch1(0x0017, 0x6280, 0x0300); break;
        case SFX_BUMP: ch4(0x7100, 0x0045); break;
        case SFX_FALL: ch1(0x003F, 0xD2C0, 0x0580); break;
        case SFX_ITEM: ch1(0x0000, 0xF080, 0x06C0); sSfxTimer = 20; break;
        case SFX_JUMP: ch1(0x0014, 0x7280, 0x0420); break;
        case SFX_HIT: ch4(0xC100, 0x0036); ch1(0x0039, 0x8180, 0x0500); break;
        case SFX_KILL: ch4(0xF200, 0x0067); sSfxTimer = 12; break;
        case SFX_PICKUP: ch1(0x0000, 0x8180, 0x0700); break;
        case SFX_HEART: ch1(0x0000, 0xA180, 0x0680); break;
        case SFX_KEY: ch1(0x0000, 0xB1C0, 0x0720); sSfxTimer = 14; break;
        case SFX_DOOR: ch4(0xA300, 0x0047); ch1(0x0040, 0x9280, 0x0200); break;
        case SFX_BOMB_SET: ch1(0x0000, 0x5080, 0x0580); break;
        case SFX_BOMB: ch4(0xF700, 0x0074); sSfxTimer = 30; break;
        case SFX_TEXT: ch1(0x0000, 0x3080, 0x0740); sSfxTimer = 2; break;
        case SFX_MENU: ch1(0x0000, 0x6080, 0x0700); break;
        case SFX_SPIT: ch4(0x6100, 0x0032); break;
        case SFX_LAMP: ch4(0x9300, 0x0024); ch1(0x0020, 0x7280, 0x0400); break;
        case SFX_SECRET: ch1(0x0000, 0xF1C0, 0x0740); sSfxTimer = 24; break;
        case SFX_CHEST: ch1(0x0000, 0xC180, 0x0640); sSfxTimer = 16; break;
        case SFX_PLATE: ch4(0x5100, 0x0024); ch1(0x0038, 0x5180, 0x05A0); sSfxTimer = 5; break;
        case SFX_BOSS_HIT: ch4(0xE200, 0x0056); ch1(0x0037, 0xB1C0, 0x0380); break;
        case SFX_WIN: ch1(0x0000, 0xF0C0, 0x0700); sSfxTimer = 40; break;
        default: break;
    }
}

void bgm_play(int id) {
    u16 ime;
    const OriginalSong* song;
    if ((unsigned)id>=BGM_COUNT) id=BGM_NONE;
    if (id==gOriginalMusicBgm) return;
    ime=REG_IME;REG_IME=0;
    sSong=NULL;
    REG_TM0CNT_H=0;
    REG_TM1CNT_H=0;
    REG_DMA1CNT=0;
    REG_SOUNDCNT_H=PCM_FIFO_RESET|2;
    music_channels_off();
    gOriginalMusicBgm=id;
    gOriginalMusicLoops=0;
    gOriginalMusicSamples=gOriginalMusicDmaOffset=0;
    song=&gOriginalSongs[id];
    gOriginalMusicTrack=song->source_id;
    if (song->pcm) {
        sSong=song;
        pcm_begin(song,0);
    }
    REG_IME=ime;
}

void bgm_stop(void) {
    bgm_play(BGM_NONE);
}

void sound_update(void) {
    if (sSfxTimer && --sSfxTimer==0) {
        /* Period0 envelopes hold forever in hardware. End only those notes
           at their declared SFX timeout; naturally decaying tails continue. */
        if (sPulseHeld) {
            REG_SOUND1CNT_H=0;
            REG_SOUND1CNT_X=0x8000;
            sPulseHeld=0;
        }
        if (sNoiseHeld) {
            REG_SOUND4CNT_L=0;
            REG_SOUND4CNT_H=0x8000;
            sNoiseHeld=0;
        }
    }
    /* Music is maintained by the existing VBlank-hook chain. The menu's
       input hook calls its saved hook, so browsing never pauses a track. */
}

/* semitone 0 = C2 (65.4 Hz). GBA square freq register: 2048 - 131072/f */
static const u16 sNoteFreq[60] = {
    44, 156, 262, 363, 457, 547, 631, 710, 786, 854, 923, 986,          /* C2..B2 */
    1046, 1102, 1155, 1205, 1253, 1297, 1339, 1379, 1417, 1452, 1486, 1517, /* C3..B3 */
    1546, 1575, 1602, 1627, 1650, 1673, 1694, 1714, 1732, 1750, 1767, 1783, /* C4..B4 */
    1798, 1812, 1825, 1837, 1849, 1860, 1871, 1881, 1890, 1899, 1907, 1915, /* C5..B5 */
    1923, 1930, 1936, 1943, 1949, 1954, 1959, 1964, 1969, 1974, 1978, 1982, /* C6..B6 */
};

/* Opening score. Absolute VBlanks let the music breathe between cuts.
   R cuts a note. HOLD lets the envelope ring out. */
enum { R = 0xff, HOLD = 0xfd };
static const struct {
    u16 frame;
    u8 melody, env, bass;
} sOverture[] = {
    /* A little E-flat major toast. The third drops at the shock. */
    {   0, 27, 0x53, 15 }, {  18, 31, 0x42, R }, {  36, 34, 0x43, 22 },
    {  54, 39, 0x54, R }, {  72, 34, 0x43, 19 }, {  90, 31, 0x43, R },
    { 108, 27, 0x55, 15 }, { 132, HOLD, 0, R },
    { 150, 30, 0x76, 12 }, { 180, R, 0, R },
    { 195, 27, 0x43, HOLD }, { 211, 25, 0x43, HOLD }, { 225, 22, 0x43, HOLD },
    { 237, 21, 0x43, HOLD }, { 249, 51, 0x54, HOLD }, { 263, 51, 0x22, HOLD },
    /* The Wizard's tritone, then little chromatic shoots. */
    { 300, 27, 0x57, 15 }, { 342, 21, 0x57, HOLD }, { 382, R, 0, R },
    { 405, 18, 0x43, 12 }, { 429, 19, 0x33, R }, { 441, 20, 0x32, HOLD },
    { 462, 21, 0x43, 15 }, { 486, 22, 0x33, R }, { 498, 23, 0x32, HOLD },
    { 516, 24, 0x43, 18 }, { 540, 25, 0x33, R }, { 552, 26, 0x32, HOLD },
    { 570, 27, 0x55, 15 }, { 600, R, 0, R },
    /* The seed rings like the Grail. Its echoes fall down the shaft. */
    { 699, 39, 0x45, HOLD }, { 707, 46, 0x34, HOLD }, { 715, 51, 0x45, HOLD },
    { 747, 51, 0x24, HOLD }, { 780, 46, 0x44, 15 }, { 801, 46, 0x24, R },
    { 828, 42, 0x44, 13 }, { 849, 42, 0x24, R },
    { 876, 39, 0x44, 12 }, { 897, 39, 0x24, R },
    { 924, 37, 0x44, 10 }, { 945, 37, 0x24, R },
    { 972, 34, 0x44, 8 }, { 993, 34, 0x24, R },
    /* Bloom answers in minor. The Wizard cuts in once more. */
    { 1110, 27, 0x43, 15 }, { 1128, 30, 0x42, HOLD }, { 1146, 34, 0x43, R },
    { 1164, 39, 0x55, 18 }, { 1182, 42, 0x43, HOLD }, { 1200, 46, 0x45, R },
    { 1230, 27, 0x57, 15 }, { 1272, 21, 0x57, HOLD }, { 1314, 22, 0x37, R },
    { 1344, 27, 0x46, 15 }, { 1386, 39, 0x24, R },
};

void intro_sound(int tick) {
    static int next;
    if (tick == 0) {
        /* A hollow organ for the bass. Write bank 0 while 1 is selected. */
        REG_SOUND3CNT_L = 0x0040;
        WAVE_RAM[0] = 0x02468ACE;
        WAVE_RAM[1] = 0xFFFFFFFF;
        WAVE_RAM[2] = 0xFDB97531;
        WAVE_RAM[3] = 0x00000000;
        REG_SOUND3CNT_L = 0x0080;
        next = 0;
    }
    while (next < ARRAY_COUNT(sOverture) && sOverture[next].frame <= tick) {
        int melody = sOverture[next].melody;
        int bass = sOverture[next].bass;
        if (melody != HOLD) {
            REG_SOUND2CNT_L = melody == R ? 0 : (sOverture[next].env << 8) | 0x80;
            REG_SOUND2CNT_H = melody == R ? 0x8000 : 0x8000 | sNoteFreq[melody];
        }
        if (bass != HOLD) {
            REG_SOUND3CNT_H = bass == R ? 0 : 0x6000; /* distant organ, 25% */
            if (bass != R)
                REG_SOUND3CNT_X = 0x8000 | sNoteFreq[bass];
        }
        next++;
    }

    /* Leave the square with sweep and the noise channel to the action. */
    switch (tick) {
        case 91: case 125: ch1(0x15, 0x5180, 1080); ch4(0x3100, 0x55); break; /* gulps */
        case 150: ch1(0x00, 0x6580, sNoteFreq[31]); ch4(0x6200, 0x43); break;
        case 195: ch1(0x4f, 0x46c0, sNoteFreq[34]); break; /* keeling over */
        case 249: ch1(0x00, 0x5480, sNoteFreq[58]); ch4(0x5100, 0x23); break;
        case 276: ch1(0x29, 0x7280, 1000); ch4(0x9200, 0x67); break;
        case 390: case 451: case 520: ch4(0x4300, 0x56); break;
        case 413: case 478: case 531: case 564: ch1(0x16, 0x3180, 1300); break;
        case 436: case 502: case 546: case 581: ch1(0x25, 0x4180, 920); break;
        case 600: ch4(0x5700, 0x36); break; /* ash */
        case 637: ch4(0x3600, 0x43); break;
        case 669: ch4(0x2500, 0x25); break;
        case 699: case 1200: ch1(0x00, 0x4680, sNoteFreq[51]); break;
        case 780: ch1(0x5f, 0x37c0, sNoteFreq[39]); break;
        case 1050: ch4(0x8300, 0x45); ch1(0x1c, 0x6180, 1520); break; /* splash */
        case 1056: ch4(0x4200, 0x33); break;
        case 1071: case 1086: ch1(0x16, 0x3180, 1580); break;
    }
}

void intro_silence(void) {
    REG_SOUND1CNT_H = 0;
    REG_SOUND1CNT_X = 0x8000;
    REG_SOUND4CNT_L = 0;
    REG_SOUND4CNT_H = 0x8000;
    music_channels_off();
    REG_SOUND3CNT_L = 0;
}
