#!/usr/bin/env python3
"""Exercise live grant, pickup and button code against old inventory records."""
from pathlib import Path
import subprocess
import tempfile

GAME = Path(__file__).resolve().parents[1]
HARNESS = r'''
#include "legacy_items.h"
#include "handoff_events.h"
#include "game.h"
#include "player.h"
#include "journal.h"
#include "enemy.h"
#include <assert.h>
#include <stdio.h>

Actor gActors[ACTOR_MAX];
GameState gGame;
static int journal_calls, event_calls, spawns;
void journal_note_owned(void) {}
void journal_note_item(int id) { journal_calls++; }
void journal_note_legacy_item(int id) { journal_calls++; }
void __wrap_handoff_notify(int kind,int area,int cell,int item) { event_calls++; }
Actor* enemy_spawn(int type,int x,int y) { spawns++; return &gActors[1]; }
Actor* actor_new(u8 kind,u8 type,int x,int y) { spawns++; return &gActors[1]; }
void actor_set_sheet(Actor* a,int sheet,u16 tile) {}
void actor_free(Actor* a) {}
u16 sprite_alloc(int tiles) { return 1; }

static const int retired[]={
    LI_OCARINA,LI_BOTTLE_EMPTY,LI_SHELLS,LI_DUNGEON_MAP,LI_SMALL_KEY,LI_RUPEE1,
    LI_RUPEE5,LI_KINSTONE,LI_HEART,LI_KINSTONE_BAG,LI_BOMBS10,LI_BOMBS30,
    LI_ARROWS30,LI_TRY_PICKUP_OBJECT,LI_WALLET,LI_KINSTONE_RED,
    LI_KINSTONE_BLUE,LI_KINSTONE_GREEN,
    LI_BOTTLE_BUTTER,LI_BOTTLE_BLUE_POTION,LI_SKILL_DASH_ATTACK,
    LI_SKILL_PERIL_BEAM,LI_SHELLS30,LI_QST_DOGFOOD,LI_QST_MUSHROOM,
    LI_PIE,LI_UNUSED_SWORD,LI_ORB_GREEN,LI_ORB_BLUE,LI_ORB_RED,
    LI_FOURSWORD,LI_MOLE_MITTS,LI_PEGASUS_BOOTS,LI_BOTTLE_PICOLYTE_RED,
    LI_BOTTLE_PICOLYTE_ORANGE,LI_BOTTLE_PICOLYTE_YELLOW,LI_BOTTLE_PICOLYTE_GREEN,
    LI_BOTTLE_PICOLYTE_BLUE,LI_BOTTLE_PICOLYTE_WHITE,LI_CHARM_NAYRU,
    LI_CHARM_FARORE,LI_CHARM_DIN,LI_QST_LONLON_KEY,LI_QST_GRAVEYARD_KEY,
    LI_BIG_KEY,LI_FIRE_ELEMENT,LI_WATER_ELEMENT,LI_WIND_ELEMENT,LI_EARTH_ELEMENT,
    LI_32,LI_33,LI_5A
};

int main(void) {
    player_new_game();
    assert(gPl.items==(ITEM_SWORD|ITEM_SHIELD)&&gPl.items2==ITEM2_HUBCAP);
    gPl.hp=1;
    for(unsigned i=0;i<sizeof(retired)/sizeof(*retired);i++){
        int id=retired[i];
        legacy_item_grant(id,1);
        assert(!legacy_item_owned(id)&&!legacy_item_seen(id)&&!legacy_item_spawn(id,8,8));
    }
    assert(!event_calls&&!journal_calls&&!spawns&&!legacy_item_owned(LI_BOTTLE1));
    assert(!gPl.gilt&&!gPl.keys&&!gPl.bombs&&!gPl.arrows&&gPl.hp==1&&gPl.items2==ITEM2_HUBCAP);
    assert(!gLegacyInventory.shells&&!gLegacyInventory.skills);
    for(int i=0;i<3;i++)assert(!gLegacyInventory.kinstones[i]);

    /* Preserve raw save bits and counters, even after a second Continue. */
    gLegacyInventory.owned[0]=gLegacyInventory.seen[0]=1u<<LI_OCARINA;
    gLegacyInventory.kinstones[1]=9;
    gPl.items2=0;
    gPl.equip[SLOT_A]=EQ_OCARINA;
    legacy_items_restore_equipment();
    assert(player_has_item(EQ_HUBCAP)&&player_equip_keys(EQ_HUBCAP)==KEY_A);
    assert(!player_has_item(EQ_OCARINA)&&!legacy_equip_item(EQ_HUBCAP));
    gPl.equip[SLOT_L]=EQ_HUBCAP;
    gPl.equip[SLOT_A]=EQ_OCARINA;
    legacy_items_restore_equipment();
    assert(gPl.equip[SLOT_A]==EQ_NONE&&player_equip_keys(EQ_HUBCAP)==KEY_L);
    assert(legacy_item_seen(LI_OCARINA)&&!legacy_item_owned(LI_OCARINA));
    assert(gLegacyInventory.owned[0]==(1u<<LI_OCARINA)&&gLegacyInventory.kinstones[1]==9);

    /* Sword tiers are shared combat effects. A second button cannot be
       recovered for a weaker tier. Mirror Shield retains the guard key. */
    legacy_item_grant(LI_SKILL_SWORD_BEAM,1);
    legacy_item_grant(LI_GREEN_SWORD,1);
    legacy_item_grant(LI_RED_SWORD,1);
    legacy_item_grant(LI_BLUE_SWORD,1);
    gPl.equip[SLOT_A]=EQ_RED_SWORD;
    gPl.equip[SLOT_B]=EQ_BLUE_SWORD;
    gPl.equip[SLOT_L]=EQ_SHIELD;
    legacy_items_restore_equipment();
    assert(gPl.equip[SLOT_A]==EQ_SWORD&&gPl.equip[SLOT_B]==EQ_NONE);
    assert(player_equip_keys(EQ_SWORD)==KEY_A&&gLegacyInventory.sword_level==3);
    assert(legacy_item_owned(LI_RED_SWORD)&&legacy_item_owned(LI_BLUE_SWORD));
    assert(handoff_beam_any_health()&&legacy_item_owned(LI_SKILL_SWORD_BEAM));
    legacy_item_grant(LI_MIRROR_SHIELD,1);
    assert(gPl.equip[SLOT_L]==EQ_MIRROR_SHIELD&&player_equip_keys(EQ_SHIELD)==KEY_L);
    gPl.equip[SLOT_B]=EQ_GREEN_SWORD;
    gPl.equip[SLOT_L]=EQ_SHIELD;
    legacy_items_restore_equipment();
    assert(gPl.equip[SLOT_B]==EQ_NONE&&gPl.equip[SLOT_L]==EQ_MIRROR_SHIELD);
    legacy_item_remove(LI_MIRROR_SHIELD);
    assert(!legacy_item_owned(LI_MIRROR_SHIELD)&&legacy_item_owned(LI_SHIELD));
    gPl.items2|=ITEM2_ASTROLABE;
    assert(legacy_item_owned(LI_COMPASS));

    /* Weapons and garments removed from a loaded run never take a slot.
       Keep the best earned sword tier and the original Spatula binding. */
    legacy_item_grant(LI_PACCI_CANE,1);
    legacy_item_grant(LI_SKILL_FAST_SPLIT,1);
    assert(gLegacyInventory.skills&1024);
    gPl.equip[SLOT_A]=EQ_MOLE_MITTS;
    gPl.equip[SLOT_B]=EQ_FOUR_SWORD;
    gPl.equip[SLOT_L]=EQ_PEGASUS_BOOTS;
    gLegacyInventory.sword_level=4;
    legacy_items_restore_equipment();
    assert(gPl.equip[SLOT_A]==EQ_NONE && gPl.equip[SLOT_B]==EQ_SWORD && gPl.equip[SLOT_L]==EQ_NONE);
    assert(gLegacyInventory.sword_level==3 && !legacy_equip_sword(EQ_FOUR_SWORD));
    gPl.equip[SLOT_A]=EQ_FOUR_SWORD;
    gPl.equip[SLOT_L]=EQ_PACCI_CANE;
    legacy_items_restore_equipment();
    assert(gPl.equip[SLOT_A]==EQ_NONE && gPl.equip[SLOT_B]==EQ_SWORD && gPl.equip[SLOT_L]==EQ_PACCI_CANE);

    /* Live bundles and the empty-vessel label still work. */
    legacy_item_grant(LI_BOTTLE1,1);
    assert(legacy_gear_def(LI_BOTTLE1)==legacy_item_def(LI_BOTTLE1));
    legacy_item_grant(LI_RUPEE20,1);legacy_item_grant(LI_RUPEE50,1);
    legacy_item_grant(LI_RUPEE100,1);legacy_item_grant(LI_RUPEE200,1);
    legacy_item_grant(LI_BOMBS5,1);legacy_item_grant(LI_ARROWS5,1);legacy_item_grant(LI_ARROWS10,1);
    assert(gPl.gilt==370&&gPl.bombs==5&&gPl.arrows==15);
    assert(legacy_item_spawn(LI_FAIRY,8,8)&&spawns==1&&journal_calls&&event_calls);
    /* A pre-retirement save may own all four vessels, with one button per
       drink. Conversion preserves the vessels and every unrelated effect. */
    for(int i=0;i<3;i++)legacy_item_grant(LI_BOTTLE1,1);
    for(int i=0;i<4;i++)assert(legacy_item_owned(LI_BOTTLE1+i));
    gPl.equip[SLOT_A]=EQ_BOTTLE1;
    gPl.equip[SLOT_B]=EQ_BOTTLE2;
    gPl.equip[SLOT_L]=EQ_BOTTLE3;
    for(int drink=LI_BOTTLE_PICOLYTE_RED;drink<=LI_CHARM_DIN;drink++){
        gLegacyInventory.bottles[0]=drink;
        gLegacyInventory.bottle_charm=1;
        legacy_items_restore_equipment();
        assert(gPl.equip[SLOT_A]==EQ_BOTTLE1 && !gLegacyInventory.bottles[0] && !gLegacyInventory.bottle_charm);
        assert(legacy_gear_def(LI_BOTTLE1)==legacy_item_def(LI_BOTTLE1));
    }
    gLegacyInventory.bottles[0]=LI_BOTTLE_BUTTER;
    gLegacyInventory.bottles[1]=LI_BOTTLE_BLUE_POTION;
    gLegacyInventory.bottles[2]=LI_BOTTLE_MILK;
    gLegacyInventory.bottles[3]=LI_BOTTLE_FAIRY;
    gLegacyInventory.skills=0xfff;
    gLegacyInventory.shells=60;
    for(unsigned i=0;i<sizeof(retired)/sizeof(*retired);i++){
        int id=retired[i];
        if(id>=LI_COUNT)continue;
        gLegacyInventory.owned[id>>5]|=1u<<(id&31);
        gLegacyInventory.seen[id>>5]|=1u<<(id&31);
    }
    int notices=event_calls, entries=journal_calls;
    for(int load=0;load<2;load++){
        legacy_items_restore_equipment();
        assert(gPl.equip[SLOT_A]==EQ_BOTTLE1&&gPl.equip[SLOT_B]==EQ_BOTTLE2&&gPl.equip[SLOT_L]==EQ_BOTTLE3);
        assert(gLegacyInventory.bottles[0]==0&&legacy_bottle_uses(EQ_BOTTLE1)==0);
        assert(legacy_gear_def(LI_BOTTLE1)==legacy_item_def(LI_BOTTLE1));
        assert(gLegacyInventory.bottles[1]==LI_BOTTLE_HALF_MILK&&legacy_bottle_uses(EQ_BOTTLE2)==1);
        assert(legacy_gear_def(LI_BOTTLE2)==legacy_item_def(LI_BOTTLE_HALF_MILK));
        assert(gLegacyInventory.bottles[2]==LI_BOTTLE_MILK&&legacy_bottle_uses(EQ_BOTTLE3)==2);
        assert(gLegacyInventory.bottles[3]==LI_BOTTLE_FAIRY&&legacy_bottle_uses(EQ_BOTTLE4)==1);
        assert(gLegacyInventory.skills==(0xfff&~(4|128|256))&&gLegacyInventory.shells==60);
        assert(legacy_item_owned(LI_SKILL_SWORD_BEAM)&&handoff_beam_any_health());
        for(unsigned i=0;i<sizeof(retired)/sizeof(*retired);i++){
            int id=retired[i];
            if(id>=LI_COUNT)continue;
            assert(legacy_item_seen(id)&&!legacy_item_owned(id)&&!legacy_gear_owned(id));
            assert(gLegacyInventory.owned[id>>5]&(1u<<(id&31)));
        }
        assert(event_calls==notices&&journal_calls==entries);
    }
    legacy_item_grant(LI_BOTTLE_RED_POTION,1);
    assert(gLegacyInventory.bottles[0]==LI_BOTTLE_RED_POTION&&gLegacyInventory.bottles[1]==LI_BOTTLE_HALF_MILK);
    printf("PASS: %zu retired IDs, save bindings, combat upgrades, live bundles and bottle conversion\n",
           sizeof(retired)/sizeof(*retired));
    return 0;
}
'''


def main():
    with tempfile.TemporaryDirectory(prefix="item-retirement-") as tmp:
        fixture = Path(tmp) / "fixture.c"
        binary = Path(tmp) / "fixture"
        fixture.write_text(HARNESS)
        subprocess.run([
            "gcc", "-std=gnu99", "-Os", "-ffunction-sections", "-fdata-sections",
            "-Wno-attributes", "-Wno-pointer-to-int-cast", "-Wno-int-to-pointer-cast", "-fno-builtin",
            "-Isrc", "-Ibuild/gen", str(fixture), "src/legacy_items.c",
            "src/player.c", "src/handoff_events.c", "-Wl,--gc-sections",
            "-Wl,--wrap=handoff_notify", "-o", str(binary),
        ], cwd=GAME, check=True)
        subprocess.run([str(binary)], check=True)


if __name__ == "__main__":
    main()
