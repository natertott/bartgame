#!/usr/bin/env python3
"""Host-only actual-C regression for pause inventory coverage and pagination.

The fixture sets inventory records in a host process, never a running ROM.
It compiles the current menu.c and ROM metadata directly, uses the unchanged
pure legacy ownership/lookup functions extracted verbatim from legacy_items.c,
and supplies journal's actual gold-half metadata through a limited lookup stub.
No screen or gameplay capture is manufactured by this test.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def block(source, marker):
    """Retain one exact balanced C function/initializer from the source."""
    start = source.index(marker)
    first = source.index('{', start)
    depth = 0
    quote = None
    escape = False
    for i in range(first, len(source)):
        c = source[i]
        if quote:
            if escape:
                escape = False
            elif c == '\\':
                escape = True
            elif c == quote:
                quote = None
            continue
        if c in ('"', "'"):
            quote = c
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if not depth:
                end = i + 1
                if end < len(source) and source[end] == ';':
                    end += 1
                return source[start:end]
    raise ValueError(marker)


HARNESS = r'''
extern int printf(const char*,...);
#include "menu.c"
#include "menu_layouts_a.c"
#include "journal.h"
PlayerState gPl;
LegacyInventory gLegacyInventory;
HandoffState gHandoffState;
GameState gGame;
World gWorld;
u16 gKeysHeld,gKeysDown,gKeysUp;
#include "legacy_items_metadata.inc"
@PURE@
@GOLD@
bool8 journal_entry(int page,int id,JournalEntry* out) {
    if(page || id<JI_GOLD_FLOW || id>=JI_GOLD_FLOW+4)return FALSE;
    *out=sGoldHalves[id-JI_GOLD_FLOW];return TRUE;
}
static int checks,failed;
static void check(const char* name,int pass,int actual,int expected) {
    checks++;if(!pass)failed++;
    printf("{\"name\":\"%s\",\"passed\":%s,\"actual\":%d,\"expected\":%d}\n",name,pass?"true":"false",actual,expected);
}
static void zero(void* ptr,unsigned size) {u8* p=ptr;while(size--)*p++=0;}
static void reset(void) {
    zero(&gPl,sizeof(gPl));zero(&gLegacyInventory,sizeof(gLegacyInventory));
    zero(&gHandoffState,sizeof(gHandoffState));
    zero(sStudyOwned,sizeof(sStudyOwned));zero(sStudyCoreOwned,sizeof(sStudyCoreOwned));
    sPage=PG_ITEMS;sCursor=0;sStudyFocus[0]=sStudyFocus[1]=0;
    sStudy=menu_layout_a(1);gKeysDown=0;
}
static void grant_host(int item) {gLegacyInventory.owned[item>>5]|=1u<<(item&31);}
/* Independent policy list: the original visible entries already represent
   these catalog aliases, and the source-only helpers must never be listed. */
static int alias(int item) {
    static const int ids[]={LI_SMITH_SWORD,LI_SHIELD,LI_BOMBS,LI_LANTERN_OFF,
      LI_LANTERN_ON,LI_ROCS_CAPE,LI_BOW,LI_POWER_BRACELETS,LI_MAP,LI_COMPASS,
      LI_HEART_PIECE,LI_SMALL_KEY,LI_GREEN_SWORD,LI_RED_SWORD,LI_BLUE_SWORD,
      LI_MIRROR_SHIELD,LI_FIRE_ELEMENT,LI_WATER_ELEMENT,LI_WIND_ELEMENT,
      LI_RUPEE20,LI_RUPEE50,LI_RUPEE100,LI_RUPEE200,LI_ARROWS5,LI_ARROWS10,
      LI_BOMBS5,LI_HEART_CONTAINER};
    unsigned i;for(i=0;i<sizeof(ids)/sizeof(ids[0]);i++)if(item==ids[i])return 1;
    return 0;
}
static void full_inventory(void) {
    int p,i;reset();gPl.items=0x7f;gPl.items2=0x1f;
    for(i=0;i<4;i++)gLegacyInventory.owned[i]=~0u;
    gLegacyInventory.region_tools[0]=gLegacyInventory.region_tools[1]=1;
    gHandoffState.gold_owned=15;
    gHandoffState.charm_mask=7;
    for(p=0;p<2;p++) {
        struct {u8 before[8],ids[MS_LIST_MAX],after[8];} output;
        int expected[256]={0},seen[256]={0},base=p?KEY_COUNT:ITEM_COUNT,n,want=base,ok=1;
        for(i=0;i<8;i++)output.before[i]=output.after[i]=0xa5;
        for(i=0;i<base;i++)expected[i]=1;
        for(i=1;i<LI_COUNT;i++) {
            const LegacyItemDef* d=&gLegacyItemDefs[i];
            if(i>=LI_BOTTLE_EMPTY&&i<=LI_BOTTLE_PICOLYTE_WHITE)continue;
            if(alias(i)||(d->flags&(LIF_HIDDEN|LIF_ARCHIVE))||((d->equip!=EQ_NONE)!=(p==PG_ITEMS)))continue;
            expected[base+i]=1;want++;
        }
        if(p==PG_KEYS){expected[base+MI_GOLD]=1;want++;}
        sPage=p;n=ms_gather(p,output.ids);
        check(p?"full keepsake count":"full tool count",n==want,n,want);
        for(i=0;i<n;i++) {int id=output.ids[i];if(!expected[id]||seen[id]++)ok=0;}
        for(i=0;i<256;i++)if(expected[i]&&seen[i]!=1)ok=0;
        check(p?"every keepsake appears exactly once":"every tool appears exactly once",ok,n,want);
        ok=1;for(i=0;i<8;i++)if(output.before[i]!=0xa5||output.after[i]!=0xa5)ok=0;
        check("full inventory leaves output guards untouched",ok,ok,1);
        ok=1;for(i=0;i<n;i++)if(output.ids[i]>=128)ok=0;
        check("all compact IDs fit seven-bit range",ok,ok,1);
        /* Explore every actual spatial D-pad transition, including each
           next/previous seven-slot boundary and the shortened final page. */
        {
            int reached[MS_LIST_MAX]={0},queue[MS_LIST_MAX],head=0,tail=0;
            const int keys[4]={KEY_UP,KEY_DOWN,KEY_LEFT,KEY_RIGHT};
            queue[tail++]=0;reached[0]=1;ok=1;
            while(head<tail) {
                int from=queue[head++],k;
                for(k=0;k<4;k++) {
                    sCursor=from;gKeysDown=keys[k];ms_move(n,output.ids);
                    if(sCursor>=n){ok=0;continue;}
                    if(!reached[sCursor]){reached[sCursor]=1;queue[tail++]=sCursor;}
                }
            }
            check("all D-pad moves remain within owned inventory",ok,ok,1);
            check(p?"all keepsake pages reachable and returnable":"all tool pages reachable and returnable",tail==n,tail,n);
            /* Reverse search ensures each page has a real way back. */
            for(i=0;i<n;i++) {
                int at=i,limit=1000;
                while(at>0&&limit--) {
                    int prior=at;
                    sCursor=at;gKeysDown=KEY_LEFT;ms_move(n,output.ids);at=sCursor;
                    if(at==prior){gKeysDown=KEY_UP;ms_move(n,output.ids);at=sCursor;}
                    if(at==prior)break;
                }
                if(at!=0)ok=0;
            }
            check("every populated slot can navigate back to first",ok,ok,1);
        }
        if(p==PG_KEYS)for(i=0;i<4;i++) {
            gHandoffState.gold_owned=1u<<i;
            const MenuItem* item=ms_item(PG_KEYS,KEY_COUNT+MI_GOLD);
            check("gold half resolves its real journal frame",item&&item->icon==118+i&&item->eq==EQ_NONE,item?item->icon:-1,118+i);
        }
    }
}
static void independent_bits(void) {
    const int bits[4]={ITEM2_BOW,ITEM2_HUBCAP,ITEM2_MAP,ITEM2_ASTROLABE};
    for(int k=0;k<4;k++) {
        reset();
        gLegacyInventory.region_tools[0]=k&1;
        gLegacyInventory.region_tools[1]=(k>>1)&1;
        check("Cream tools share no Forest flags",!owned(&sKeys[4])&&!owned(&sKeys[5])&&
              owned(&sKeys[6])==(k&1)&&owned(&sKeys[7])==(k>>1)&&
              menu_gear_visible(MI_REGION_FIRST)==(k&1)&&menu_gear_visible(MI_REGION_FIRST+1)==(k>>1),k,k);
    }
    int b;for(b=0;b<4;b++) {
        reset();gPl.items2=bits[b];
        check("bow ownership uses its independent bit",owned(&sItems[5])==(b==0),owned(&sItems[5]),b==0);
        check("drain cap ownership uses its independent bit",owned(&sItems[6])==(b==1),owned(&sItems[6]),b==1);
        check("map ownership uses its independent bit",owned(&sKeys[4])==(b==2),owned(&sKeys[4]),b==2);
        check("astrolabe ownership uses its independent bit",owned(&sKeys[5])==(b==3),owned(&sKeys[5]),b==3);
    }
}
static void focus_and_counters(void) {
    u8 ids[MS_LIST_MAX];int n,i,found=0;const MenuItem* item;
    reset();gPl.items=ITEM_SWORD|ITEM_SHIELD;grant_host(LI_MOLE_MITTS);
    ms_owned_snapshot(TRUE);n=ms_gather(sPage,ids);ms_focus_cursor(sPage,ids,n);
    item=ms_item(sPage,ids[sCursor]);
    check("first pause focuses newly awarded noncore tool",sPage==PG_ITEMS&&item->legacy==LI_MOLE_MITTS,item->legacy,LI_MOLE_MITTS);
    grant_host(LI_SKILL_DOWN_THRUST);ms_owned_snapshot(FALSE);n=ms_gather(sPage,ids);ms_focus_cursor(sPage,ids,n);item=ms_item(sPage,ids[sCursor]);
    check("new passive immediately selects its owned page",sPage==PG_KEYS&&item->legacy==LI_SKILL_DOWN_THRUST,item->legacy,LI_SKILL_DOWN_THRUST);
    gHandoffState.gold_owned=8;ms_owned_snapshot(FALSE);n=ms_gather(sPage,ids);ms_focus_cursor(sPage,ids,n);item=ms_item(sPage,ids[sCursor]);
    check("new gold half immediately selects its grouped page",sPage==PG_KEYS&&item->legacy==MI_GOLD,item->legacy,MI_GOLD);
    reset();gLegacyInventory.kinstones[1]=3;n=ms_gather(PG_KEYS,ids);
    for(i=0;i<n;i++)if(ids[i]==KEY_COUNT+LI_KINSTONE)found++;
    check("old colored trade counters never add a keepsake",found==0,found,0);
    check("inventory gathering never writes acquired item flags",gLegacyInventory.owned[LI_KINSTONE>>5]==0,gLegacyInventory.owned[LI_KINSTONE>>5],0);
    reset();n=ms_gather(PG_ITEMS,ids);sCursor=0;gKeysDown=KEY_RIGHT;
    check("empty tool page has no movement",n==0&&!ms_move(n,ids),n,0);
}
static void bottles(void) {
    int i,j,valid=1;u8 ids[MS_LIST_MAX];
    reset();int counters=ms_gather(PG_KEYS,ids);
    for(i=LI_BOTTLE1;i<=LI_CHARM_DIN;i++)grant_host(i);
    for(i=0;i<4;i++)for(j=LI_BOTTLE_EMPTY;j<=LI_CHARM_DIN;j++){
        if(j==LI_BOTTLE_BUTTER||j==LI_BOTTLE_BLUE_POTION)continue;
        gLegacyInventory.bottles[i]=j==LI_BOTTLE_EMPTY?0:j;
        const MenuItem* m=ms_item(PG_ITEMS,ITEM_COUNT+LI_BOTTLE1+i);
        if(m->eq!=EQ_BOTTLE1+i || m->legacy!=LI_BOTTLE1+i ||
           m->icon!=gLegacyItemDefs[j].frame || m->name!=gLegacyItemDefs[j].name ||
           ms_count(m)!=(j==LI_BOTTLE_EMPTY?0:j==LI_BOTTLE_MILK?2:1))valid=0;
    }
    check("all four vessel controls keep identity while exposing every content and count",valid,valid,1);
    int n=ms_gather(PG_ITEMS,ids);
    check("four bottles occupy four tool slots",n==4,n,4);
    n=ms_gather(PG_KEYS,ids);
    check("stored or spent bottle contents do not become keepsakes",n==counters,n,counters);
    gHandoffState.charm_mask=2;n=ms_gather(PG_KEYS,ids);
    check("a consumed charm stays visible as an active effect",n==counters+1&&ids[counters]==KEY_COUNT+LI_CHARM_FARORE,n,counters+1);
}
static void merged_equipment(void) {
    u8 ids[MS_LIST_MAX];int i,n,ok;
    reset();gPl.items=ITEM_SWORD|ITEM_SHIELD;gPl.items2=ITEM2_HUBCAP;
    ms_owned_snapshot(TRUE);
    n=0;for(i=1;i<MI_COUNT;i++)if(menu_gear_visible(i))n++;
    check("Satchel starts with sword, shield and Drain Cap",n==3&&menu_gear_visible(MI_DRAIN_CAP)&&menu_gear(MI_DRAIN_CAP).equip==EQ_HUBCAP,n,3);
    grant_host(LI_RED_SWORD);ms_owned_snapshot(FALSE);
    const MenuItem* m=ms_item(PG_ITEMS,0);
    check("Red Sword enhances a single sword button",m->eq==EQ_SWORD&&m->icon==LI_RED_SWORD&&sStudyFocus[PG_ITEMS]==0,m->icon,LI_RED_SWORD);
    grant_host(LI_BLUE_SWORD);grant_host(LI_FOURSWORD);gPl.items2|=ITEM2_SHIELD_UPGRADE;
    n=ms_gather(PG_ITEMS,ids);
    m=ms_item(PG_ITEMS,0);
    check("Blue replaces Red and keeps Fourfold separate",n==4&&m->icon==LI_BLUE_SWORD&&m->eq==EQ_SWORD&&ids[3]==ITEM_COUNT+LI_FOURSWORD,n,4);
    m=ms_item(PG_ITEMS,1);
    check("Pack and Satchel replace Bark Shield with working Mirror Shield",m->eq==EQ_MIRROR_SHIELD&&menu_gear(LI_SHIELD).equip==EQ_MIRROR_SHIELD&&!menu_gear_visible(LI_MIRROR_SHIELD),m->eq,EQ_MIRROR_SHIELD);
    grant_host(LI_SKILL_SWORD_BEAM);ms_owned_snapshot(FALSE);
    grant_host(LI_GREEN_SWORD);gHandoffState.food_mask|=1u<<HF_BEAM_ANY;
    ms_owned_snapshot(FALSE);n=ms_gather(PG_KEYS,ids);
    check("Enduring Blade upgrades Sword Beam in place",n==3&&sPage==PG_KEYS&&sStudyFocus[PG_KEYS]==KEY_COUNT+LI_SKILL_SWORD_BEAM&&menu_gear(LI_SKILL_SWORD_BEAM).description!=gLegacyItemDefs[LI_SKILL_SWORD_BEAM].description&&!menu_gear_visible(LI_GREEN_SWORD),n,3);
    grant_host(LI_BOOMERANG);grant_host(LI_MAGIC_BOOMERANG);
    gPl.items|=ITEM_BOMBS;grant_host(LI_REMOTE_BOMBS);
    n=ms_gather(PG_ITEMS,ids);
    check("short, steerable, ordinary and remote controls remain separate",n==8&&menu_gear(LI_BOOMERANG).equip==EQ_BOOMERANG&&menu_gear(LI_MAGIC_BOOMERANG).equip==EQ_MAGIC_BOOMERANG&&menu_gear(LI_REMOTE_BOMBS).equip==EQ_REMOTE_BOMBS,n,8);
    static const int archived[]={
        LI_BOTTLE_BUTTER,LI_BOTTLE_BLUE_POTION,LI_SKILL_DASH_ATTACK,LI_SKILL_PERIL_BEAM,
        LI_SHELLS30,LI_QST_DOGFOOD,LI_QST_MUSHROOM,LI_PIE,LI_UNUSED_SWORD,
        LI_ORB_GREEN,LI_ORB_BLUE,LI_ORB_RED,
        LI_OCARINA,LI_BOTTLE_EMPTY,LI_SHELLS,LI_DUNGEON_MAP,LI_SMALL_KEY,LI_RUPEE1,
        LI_RUPEE5,LI_KINSTONE,LI_HEART,LI_KINSTONE_BAG,LI_BOMBS10,LI_BOMBS30,LI_ARROWS30
    };
    ok=1;
    for(i=0;i<sizeof(archived)/sizeof(*archived);i++) {
        grant_host(archived[i]);
        if(menu_gear_visible(archived[i]))ok=0;
    }
    check("all archived physical IDs stay out of the Satchel",ok,ok,1);
    grant_host(LI_RUPEE200);grant_host(LI_ARROWS5);grant_host(LI_BOMBS5);
    n=ms_gather(PG_KEYS,ids);
    check("old awards and refills add no phantom possessions",n==3&&ms_gather(PG_ITEMS,ids)==8&&!menu_gear_visible(LI_OCARINA)&&!menu_gear_visible(LI_KINSTONE),n,3);
    ok=1;
    for(i=0;i<4;i++) {
        grant_host(i<3?LI_FIRE_ELEMENT+i:LI_EARTH_ELEMENT);
        gHandoffState.gold_owned|=1u<<i;
        ms_owned_snapshot(FALSE);n=ms_gather(PG_KEYS,ids);
        if(n!=5||ids[2]!=KEY_COUNT+LI_EARTH_ELEMENT||ids[4]!=KEY_COUNT+MI_GOLD||sStudyFocus[PG_KEYS]!=KEY_COUNT+MI_GOLD||seal_bits()!=((1<<(i+1))-1))ok=0;
    }
    check("four seals and four gold pieces use two progress rows",ok,ok,1);
    ok=1;
    for(i=1;i<16;i++){
        int count=0,j;
        reset();
        gHandoffState.gold_owned=i;
        for(j=0;j<4;j++)if(i&(1<<j)){
            grant_host(j<3?LI_FIRE_ELEMENT+j:LI_EARTH_ELEMENT);count++;
        }
        MenuGear seals=menu_gear(LI_EARTH_ELEMENT);
        if(seals.description[0]!='0'+count||!legacy_item_owned(seals.frame))ok=0;
        MenuGear gold=menu_gear(MI_GOLD);
        if(gold.description[0]!='0'+count||gold.frame<118||gold.frame>121||!(i&(1<<(gold.frame-118))))ok=0;
    }
    check("all partial sets show an earned icon and live progress",ok,ok,1);
}
int main(void) {
    full_inventory();independent_bits();focus_and_counters();bottles();merged_equipment();
    printf("{\"summary\":true,\"checks\":%d,\"failed\":%d}\n",checks,failed);
    return failed?1:0;
}
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=Path('/workspace/setup/pause-repair/host'))
    parser.add_argument('--assets', type=Path, default=ROOT/'build/gen/assets.h')
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    legacy = (ROOT/'src/legacy_items.c').read_text()
    journal = (ROOT/'src/journal.c').read_text()
    pure = '\n'.join(block(legacy, marker) for marker in (
        'static bool8 valid(int item)', 'static bool8 bottle_content(int item)', 'bool8 legacy_item_owned(int item)',
        'const LegacyItemDef* legacy_item_def(int item)', 'const LegacyItemDef* legacy_gear_def(int item)',
        'int legacy_bottle_uses(int equip)', 'bool8 legacy_gear_owned(int item)'))
    pure = next(line for line in legacy.splitlines() if line.startswith('#define BIT_HAS')) + '\n' + pure
    handoff = (ROOT/'src/handoff_events.c').read_text()
    pure += '\n' + next(line for line in handoff.splitlines() if line.startswith('#define FOOD('))
    pure += '\n' + block(handoff, 'bool8 handoff_beam_any_health(void)')
    unit = HARNESS.replace('@PURE@', pure).replace('@GOLD@', block(journal, 'static const JournalEntry sGoldHalves[4]'))
    (out/'fixture.c').write_text(unit)
    shutil_header = out/'assets.h'
    shutil_header.write_bytes(args.assets.read_bytes())
    command = ['gcc','-std=c99','-O2','-w','-ffunction-sections','-fdata-sections',
               '-I',str(out),'-I',str(ROOT/'src'),str(out/'fixture.c'),
               '-Wl,--gc-sections','-o',str(out/'fixture')]
    result = subprocess.run(command, text=True, capture_output=True)
    (out/'compile.log').write_text(result.stdout+result.stderr)
    result.check_returncode()
    run = subprocess.run([str(out/'fixture')], text=True, capture_output=True)
    (out/'run.log').write_text(run.stdout+run.stderr)
    rows = [json.loads(line) for line in run.stdout.splitlines() if line.startswith('{')]
    checks = [row for row in rows if not row.get('summary')]
    report = dict(method='Host-only fixture compiles actual menu.c and metadata; extracted pure legacy functions are verbatim. Gold journal lookup uses the actual source array. No emulated gameplay or screenshots are fabricated.',
                  source_files={str(p.relative_to(ROOT)):sha(p) for p in (
                      ROOT/'src/menu.c',ROOT/'src/menu_inventory.h',ROOT/'src/handoff_events.c',ROOT/'src/legacy_items.c',ROOT/'src/legacy_items_metadata.inc',
                      ROOT/'src/journal.c',ROOT/'src/menu_layouts_a.c')},
                  fixture_sha256=sha(out/'fixture.c'), assets_header_sha256=sha(args.assets),
                  command=command, checks=checks, complete=run.returncode==0 and bool(checks) and all(c['passed'] for c in checks))
    (out/'report.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({'complete':report['complete'],'checks':len(checks),'failures':[c for c in checks if not c['passed']]},indent=2))
    return int(not report['complete'])


if __name__ == '__main__':
    raise SystemExit(main())
