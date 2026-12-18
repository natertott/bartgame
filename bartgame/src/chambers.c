#include "chambers.h"
#include "room.h"
#include "util.h"

/* Each material exports the same sequence of pictures. Keep footprints,
   ownership of the overlay, and all room mutation logic on the original IDs. */
enum { STRIDE = MT_MYST_HEARTWOOD_FLOOR0 - MT_MYST_GROTTO_FLOOR0 };
_Static_assert(MT_MYST_ARBOR_FLOOR0-MT_MYST_HEARTWOOD_FLOOR0 == STRIDE &&
               MT_MYST_CLOISTER_FLOOR0-MT_MYST_ARBOR_FLOOR0 == STRIDE &&
               MT_MYST_GROTTO_LAMP-MT_MYST_GROTTO_FLOOR0+1 == STRIDE,
               "chamber material order");
static struct { u32 seed; u16 offset; u8 layout, split; } sArt EWRAM_BSS;

/* A workroom can be mirrored. Anchor its inlays to the actual goal
   and machinery locations. Never replace a special floor or overlay. */
static u8 sInsets[ROOM_MAX_W * ROOM_MAX_H] EWRAM_BSS;
_Static_assert(STRIDE < 256, "workroom inlay index");

static void mark_patch(int x, int y, int picture) {
    for (int j=-1;j<=1;j++) {
        for (int i=-1;i<=1;i++) {
            if ((unsigned)(x+i)>=gRoom.w || (unsigned)(y+j)>=gRoom.h)continue;
            int k=(y+j)*ROOM_MAX_W+x+i;
            int part=(j+1)*3+i+1;
            /* Neighboring split pads are two tiles apart. Share the
               facing roots in the gap, keeping the pads themselves clear. */
            if (picture==MT_MYST_GROTTO_ROOT0 && i==-1 &&
                sInsets[k]==MT_MYST_GROTTO_ROOT0-MT_MYST_GROTTO_FLOOR0+part+2)
                continue;
            sInsets[k]=picture-MT_MYST_GROTTO_FLOOR0+part;
        }
    }
}

void chamber_inlay(int x, int y, bool8 reward) {
    mark_patch(x,y,reward?MT_MYST_GROTTO_DAIS0:MT_MYST_GROTTO_SOCKET0);
}

void chamber_begin(int material, int layout, u32 seed) {
    sArt.offset = material*STRIDE;
    sArt.layout = layout;
    sArt.seed = seed;
    sArt.split = FALSE;
    if (layout==CH_WORKS) {
        memset(sInsets,0,sizeof(sInsets));
        for (int y=0;y<gRoom.h;y++)for(int x=0;x<gRoom.w;x++)
            if (room_get(x,y)==MT_LH_CLONE_PLATE) {
                mark_patch(x,y,MT_MYST_GROTTO_ROOT0);
                sArt.split=TRUE;
            }
    }
}

static int wall(int x,int y,int cx,int top,int bottom) {
    int dx = x-cx;
    if(y==bottom && (dx==-2 || dx==1))return MT_MYST_GROTTO_LAMP;
    if(y==top) {
        if(ABS(dx)<=1)return MT_MYST_GROTTO_CREST0+dx+1;
        if(ABS(dx)==3)return MT_MYST_GROTTO_LAMP;
        return MT_MYST_GROTTO_FACE0+(x&1);
    }
    if (y==bottom && (dx==-3 || dx==2))return MT_MYST_GROTTO_KEY;
    if(y>top && y<bottom) {
        if(y==13 && sArt.layout>=CH_CREAM_PLATES && sArt.layout<=CH_CREAM_BATTLE)
            return (dx==-2 || dx==1) ? MT_MYST_GROTTO_LAMP : MT_MYST_GROTTO_FACE0+(x&1);
        if((x==0 || x==gRoom.w-1) && y==top+3)return MT_MYST_GROTTO_LAMP;
        if(gRoom.w==32 && (y==8 || y==14 || y==20) && (x==1 || x==30))
            return MT_MYST_GROTTO_LAMP;
        if(gRoom.w==32 && x>=2 && x<30 && (x+3*y)%5==0)
            return MT_MYST_GROTTO_KEY;
        return MT_MYST_GROTTO_FACE0+(x&1);
    }
    return MT_MYST_GROTTO_WALL0+((x+y)&1);
}

static int floor_picture(int x,int y,int cx,int cy,int top,int bottom,int side) {
    int dx=x-cx,dy=y-cy,ax=ABS(dx),ay=ABS(dy);
    int kind=sArt.layout;
    bool8 large=gRoom.w==32;
    if (kind==CH_WORKS && sInsets[y*ROOM_MAX_W+x])
        return MT_MYST_GROTTO_FLOOR0+sInsets[y*ROOM_MAX_W+x];
    if (kind==CH_POOL && ax<=1 && ay<=1)
        return MT_MYST_GROTTO_POOL0+(dy+1)*3+dx+1;
    /* Mirror the flower beds across the centerline of the two stairs.
       Keep them in predictable recesses outside the entry runner. */
    int lateral=dx<0?-1-dx:dx;
    if (gRoom.w>=15 && lateral>=3 && lateral<=5 && y>=bottom-2 && y<bottom)
        return (dx<0?MT_MYST_GROTTO_FLOWERS0:MT_MYST_GROTTO_FLOWERS_E0)+
            (y-bottom+2)*3+(dx<0?5-lateral:lateral-3);
    if (kind==CH_WORKS && !sArt.split && y==bottom-4 && lateral>=2 && lateral<=5)
        return MT_MYST_GROTTO_CHAIN;
    if (kind==CH_WORKS && (x==3 || x==28) && y>=5 && y<=19)
        return MT_MYST_GROTTO_RUG0+(x==28);
    if (kind==CH_WORKS && (y==4 || y==20) && (lateral>=6 && lateral<=12))
        return y==4?MT_MYST_GROTTO_BAND_N:MT_MYST_GROTTO_BAND_S;
    if (kind==CH_WORKS && (x==6 || x==25) && (y==7 || y==15))
        return MT_MYST_GROTTO_GROWTH;
    /* Four brass rosettes connect the Learn and Recall rooms. */
    if (kind==CH_MEMORY && x>=7 && x<=23 && y>=9 && y<=11) {
        int k=(x-7)&3;
        if(k==0)return y==10?MT_MYST_GROTTO_CHAIN:MT_MYST_GROTTO_FLOOR2;
        return MT_MYST_GROTTO_DAIS0+(y-9)*3+k-1;
    }
    if (kind==CH_CREAM_PLATES && x>=9 && x<=23 && y>=15 && y<=17) {
        int k=(x-9)&3;
        if(k<3)return MT_MYST_GROTTO_DAIS0+(y-15)*3+k;
    }
    if (kind==CH_POTS && large && x>=6 && x<=24 && y>=6 && y<=16) {
        int k=(x-6)&7,l=(y-6)&7;
        if(k<3 && l<3)return MT_MYST_GROTTO_DAIS0+l*3+k;
    }
    if (kind==CH_CENSERS && large && x>=7 && x<=25 && y>=9 && y<=11) {
        int k=(x-7)&7;
        if(k<3)return MT_MYST_GROTTO_DAIS0+3*(y-9)+k;
    }
    if (kind==CH_CREAM_BATTLE && ax<=2 && y>=15 && y<=19)
        return MT_MYST_GROTTO_WHEEL0+(y-15)*5+dx+2;
    if (kind==CH_SEALS && y>=9 && y<=11 && ((x>=11 && x<=13)||(x>=18 && x<=20)))
        return MT_MYST_GROTTO_DAIS0+(y-9)*3+x-(x<15?11:18);
    if (large && (kind==CH_ALTAR||kind==CH_ARENA||kind==CH_POOL) && dy>=-1 && dy<=0) {
        int start=kind==CH_POOL?2:3;
        if (ax>=start && ax<start+3)
            return (dx<0?MT_MYST_GROTTO_WING0:MT_MYST_GROTTO_WING_E0)+
                (dy+1)*3+(dx<0?start+2-ax:ax-start);
    }
    if (kind==CH_MEMORY && large && (y==7 || y==13) && x>=9 && x<=21)
        return y==7?MT_MYST_GROTTO_BAND_N:MT_MYST_GROTTO_BAND_S;
    if (kind==CH_BOARD && x>=6 && x<=24 && y>=7 && y<=13)
        return MT_MYST_GROTTO_FLOOR0+(y&1)*3+x%3;
    if ((kind==CH_ARENA || (large && kind==CH_ALTAR)) && ax<=2 && ay<=2)
        return MT_MYST_GROTTO_WHEEL0+(dy+2)*5+dx+2;
    if (kind!=CH_WORKS && kind!=CH_MEMORY && kind!=CH_POOL && ax<=1 && ay<=1)
        return MT_MYST_GROTTO_DAIS0+(dy+1)*3+dx+1;
    /* A woven runner, short in the little Forest shrines, leads the
       eye from the paired south stairs to the reading stand. */
    int hem=bottom-(large?5:3);
    if (kind==CH_WORKS)hem=bottom-(sArt.split?1:3);
    if (y>cy+1 && y>=hem && y<bottom && dx>=-2 && dx<=1) {
        if(dx==-2 || dx==1)return MT_MYST_GROTTO_RUG0+(dx==1);
        return y==hem?MT_MYST_GROTTO_RUG3:MT_MYST_GROTTO_RUG2;
    }
    if (large && (kind==CH_ARENA || kind==CH_SEALS || kind==CH_ALTAR ||
                  kind==CH_MEMORY || kind==CH_POTS || kind==CH_CENSERS)) {
        if ((y==5 || y==17) && x>=5 && x<=26)return y==5?MT_MYST_GROTTO_BAND_N:MT_MYST_GROTTO_BAND_S;
        if ((x==5 || x==26) && y>=6 && y<17)return MT_MYST_GROTTO_RUG0+(x==26);
    }
    int right=gRoom.w-1-side;
    u32 h=hash32(sArt.seed,x+y*32);
    if ((x==side||x==right||y==top+1||y==bottom-1) && (h&3)==0 && (x+y)%2)
        return MT_MYST_GROTTO_GROWTH;
    if (y==top+1)return MT_MYST_GROTTO_EDGE0;
    if (x==right)return MT_MYST_GROTTO_EDGE1;
    if (y==bottom-1)return MT_MYST_GROTTO_EDGE2;
    if (x==side)return MT_MYST_GROTTO_EDGE3;
    if (large && (h&63)==0 && (ax>6||ay>6) && kind!=CH_BOARD)
        return MT_MYST_GROTTO_GROWTH;
    return MT_MYST_GROTTO_FLOOR0+(y&1)*3+x%3;
}

u16 chamber_picture(int x,int y,u16 ground) {
    bool8 large=gRoom.w==32;
    int cx=gRoom.w/2,cy=large?11:gRoom.h/2;
    int top=large?2:1,bottom=large?22:gRoom.h-1;
    if (ground>=MT_CAVE_WALL && ground<=MT_THICKET_FLOOR_CHEST) {
        int part=(ground-MT_CAVE_WALL)%10;
        if (part<=1)return sArt.offset+wall(x,y,cx,top,bottom);
        if (part==4)return sArt.offset+MT_MYST_GROTTO_PILLAR;
        if (part==6)return sArt.offset+MT_MYST_GROTTO_STEP_L+(x==cx);
        if (part==7 && sArt.layout==CH_BOARD)return sArt.offset+MT_MYST_GROTTO_RUG2;
    } else if (ground>=MT_CAVE_CROWN && ground<=MT_THICKET_SPRING) {
        int part=(ground-MT_CAVE_CROWN)%17;
        if (!part)return sArt.offset+wall(x,y,cx,top,bottom);
        if (part==16)return ground;
    } else if (ground>MT_MOSS2) {
        /* Conveyors, water, pit lips, runes, grilles and all action
           surfaces retain the authored image that describes their rule. */
        return ground;
    }
    return sArt.offset+floor_picture(x,y,cx,cy,top,bottom,large?2:1);
}
