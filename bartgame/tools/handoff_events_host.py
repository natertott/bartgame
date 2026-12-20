#!/usr/bin/env python3
"""Compile and exercise the actual additive C module, without shared builds.
Not a screenshot/timing substitute. Covers all proof boards and source-exact
item/food machinery and regional chain admission using explicit graph/engine
fixtures. The fixture is not a replacement for actual room geometry or mGBA.
"""
import argparse,hashlib,json,subprocess,tempfile
from pathlib import Path
GAME=Path(__file__).resolve().parents[1]
HARNESS=r'''
#include <assert.h>
#include <stdio.h>
#include "handoff_events.c"
#include "legacy_items_metadata.inc"
LegacyInventory gLegacyInventory;
PlayerState gPl;
GameState gGame;
World gWorld;
Actor* gPlayer;
Actor gActors[ACTOR_MAX];
CreamProgress gCreamProgress;
RegionalContentSpots gRegionalSpots;
RegionalContentDiscovery gRegionalDiscovery[RC_ROOMS];
static RegionalContentPlan fixturePlan[RC_ROOMS];
static unsigned char fixtureReach[RC_ROOMS];
static int spawnedGoal,winCalls,reachBatches;
static int fixture_index(int area,int cell){
 if(area==AREA_FOREST&&(unsigned)cell<CELLS)return cell;
 if(area==AREA_CREAM&&(unsigned)cell<CC_ROOMS)return RC_FIELD_STRIDE+cell;
 return -1;
}
bool8 regional_content_get(int area,int cell,RegionalContentPlan*out){int at=fixture_index(area,cell);if(at<0)return FALSE;if(out)*out=fixturePlan[at];return TRUE;}
bool8 regional_content_reachable(int area,int cell){int at=fixture_index(area,cell);return at>=0&&fixtureReach[at];}
void regional_content_reach_masks(u32 out[2]){reachBatches++;out[0]=out[1]=0;for(int i=0;i<RC_ROOMS;i++)if(fixtureReach[i])out[i/RC_FIELD_STRIDE]|=1u<<(i%RC_FIELD_STRIDE);}
u8 regional_content_marks(int area,int cell,RegionalContentDiscovery*out){int at=fixture_index(area,cell);if(at<0)return 0;*out=gRegionalDiscovery[at];return out->marks;}
bool8 regional_content_door_open(int area,int cell){RegionalContentPlan p;regional_content_get(area,cell,&p);return p.fusion_color!=1||(gHandoffState.fusion_flags&2);}
bool8 handoff_objects_can_solve(int pattern){return pattern<7;}
bool8 legacy_enemy_can_spawn(int type){(void)type;return TRUE;}
Actor*legacy_item_spawn(int item,int x,int y){(void)x;(void)y;if(item==LI_EARTH_ELEMENT)spawnedGoal++;return &gActors[1];}
void room_change_overlay(int x,int y,u16 mt){(void)x;(void)y;(void)mt;}
void game_win_chain(void){winCalls++;}
char* vwf_num(char*b,int n,int w){(void)w;sprintf(b,"%d",n);return b;}
static void plan_fixture(void){
 for(int region=0;region<2;region++)for(int cell=0;cell<(region?CC_ROOMS:CELLS);cell++){
  int i=region*RC_FIELD_STRIDE+cell;RegionalContentPlan* p=&fixturePlan[i];
  *p=(RegionalContentPlan){0};p->area=region?AREA_CREAM:AREA_FOREST;p->cell=cell;
  p->field_site=RC_FIELD_BASE+i;p->interior_site=RC_INTERIOR_BASE+region*RC_INTERIOR_STRIDE+cell;
  p->event_kind=HS_POTS;p->fusion_color=RC_NONE;p->stage=cell%4;fixtureReach[i]=1;
 }
 fixturePlan[3].event_kind=HS_BOSS;fixturePlan[4].quest_kind=HQ_HUNT;
 fixturePlan[2].has_wave=fixturePlan[RC_FIELD_STRIDE+2].has_wave=1;fixturePlan[8].fusion_color=0;
}
static unsigned char owned[LI_COUNT];
const LegacyItemDef* legacy_item_def(int id){return id>=0&&id<LI_COUNT?&gLegacyItemDefs[id]:0;}
bool8 legacy_item_owned(int id){return id>=0&&id<LI_COUNT?owned[id]:0;}
static unsigned seed=1;
u32 hash32(u32 a,u32 b){u32 x=a^b*0x9e3779b9u;x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;return x^(x>>16);}
u32 rng_next(Rng*r){r->s^=r->s<<13;r->s^=r->s>>17;r->s^=r->s<<5;return r->s;}
u32 rng_range(Rng*r,u32 n){return n?rng_next(r)%n:0;}
void rng_seed(Rng*r,u32 n){r->s=n?n:1;}
void sfx_play(int id){(void)id;}
void journal_note_legacy_item(int id){(void)id;}
void cream_runtime_claim_trial(int site){(void)site;assert(0);}
bool8 textbox_active(void){return FALSE;}
static char fixtureText[320];
extern char* strstr(const char* haystack,const char* needle);
void textbox_open(const char*p){snprintf(fixtureText,sizeof(fixtureText),"%s",p);}
static int traderDone;
bool8 card_traders_completed(int trader){return traderDone==trader;}
void trading_cards_new_run(void){}
void trading_card_reward(int source,int area,int cell){(void)source;(void)area;(void)cell;}
int cell_x(int cell){return cell%MAZE_W;}
int cell_y(int cell){return cell/MAZE_W;}
void legacy_item_grant(int id,int amount){if(id>0&&id<LI_COUNT&&amount)owned[id]=1;}
static const int retired[] = {
 LI_BOTTLE_BUTTER, LI_BOTTLE_BLUE_POTION, LI_SKILL_DASH_ATTACK, LI_SKILL_PERIL_BEAM,
 LI_SHELLS30, LI_QST_DOGFOOD, LI_QST_MUSHROOM, LI_PIE, LI_UNUSED_SWORD,
 LI_ORB_GREEN, LI_ORB_BLUE, LI_ORB_RED, LI_FOURSWORD, LI_PEGASUS_BOOTS,
 LI_MOLE_MITTS, LI_BOTTLE_PICOLYTE_RED, LI_BOTTLE_PICOLYTE_ORANGE,
 LI_BOTTLE_PICOLYTE_YELLOW, LI_BOTTLE_PICOLYTE_GREEN, LI_BOTTLE_PICOLYTE_BLUE,
 LI_BOTTLE_PICOLYTE_WHITE, LI_CHARM_NAYRU, LI_CHARM_FARORE, LI_CHARM_DIN,
 LI_QST_LONLON_KEY, LI_QST_GRAVEYARD_KEY, LI_BIG_KEY, LI_FIRE_ELEMENT,
 LI_WATER_ELEMENT, LI_WIND_ELEMENT, LI_EARTH_ELEMENT, 0x100,0x101,0x102,0x103
};
int main(void){
 int i,j,tests=0,seen[LI_COUNT]={0};
 for(i=0;i<HANDOFF_PUZZLE_COUNT;i++){assert(handoff_puzzle_verify(handoff_puzzle(i)));tests++;}
 for(i=0;i<1000;i++){
  HandoffPuzzle p=*handoff_puzzle(hash32(i,77)%HANDOFF_PUZZLE_COUNT);
  p.length=33;assert(!handoff_puzzle_verify(&p));
  p=*handoff_puzzle(i);p.entry=p.blocks[0];assert(!handoff_puzzle_verify(&p));tests+=2;
 }
 handoff_init();owned[LI_SKILL_SWORD_BEAM]=1;
 /* An old run can have all eight effect bits set. No archived effect
    may survive reload, alter damage or be granted again. */
 const u32 retired_effects=(7u<<3)|(15u<<13)|(1u<<18);
 const u32 active_effects=((1u<<HF_COUNT)-1)&~retired_effects;
 for(i=0;i<ARRAY_COUNT(retired);i++){
  assert(!eligible(retired[i])&&!handoff_apply_item_effect(retired[i],1));
  assert(!gHandoffState.food_mask);tests+=2;
 }
 assert(!handoff_apply_item_effect(LI_NONE,1));tests++;
 for(i=0;i<ARRAY_COUNT(sFoodItems);i++){
  if(retired_effects&(1u<<i)){assert(sFoodItems[i]==LI_NONE);tests++;continue;}
  assert(handoff_apply_item_effect(sFoodItems[i],1));assert(FOOD(i));assert(!eligible(sFoodItems[i]));tests+=3;
 }
 assert(gHandoffState.food_mask==(active_effects&~(1u<<HF_FLEET)));tests++;
 gHandoffState.food_mask=(1u<<HF_COUNT)-1;
 restore_rewards();assert(gHandoffState.food_mask==active_effects);tests++;
 assert(handoff_outgoing_damage(4)==5&&handoff_beam_any_health());tests++;
 assert(!handoff_drop_bias(3));tests++;
 assert(handoff_outgoing_damage(0)==0);assert(handoff_incoming_damage(0)==0);
 assert(handoff_player_knockback(256)==0);assert(handoff_walk_speed(256)==384);
 assert(handoff_immunities()==7);assert(handoff_shop_price(999)==50);tests+=6;
 handoff_init();gHandoffState.food_mask=retired_effects;
 assert(!handoff_drop_bias(3)&&handoff_player_knockback(256)==256&&handoff_outgoing_damage(4)==4);tests++;
 restore_rewards();assert(!gHandoffState.food_mask);tests++;
 handoff_init();gHandoffState.charm_mask=7;gHandoffState.gold_owned=15;
 assert(handoff_incoming_damage(24)==24&&handoff_outgoing_damage(4)==4);tests++;
 gHandoffState.quest.kind=HQ_SCAV;gHandoffState.quest.mode=2;
 restore_rewards();assert(!gHandoffState.charm_mask&&!gHandoffState.gold_owned&&gHandoffState.quest.mode==0);tests++;
 assert(!eligible(LI_SKILL_FAST_SPLIT)&&!eligible(LI_DIG_BUTTERFLY));tests++;
 owned[LI_PACCI_CANE]=1;gHandoffState.quest.mode=2;restore_rewards();
 assert(eligible(LI_SKILL_FAST_SPLIT)&&eligible(LI_DIG_BUTTERFLY)&&gHandoffState.quest.mode==2);tests++;
 assert(!handoff_apply_item_effect(LI_SHELLS,1)&&!s.invulnerable);tests++;
 give(HANDOFF_FLEET);assert(handoff_incoming_damage(100)==0);assert(s.invulnerable==120);tests+=2;
 handoff_init();for(i=0;i<LI_COUNT;i++)owned[i]=0;
 rng_seed(&s.rng,12345);
 for(i=0;i<1000;i++){
  handoff_new_run(i);
  assert(gHandoffState.draft_state==HDRAFT_DONE);
  assert(gHandoffState.draft_round==0);
  for(j=0;j<ARRAY_COUNT(gHandoffState.stock);j++)assert(!withdrawn_reward(gHandoffState.stock[j]));
  for(j=0;j<3;j++)assert(gHandoffState.draft[j]==0);
  tests+=5;
 }
 owned[LI_BOTTLE1]=owned[LI_RED_SWORD]=owned[LI_BLUE_SWORD]=1;
 for(i=0;i<10000;i++){
  int item=reward_pick(127,i%3,hash32(i,seed));assert(eligible(item));seen[item]++;
 }
 for(i=0;i<ARRAY_COUNT(sRewards);i++){
  const Reward*r=&sRewards[i];assert(!withdrawn_reward(r->item));
  if(eligible(r->item)&&!(r->cat==LCAT_SKILL&&r->item>=LI_SKILL_FAST_SPIN))assert(seen[r->item]);
 }
 plan_fixture();gGame.seed=1;gGame.state=GS_PLAY;gGame.area=AREA_FOREST;gPlayer=&gActors[0];
 /* A region's Astrolabe operates only its own markers. A map alone,
    a raw Compass bit and a completed trader must not reveal one. */
 handoff_init();
 {
  RegionalContentPlan* cream=&fixturePlan[RC_FIELD_STRIDE+8];
  int previous=cream->fusion_color;
  cream->fusion_color=0;
  owned[LI_COMPASS]=1;
  gPl.items2=ITEM2_MAP;
  gLegacyInventory.region_tools[AREA_TOOL_MAP]=1;
  assert(!handoff_map_mark(AREA_FOREST,8)&&!handoff_map_mark(AREA_CREAM,8));tests++;
  gPl.items2|=ITEM2_ASTROLABE;
  assert(handoff_map_mark(AREA_FOREST,8)==1&&!handoff_map_mark(AREA_CREAM,8));tests++;
  gPl.items2=0;gLegacyInventory.region_tools[AREA_TOOL_ASTROLABE]=1;
  assert(!handoff_map_mark(AREA_FOREST,8)&&handoff_map_mark(AREA_CREAM,8)==1);tests++;
  traderDone=CARD_TRADER_GREEN;
  assert(!handoff_map_mark(AREA_CREAM,8));tests++;
  traderDone=0;
  cream->fusion_color=previous;
  owned[LI_COMPASS]=0;
  gLegacyInventory.region_tools[AREA_TOOL_MAP]=gLegacyInventory.region_tools[AREA_TOOL_ASTROLABE]=0;
 }
 handoff_init();gHandoffState.contract_step=0;reachBatches=0;contract_next();assert(reachBatches==1);tests++;
 assert(gHandoffState.contract_kind==HC_EVENT&&gHandoffState.contract_target>=82&&gHandoffState.contract_target<128);tests++;
 {RegionalContentPlan p;assert(decode_site(gHandoffState.contract_target,&p)&&regional_content_reachable(p.area,p.cell));tests++;}
 handoff_init();gHandoffState.contract_step=1;contract_next();assert(gHandoffState.contract_kind==HC_WAVE);assert(gHandoffState.contract_target==34||gHandoffState.contract_target==59);tests+=2;
 handoff_init();gRegionalDiscovery[8].cache=(Spot){5,5};gRegionalDiscovery[8].marks=RC_MARK_CACHE;gRegionalDiscovery[6].cache=(Spot){9,9};gRegionalDiscovery[6].marks=RC_MARK_CACHE;
 gHandoffState.contract_step=2;contract_next();assert(gHandoffState.contract_kind==HC_ITEM&&gHandoffState.contract_target==38);tests++;
 /* Resume a pre-retirement cache in its existing room. The original seed
    must yield the same live replacement on every reload. */
 {
  int live=gHandoffState.contract_item;
  assert(eligible(live)&&!eligible(LI_OCARINA)&&!eligible(LI_KINSTONE_RED));tests++;
  for(i=0;i<ARRAY_COUNT(retired);i++){
   gHandoffState.contract_item=gHandoffState.inn_reward=gHandoffState.stock[3]=retired[i];
   gHandoffState.food_mask=retired_effects|(1u<<HF_FLEET);
   handoff_resume_regional(FALSE);
   assert(gHandoffState.contract_item==live&&gHandoffState.contract_target==38);
   assert(gHandoffState.inn_reward==LI_RUPEE50&&eligible(gHandoffState.stock[3]));
   assert(gHandoffState.food_mask==(1u<<HF_FLEET));tests+=3;
  }
  /* Maps and Astrolabes are available at their own regional chests.
     An old generic promise must resolve to a live, region-neutral prize. */
  for(i=0;i<2;i++){
   int id=i?LI_COMPASS:LI_MAP;
   assert(!eligible(id)&&withdrawn_reward(id));tests++;
   gHandoffState.stock[5]=gHandoffState.contract_item=gHandoffState.inn_reward=id;
   gHandoffState.prices[5]=450;
   handoff_resume_regional(FALSE);
   int item=gHandoffState.stock[5];
   assert(eligible(item)&&!withdrawn_reward(item)&&gHandoffState.prices[5]==450);tests++;
   assert(gHandoffState.contract_item==live&&gHandoffState.contract_target==38);tests++;
   assert(gHandoffState.inn_reward==LI_RUPEE50);tests++;
   handoff_resume_regional(FALSE);
   assert(gHandoffState.stock[5]==item);tests++;
  }
  gHandoffState.contract_item=gHandoffState.inn_reward=LI_OCARINA;
  gHandoffState.stock[1]=LI_BOMBS30;gHandoffState.stock[3]=LI_SHELLS;
  gHandoffState.stock[4]=LI_RED_SWORD;
  handoff_resume_regional(FALSE);
  assert(gHandoffState.contract_item==live&&gHandoffState.contract_target==38&&gHandoffState.contract_step==2);
  assert(gHandoffState.stock[1]==LI_BOMBS5&&eligible(gHandoffState.stock[3])&&gHandoffState.stock[4]==LI_RED_SWORD);
  assert(gHandoffState.inn_reward==LI_RUPEE50&&handoff_claim_inn_reward()&&owned[LI_RUPEE50]&&!handoff_claim_inn_reward());tests+=3;
  gHandoffState.contract_item=0x101;gHandoffState.inn_reward=HANDOFF_FLEET;
  handoff_resume_regional(FALSE);
  assert(gHandoffState.contract_item==live&&gHandoffState.inn_reward==HANDOFF_FLEET);tests++;
  gHandoffState.contract_item=LI_OCARINA;handoff_resume_regional(FALSE);
  handoff_notify(HN_ITEM,AREA_FOREST,7,live);
  assert(gHandoffState.contract_step==2);tests++;
  handoff_notify(HN_ITEM,AREA_FOREST,6,live);
  assert(gHandoffState.contract_step==3&&!owned[LI_WIND_ELEMENT]);tests++;
 }
 gRegionalDiscovery[6].cache=(Spot){0,0};gHandoffState.contract_step=2;contract_next();assert(gHandoffState.contract_kind==HC_WAVE);tests++;
 handoff_init();for(i=0;i<3;i++){gWorld.key_cell[i]=i;gWorld.cells[i].flags=0;gWorld.myst_flags[i]=0;}
 gHandoffState.contract_step=3;contract_next();assert(!gHandoffState.contract_state&&!gHandoffState.contract_target);tests++;
 for(i=0;i<3;i++){gWorld.cells[i].flags=CF_ITEM_TAKEN;gWorld.myst_flags[i]=MF_WON;}
 contract_next();assert(gHandoffState.contract_state==1&&gHandoffState.contract_kind==HC_BOSS&&gHandoffState.contract_target==85);tests++;
 gGame.area=AREA_HANDOFF;s.site=85;spawnedGoal=winCalls=0;
 handoff_notify(HN_BOSS,AREA_HANDOFF,85,0);
 assert(gHandoffState.contract_step==4&&pact_chest(85)&&!pact_chest(86)&&!gHandoffState.contract_item&&!spawnedGoal&&!winCalls);tests++;
 handoff_notify(HN_ITEM,AREA_HANDOFF,85,LI_EARTH_ELEMENT);
 assert(!winCalls&&!owned[LI_FOURSWORD]&&!owned[LI_EARTH_ELEMENT]);tests++;
 /* A pre-patch save after killing the guardian still has a chest to open. */
 gHandoffState.contract_kind=HC_ITEM;gHandoffState.contract_item=LI_EARTH_ELEMENT;
 handoff_resume_regional(FALSE);
 assert(pact_chest(85)&&HBIT(gHandoffState.won,85)&&HBIT(gHandoffState.completed,85)&&!gHandoffState.contract_item);tests++;
 s.prize=1;claim();claim();
 assert(gHandoffState.contract_state==2&&winCalls==1&&!owned[LI_FOURSWORD]&&!HBIT(gHandoffState.won,85)&&gHandoffState.score==200);tests++;
 gHandoffState.quest.origin_area=AREA_HANDOFF;gHandoffState.quest.state=2;handoff_resume_regional(TRUE);assert(gHandoffState.contract_step==0&&gHandoffState.contract_target>=82&&gHandoffState.quest.state==0&&!owned[LI_FOURSWORD]);tests++;
 fixtureReach[3]=0;fixturePlan[5].event_kind=HS_MINIBOSS;fixturePlan[5].stage=1;
 gHandoffState.contract_step=3;gWorld.cells[1].flags=0;
 contract_next();assert(!gHandoffState.contract_state);tests++;
 gWorld.cells[1].flags=CF_ITEM_TAKEN;
 contract_next();assert(gHandoffState.contract_state==1&&gHandoffState.contract_kind==HC_BOSS&&gHandoffState.contract_target==fixturePlan[5].interior_site);tests++;
 fixtureReach[3]=1;fixturePlan[5].event_kind=HS_POTS;
 {
  HandoffQuest q={0};q.kind=HQ_COURIER;q.target_area=AREA_CREAM;q.target_cell=CC_WIDTH+2;
  quest_guidance(&q,FALSE);assert(strstr(fixtureText,"right ladder")&&strstr(fixtureText,"Cream entrance in C2")&&strstr(fixtureText,"Failure costs nothing"));tests++;
  q.kind=HQ_HUNT;q.count=3;q.quota=8;q.timer=239;
  quest_guidance(&q,TRUE);assert(strstr(fixtureText,"5 more foes in 4 seconds")&&!strstr(fixtureText,"Failure costs"));tests++;
 }
 {int bosses[3]={0};for(i=0;i<300;i++){s.seed=i;int type=chamber_boss_type();if(type==LE_GIANT_CHUCHU_GREEN)bosses[0]++;else if(type==LE_GIANT_CHUCHU_ELECTRIC)bosses[1]++;else if(type==LE_BIG_OCTOROK)bosses[2]++;else assert(0);}assert(bosses[0]&&bosses[1]&&bosses[2]);tests++;}
 for(i=0;i<4;i++){
  handoff_init();gPl.hp=64;gPl.gilt=999;gHandoffState.food_mask=1u<<HF_WALK_SPEED;
  gHandoffState.quest.state=2;gHandoffState.quest.stake=i;gHandoffState.difficulty=12;
  quest_fail();assert(gHandoffState.quest.state==4);
  assert(gPl.gilt==(i==0?999:i==1?949:i==2?899:799));assert(gPl.hp==(i<2?64:32));
  assert(i==3?!FOOD(HF_WALK_SPEED):FOOD(HF_WALK_SPEED));tests+=4;
 }
 /* At the highest stake, a failed quest without a food blessing must
    neither impose a curse nor consume unrelated upgrades. */
 handoff_init();gPl.hp=64;gPl.gilt=999;
 gHandoffState.food_mask=(1u<<HF_FLEET)|(1u<<HF_SWORD_EDGE)|(1u<<HF_BEAM_ANY);
 gHandoffState.quest.state=2;gHandoffState.quest.stake=3;gHandoffState.quest.kind=HQ_POT;
 quest_guidance(&gHandoffState.quest,FALSE);
 assert(strstr(fixtureText,"if you have one")&&!strstr(fixtureText,"curse"));tests++;
 quest_fail();
 assert(gPl.gilt==799&&gPl.hp==32&&gHandoffState.quest.state==4);
 assert(gHandoffState.food_mask==((1u<<HF_FLEET)|(1u<<HF_SWORD_EDGE)|(1u<<HF_BEAM_ANY)));
 assert(!strstr(fixtureText,"curse"));tests+=3;
 handoff_init();gHandoffState.entitlement_mode=1;
 assert(!handoff_event_unlocked(HS_POTS));assert(!handoff_event_unlocked(HS_FAIRY));assert(!handoff_region_unlocked(AREA_CREAM));assert(handoff_difficulty_cap()==3);tests+=4;
 gHandoffState.score=500;assert(handoff_event_unlocked(HS_POTS));assert(handoff_region_unlocked(AREA_CREAM));assert(!handoff_event_unlocked(HS_BOSS));tests+=3;
 gHandoffState.wins=1;assert(handoff_event_unlocked(HS_FAIRY));assert(handoff_difficulty_cap()==5);tests+=2;
 gHandoffState.score=1500;assert(handoff_event_unlocked(HS_BOSS));assert(handoff_difficulty_cap()==6);tests+=2;
 gHandoffState.entitlement_mode=0;gHandoffState.score=0;gHandoffState.wins=0;
 for(i=0;i<HS_COUNT;i++){assert(handoff_event_unlocked(i));tests++;}
 assert(handoff_region_unlocked(AREA_CREAM));assert(handoff_difficulty_cap()==12);tests+=2;
 gHandoffState.quest=(HandoffQuest){0};gHandoffState.contract_state=0;assert(!entitlement_would_strand_cream());tests++;
 gHandoffState.quest.kind=HQ_COURIER;gHandoffState.quest.state=2;gHandoffState.quest.origin_area=AREA_FOREST;gHandoffState.quest.target_area=AREA_CREAM;assert(entitlement_would_strand_cream());tests++;
 gHandoffState.quest.kind=HQ_HUNT;assert(!entitlement_would_strand_cream());tests++;
 gHandoffState.quest.origin_area=AREA_CREAM;assert(entitlement_would_strand_cream());tests++;
 gHandoffState.score=500;assert(!entitlement_would_strand_cream());gHandoffState.score=0;gHandoffState.quest.state=3;tests++;
 gHandoffState.contract_state=1;gHandoffState.contract_target=59;assert(entitlement_would_strand_cream());gHandoffState.contract_target=34;assert(!entitlement_would_strand_cream());tests+=2;
 for(i=0;i<13;i++){int total=0;for(j=0;j<6;j++)total+=sTierWeights[i][j];assert(total==100);tests++;}
 printf("{\"passed\":%d,\"pool_boards\":1528,\"corrupt_boards_rejected\":2000,\"gift_free_seeds\":1000,\"reward_draws\":10000,\"HandoffState_bytes\":%u}\n",tests,(unsigned)sizeof(HandoffState));return 0;
}
'''
def main():
 p=argparse.ArgumentParser();p.add_argument('--report',type=Path);a=p.parse_args()
 with tempfile.TemporaryDirectory(prefix='handoff-host-') as t:
  c=Path(t)/'test.c';binary=Path(t)/'test';c.write_text(HARNESS)
  cmd=['gcc','-std=gnu99','-Os','-ffunction-sections','-fdata-sections','-Wno-attributes','-I'+str(GAME/'src'),'-I'+str(GAME/'build/gen'),str(c),'-Wl,--gc-sections','-o',str(binary)]
  compiled=subprocess.run(cmd,capture_output=True,text=True)
  if compiled.returncode:raise RuntimeError(compiled.stdout+compiled.stderr)
  run=subprocess.run([str(binary)],capture_output=True,text=True)
  if run.returncode:raise RuntimeError(run.stdout+run.stderr)
  raw=run.stdout
  result=json.loads(raw)
  result['method']=__doc__
  result['scope']='Actual C event/economy/puzzle and adaptive-chain functions with explicit admitted-graph, actor-spawn and UI spies. Native movement, collision, pixels and timing require the separate mGBA tests.'
  result['source_sha256']={n:hashlib.sha256((GAME/n).read_bytes()).hexdigest() for n in ('src/handoff_events.c','src/handoff_field.inc','src/handoff_events.h','src/legacy_items_metadata.inc','src/area_tools.h','src/legacy_items.h')}
  result['tool_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
  out=json.dumps(result,indent=2)+'\n'
  print(out,end='')
  if a.report:a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(out)
if __name__=='__main__':main()
