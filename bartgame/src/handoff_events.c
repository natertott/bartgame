/* Original additive challenge annex and handoff systems. No existing event,
   region, player art or default loadout is replaced. */
#include "handoff_events.h"
#include "area_tools.h"
#include "arcade.h"
#include "legacy_items.h"
#include "legacy_enemies.h"
#include "player.h"
#include "room.h"
#include "chambers.h"
#include "world.h"
#include "react.h"
#include "game.h"
#include "video.h"
#include "objects.h"
#include "text.h"
#include "ui.h"
#include "sound.h"
#include "util.h"
#include "handoff_objects.h"
#include "handoff_mobility.h"
#include "world_tokens.h"
#include "cream_room.h"
#include "journal.h"
#include "save.h"
#include "myst.h"
#include "regional_content.h"
#include "cream_runtime.h"
#include "card_traders.h"
#include "trading_cards.h"
#include "enemy.h"
#include "npc.h"

#define HBIT(a,n) (((a)[(unsigned)(n)>>3]>>((n)&7))&1)
#define HSET(a,n) ((a)[(unsigned)(n)>>3]|=1u<<((n)&7))
#define FOOD(n) ((gHandoffState.food_mask>>(n))&1u)
#define CARGO_MAGIC 0xCB
#define BOARD_X s.board_x
#define BOARD_Y s.board_y
#define NODE_X 16
#define NODE_Y 11
HandoffState gHandoffState EWRAM_BSS;
u16 gHandoffPuzzleIndex,gHandoffPushes;
u8 gHandoffBoardBlocks[3],gHandoffBoardPlayer,gHandoffBoardSolved;
static struct {
    u32 seed,clock,clean;
    Rng rng;
    u16 tile,timer,invulnerable,cadence,picolyte_ticks,sleep_timer;
    u8 sleep_choice;
    u8 picolyte;
    s16 recipient_x,recipient_y;
    u8 site,kind,phase,count,quota,request,exit,plate,last_plate;
    u8 memory_input,memory_show,prize,theme,scene_active,cargo_next;
    u8 switch_mask,stealth_alert,visited_courier,return_kind;
    u8 cast[5],shares[5],cast_count,flavor,wave_target,board_x,board_y,goal_spawned;
} s __attribute__((section(".ewram_bss.handoff_runtime")));
/* Loaded field context. Only small topology/anchor records are retained;
   outdoor floors, trees and mandatory routes belong to their normal generator. */
static struct {
    RegionalContentPlan plan;
    u8 active,quest_ready,board,point_count,wave_site,cadence,goal_spawned,door_latch,door_frame,door_sheet,door_pal,door_base,scav_dir;
    u8 card_golden_spawned;
    u8 component[96],scav_path[768];
    u8 owned[ACTOR_MAX];
    u16 queue[768],pause,tile,door_tile,icons[32];
    Spot points[12],giver,receiver;
    RegionalContentRect board_rect;
    u32 warning[ROOM_MAX_H],watch_revision;
    u8 watch_turn,watch_grace;
} r __attribute__((section(".ewram_bss.regional_events")));
static void quest_fail(void);
static void contract_next(void);
static bool8 regional_quest_local(void);
static void regional_enter(int area,int cell);
static void regional_tick(void);
static bool8 regional_interact(void);
static void regional_draw(void);
static void field_prop(int frame,int x,int y,int priority);
static void regional_enemy_killed(int type,int px,int py);
static void regional_tool(int kind,int x0,int y0,int x1,int y1);
static void regional_tile(int tx,int ty);
static bool8 regional_scene(void);
static bool8 decode_site(int site,RegionalContentPlan* out);
static bool8 regional_door_solid(int x0,int y0,int x1,int y1);
static void materialize_goal(void);
static void refresh_rank(void){u32 score=gHandoffState.score;gHandoffState.rank=score>=2000?4:score>=800?3:score>=250?2:score>=50?1:0;}
static const s8 sDX[4]={0,1,0,-1},sDY[4]={-1,0,1,0};
static const s16 sDesk[][2]={{12,8},{17,8},{22,8},{7,14},{12,14},{17,14},{22,14}};
static const char* const sSiteNames[HS_COUNT]={
 "Annex","Item Cache","Champion","Stranger","Three Waves","Hidden Pot","Fairy Well",
 "Memory: Learn","Memory: Recall","Floor Plates","Block Template","Block Maze","Censers","Clean-up",
 "Survival","Endless Arena","Pot Quest","Hunt Quest","Scavenger Quest","Stealth Quest","Carry Quest",
 "Courier Quest","Block Quest","Portal Trial","Secret Pocket","Boss Trial","Golden Fusion","Traversal Course","Object Workshop"};
/* Indices are saved food_mask bits. Holes reserve the withdrawn effects.
   Fleet is granted by the arena, independently of inventory items. */
static const u8 sFoodItems[HF_FLEET]={
 [HF_SWORD_KNOCKBACK]=LI_BRIOCHE, [HF_WALK_SPEED]=LI_CROISSANT, [HF_STEADFAST]=LI_CAKE,
 [HF_IMMUNE_FIRE]=LI_QST_BOOK1, [HF_IMMUNE_ICE]=LI_QST_BOOK2, [HF_IMMUNE_SHOCK]=LI_QST_BOOK3,
 [HF_DROP_GILT]=LI_QST_TINGLE_TROPHY, [HF_DROP_KINSTONES]=LI_JABBERNUT,
 [HF_DROP_HEARTS]=LI_QST_CARLOV_MEDAL, [HF_CHEAP_SHOP]=LI_QST_BROKEN_SWORD,
 [HF_SWORD_EDGE]=LI_QST_SWORD, [HF_BEAM_ANY]=LI_GREEN_SWORD
};
static int sx(int tx){return tx*16+8;}
static int sy(int ty){return ty*16+14;}
#define CENSER_X(i) (8+(i)*8)
#define CENSER_Y 10
bool8 handoff_censer_cold(int i,int* tx,int* ty) {
 *tx=CENSER_X(i);*ty=CENSER_Y;
 return (s.clean&(1u<<i))!=0;
}
static bool8 near(int x,int y,int radius){return gPlayer&&ABS(PX(gPlayer->x)-x)<=radius&&ABS(PX(gPlayer->y)-y)<=radius;}
static bool8 finished(void){return HBIT(gHandoffState.completed,s.site);}
static void say(const char* message){textbox_open(message);}
static void clear_bytes(void* p,int n){u8* out=p;while(n--)*out++=0;}
static char* cat(char* p,const char* t){while(*t)*p++=*t++;*p=0;return p;}
static char* num(char* p,int n){char tmp[12];vwf_num(tmp,n,0);return cat(p,tmp);}
static void give(int item){
 if(item>=HANDOFF_GOLD_FLOW&&item<=HANDOFF_GOLD_RIGHT){gHandoffState.gold_owned|=1<<(item-HANDOFF_GOLD_FLOW);journal_note_gold_half(item-HANDOFF_GOLD_FLOW);sfx_play(SFX_KEY);handoff_notify(HN_ITEM,gGame.area,gGame.cell,item);}
 else if(item==HANDOFF_FLEET){gHandoffState.food_mask|=1u<<HF_FLEET;s.invulnerable=120;}
 else legacy_item_grant(item,1);
}
static const char* item_name(int item){
 static const char* const gold[]={"Flow gold half","Left gold half","Middle gold half","Right gold half"};
 const LegacyItemDef* d;
 if(item==HANDOFF_FLEET)return "Golden croissant: Fleet";
 if(item>=HANDOFF_GOLD_FLOW&&item<=HANDOFF_GOLD_RIGHT)return gold[item-HANDOFF_GOLD_FLOW];
 d=legacy_item_def(item);return d?d->name:"Fifty gilt";
}
/* Grants are committed at the point of victory. Only the receipts wait for
   other dialogue to finish, e.g. when a courier also awards a card. */
static u16 sReceipts[4];
static u8 sReceiptCount;
static void award(int item) {
 give(item);
 if(sReceiptCount<ARRAY_COUNT(sReceipts))sReceipts[sReceiptCount++]=item;
}
bool8 handoff_show_reward(void) {
 if(!sReceiptCount||!gPlayer||gPlayer->state==PS_DEAD||textbox_active())return FALSE;
 int item=sReceipts[0];
 --sReceiptCount;
 for(int i=0;i<sReceiptCount;i++)sReceipts[i]=sReceipts[i+1];
 char msg[256];
 char* p=cat(msg,INK_HIGH);
 p=cat(p,item_name(item));
 p=cat(p,INK_BASE "\n");
 const LegacyItemDef* d=legacy_item_def(item);
 if(item>=HANDOFF_GOLD_FLOW&&item<=HANDOFF_GOLD_RIGHT)
  cat(p,"Fit the Flow half and the three statue halves in the Golden Fusion room.");
 else if(d)cat(p,d->description);
 say(msg);
 return TRUE;
}
static void cache_award(int item) {
 award(item);
 handoff_show_reward();
}
static bool8 bottle_empty(void){int i;for(i=0;i<4;i++)if(legacy_item_owned(LI_BOTTLE1+i)&&!gLegacyInventory.bottles[i])return TRUE;return FALSE;}
static bool8 eligible(int item){
 const LegacyItemDef* d=legacy_item_def(item);int i;
 if(item>=HANDOFF_GOLD_FLOW&&item<=HANDOFF_GOLD_RIGHT)return !(gHandoffState.gold_owned&(1<<(item-HANDOFF_GOLD_FLOW)));
 if(!d||!legacy_item_active(item)||item==LI_MAP||item==LI_COMPASS)return FALSE;
 if(!handoff_item_unlocked(item))return FALSE;
 for(i=0;i<ARRAY_COUNT(sFoodItems);i++)if(sFoodItems[i]==item){if(FOOD(i))return FALSE;return item!=LI_GREEN_SWORD||legacy_item_owned(LI_SKILL_SWORD_BEAM);}
 if(!(d->flags&LIF_REPEAT)&&legacy_item_owned(item))return FALSE;
 if(item==LI_BOTTLE1){for(i=0;i<4;i++)if(!legacy_item_owned(LI_BOTTLE1+i))return TRUE;return FALSE;}
 if(item==LI_BOMBBAG)return legacy_item_owned(LI_BOMBS)&&gLegacyInventory.bomb_bag<3;
 if(item==LI_LARGE_QUIVER)return legacy_item_owned(LI_BOW)&&gLegacyInventory.quiver<3;
 if(item==LI_REMOTE_BOMBS)return legacy_item_owned(LI_BOMBS);
 if(item==LI_LIGHT_ARROW||item==LI_ARROW_BUTTERFLY)return legacy_item_owned(LI_BOW);
 if(item==LI_MAGIC_BOOMERANG)return legacy_item_owned(LI_BOOMERANG);
 if(item==LI_BLUE_SWORD)return legacy_item_owned(LI_RED_SWORD);
 if(item==LI_FOURSWORD)return legacy_item_owned(LI_BLUE_SWORD);
 if(item==LI_SKILL_DOWN_THRUST)return legacy_item_owned(LI_ROCS_CAPE);
 if(item==LI_SKILL_FAST_SPLIT)return legacy_item_owned(LI_FOURSWORD)&&legacy_item_owned(LI_SKILL_SPIN_ATTACK);
 if(item==LI_SKILL_GREAT_SPIN||item>=LI_SKILL_FAST_SPIN)return legacy_item_owned(LI_SKILL_SPIN_ATTACK);
 if(item==LI_GREEN_SWORD)return legacy_item_owned(LI_SKILL_SWORD_BEAM)&&!FOOD(HF_BEAM_ANY);
 if(item==LI_DIG_BUTTERFLY)return legacy_item_owned(LI_MOLE_MITTS);
 if(item==LI_SWIM_BUTTERFLY)return legacy_item_owned(LI_FLIPPERS);
 if(item>=LI_BOTTLE_MILK&&item<=LI_CHARM_DIN)return bottle_empty();
 return TRUE;
}
typedef struct{u16 item;u8 cat,tier,repeat;} Reward;
static const Reward sRewards[]={
 {LI_RUPEE50,LCAT_REWARD,0,1},
 {LI_HEART_PIECE,LCAT_REWARD,0,1},
 {LI_BOTTLE_MILK,LCAT_REWARD,0,1},
 {LI_BOTTLE_MINERAL_WATER,LCAT_REWARD,0,1},
 {LI_BOTTLE_PICOLYTE_RED,LCAT_REWARD|LCAT_CHARM,0,1},
 {LI_BOTTLE_PICOLYTE_ORANGE,LCAT_REWARD|LCAT_CHARM,0,1},
 {LI_BOTTLE_PICOLYTE_YELLOW,LCAT_REWARD|LCAT_CHARM,0,1},
 {LI_BOTTLE_PICOLYTE_GREEN,LCAT_REWARD|LCAT_CHARM,0,1},
 {LI_BOTTLE_PICOLYTE_BLUE,LCAT_REWARD|LCAT_CHARM,0,1},
 {LI_BOTTLE_PICOLYTE_WHITE,LCAT_REWARD|LCAT_CHARM,0,1},
 {LI_BOTTLE1,LCAT_REWARD,0,1},
 {LI_RUPEE100,LCAT_REWARD,1,1},
 {LI_BOTTLE_RED_POTION,LCAT_REWARD,1,1},
 {LI_RUPEE200,LCAT_REWARD,2,1},
 {LI_HEART_CONTAINER,LCAT_REWARD,2,1},
 {LI_BOTTLE_FAIRY,LCAT_REWARD,2,1},
 {LI_BOW,LCAT_WEAPON,0,0},
 {LI_BOMBS,LCAT_WEAPON | LCAT_KEY,0,0},
 {LI_BOOMERANG,LCAT_WEAPON,0,0},
 {LI_BOMBBAG,LCAT_WEAPON,0,1},
 {LI_LARGE_QUIVER,LCAT_WEAPON,0,1},
 {LI_REMOTE_BOMBS,LCAT_WEAPON,1,0},
 {LI_BOTTLE1,LCAT_WEAPON,1,1},
 {LI_GUST_JAR,LCAT_WEAPON,1,0},
 {LI_FIRE_ROD,LCAT_WEAPON,1,0},
 {LI_RED_SWORD,LCAT_WEAPON,1,0},
 {LI_BLUE_SWORD,LCAT_WEAPON,2,0},
 {LI_FOURSWORD,LCAT_WEAPON|LCAT_KEY,2,0},
 {LI_QST_LONLON_KEY,LCAT_KEY,1,0},
 {LI_QST_GRAVEYARD_KEY,LCAT_KEY,1,0},
 {HANDOFF_GOLD_FLOW,LCAT_KEY,1,0},
 {HANDOFF_GOLD_LEFT,LCAT_KEY,1,0},
 {HANDOFF_GOLD_MIDDLE,LCAT_KEY,1,0},
 {HANDOFF_GOLD_RIGHT,LCAT_KEY,1,0},
 {LI_MAGIC_BOOMERANG,LCAT_WEAPON,2,0},
 {LI_MIRROR_SHIELD,LCAT_WEAPON,2,0},
 {LI_LIGHT_ARROW,LCAT_WEAPON,2,0},
 {LI_SKILL_SPIN_ATTACK,LCAT_SKILL,0,0},
 {LI_SKILL_ROCK_BREAKER,LCAT_SKILL,0,0},
 {LI_SKILL_ROLL_ATTACK,LCAT_SKILL,0,0},
 {LI_SKILL_SWORD_BEAM,LCAT_SKILL,1,0},
 {LI_SKILL_DOWN_THRUST,LCAT_SKILL,2,0},
 {LI_SKILL_GREAT_SPIN,LCAT_SKILL,2,0},
 {LI_SKILL_FAST_SPIN,LCAT_SKILL,2,0},
 {LI_SKILL_FAST_SPLIT,LCAT_SKILL,2,0},
 {LI_SKILL_LONG_SPIN,LCAT_SKILL,2,0},
 {LI_ARROW_BUTTERFLY,LCAT_STAT,0,0},
 {LI_DIG_BUTTERFLY,LCAT_STAT,0,0},
 {LI_SWIM_BUTTERFLY,LCAT_STAT,0,0},
 {LI_CHARM_NAYRU,LCAT_STAT,2,1},
 {LI_CHARM_FARORE,LCAT_STAT,2,1},
 {LI_CHARM_DIN,LCAT_STAT,2,1},
 {LI_BRIOCHE,LCAT_CHARM,1,0},
 {LI_CROISSANT,LCAT_CHARM,1,0},
 {LI_CAKE,LCAT_CHARM,1,0},
 {LI_QST_BOOK1,LCAT_CHARM,1,0},
 {LI_QST_BOOK2,LCAT_CHARM,1,0},
 {LI_QST_BOOK3,LCAT_CHARM,1,0},
 {LI_QST_TINGLE_TROPHY,LCAT_CHARM,1,0},
 {LI_JABBERNUT,LCAT_CHARM,1,0},
 {LI_QST_CARLOV_MEDAL,LCAT_CHARM,1,0},
 {LI_QST_BROKEN_SWORD,LCAT_CHARM,1,0},
 {LI_QST_SWORD,LCAT_CHARM,1,0},
 {LI_GREEN_SWORD,LCAT_CHARM,1,0},
 {LI_PEGASUS_BOOTS,LCAT_KEY,1,0},
 {LI_ROCS_CAPE,LCAT_KEY,1,0},
 {LI_MOLE_MITTS,LCAT_KEY,1,0},
 {LI_FLIPPERS,LCAT_KEY,1,0},
 {LI_LANTERN_OFF,LCAT_KEY,1,0},
 {LI_PACCI_CANE,LCAT_KEY,2,0},
 {LI_GRIP_RING,LCAT_KEY,2,0},
 {LI_POWER_BRACELETS,LCAT_KEY,2,0},
};
static int reward_pick(int cats,int tier,u32 roll){
 int i,n=0,chosen=LI_RUPEE50,pass;
 for(pass=0;pass<3;pass++){
  n=0;
  for(i=0;i<ARRAY_COUNT(sRewards);i++){
   const Reward* r=&sRewards[i];
   if(!(r->cat&cats)||r->tier!=tier||!eligible(r->item))continue;
   if(!r->repeat&&r->item<LI_COUNT&&legacy_item_owned(r->item)&&r->item!=LI_GREEN_SWORD)continue;
   if(hash32(roll,i)%(++n)==0)chosen=r->item;
  }
  if(n)return chosen;
  tier=(tier+2)%3;
 }
 return LI_RUPEE50;
}
static int random_reward(int tier){
 if(tier<0){int r=rng_range(&s.rng,100);tier=r<60?0:r<90?1:2;}
 return reward_pick(LCAT_KEY|LCAT_REWARD|LCAT_WEAPON|LCAT_SKILL|LCAT_STAT|LCAT_CHARM,tier,rng_next(&s.rng));
}
static void shop_roll(void){
 int i;
 for(i=0;i<6;i++){
  int tier=i<3?0:i<5?1:2;
  gHandoffState.stock[i]=reward_pick(LCAT_REWARD|LCAT_WEAPON|LCAT_SKILL|LCAT_STAT,tier,rng_next(&s.rng));
  gHandoffState.prices[i]=i<3?75:i<5?200:450;
 }
 gHandoffState.stock[0]=LI_HEART_PIECE;gHandoffState.prices[0]=100;
 gHandoffState.stock[1]=LI_BOMBS5;gHandoffState.prices[1]=25;
 gHandoffState.stock[2]=LI_ARROWS10;gHandoffState.prices[2]=25;
}
void handoff_init(void){sReceiptCount=0;clear_bytes(&gHandoffState,sizeof(gHandoffState));clear_bytes(&s,sizeof(s));s.request=255;}
void handoff_new_run(u32 seed){
 sReceiptCount=0;
 u32 score=gHandoffState.score;u16 wins=gHandoffState.wins,deaths=gHandoffState.deaths,runs=gHandoffState.runs;
 u8 difficulty=gHandoffState.difficulty,highest=gHandoffState.highest_difficulty,mode=gHandoffState.entitlement_mode;
 clear_bytes(&gHandoffState,sizeof(gHandoffState));
 /* No offers or bonus equipment. Older saves keep the items they earned. */
 gHandoffState.draft_state=HDRAFT_DONE;
 trading_cards_new_run();
 gHandoffState.score=score;gHandoffState.wins=wins;gHandoffState.deaths=deaths;gHandoffState.runs=runs+1;
 gHandoffState.difficulty=MIN(12,difficulty);gHandoffState.highest_difficulty=highest;gHandoffState.entitlement_mode=mode;
 gHandoffState.rank=score>=2000?4:score>=800?3:score>=250?2:score>=50?1:0;
 clear_bytes(&s,sizeof(s));s.request=255;rng_seed(&s.rng,seed^0xA44E177u);
 gHandoffState.fuser_cell[0]=gWorld.entry;gHandoffState.fuser_cell[1]=rng_range(&s.rng,CELLS);gHandoffState.fuser_cell[2]=rng_range(&s.rng,CC_ROOMS);
 gHandoffState.fuser_shape[0]=rng_range(&s.rng,3);gHandoffState.fuser_shape[1]=rng_range(&s.rng,3);gHandoffState.fuser_shape[2]=rng_range(&s.rng,3);
 gHandoffState.memory_length=4;
 for(int i=0;i<6;i++)gHandoffState.memory_code[i]=rng_range(&s.rng,4);
 shop_roll();
}
void handoff_on_win(void){gHandoffState.wins++;gHandoffState.score+=100+25*gHandoffState.difficulty;gHandoffState.difficulty=MIN(12,gHandoffState.difficulty+1);gHandoffState.highest_difficulty=MAX(gHandoffState.highest_difficulty,gHandoffState.difficulty);refresh_rank();}
void handoff_on_death(void){quest_fail();gHandoffState.deaths++;if(gHandoffState.difficulty>1)gHandoffState.difficulty--;else gHandoffState.difficulty=1;}
bool8 handoff_apply_item_effect(int item,int amount){
 int i;
 if(item<=LI_NONE||amount<=0)return FALSE;
 if(item>=LI_BOTTLE_PICOLYTE_RED&&item<=LI_BOTTLE_PICOLYTE_WHITE){s.picolyte=item-LI_BOTTLE_PICOLYTE_RED+1;s.picolyte_ticks=1800;return TRUE;}
 if(item>=LI_CHARM_NAYRU&&item<=LI_CHARM_DIN){gHandoffState.charm_mask|=1<<(item-LI_CHARM_NAYRU);return TRUE;}
 for(i=0;i<ARRAY_COUNT(sFoodItems);i++)if(sFoodItems[i]==item){
  if(item==LI_GREEN_SWORD&&!legacy_item_owned(LI_SKILL_SWORD_BEAM))return FALSE;
  gHandoffState.food_mask|=1u<<i;
   return TRUE;
 }
 return FALSE;
}
int handoff_outgoing_damage(int d){if(d<=0)return 0;d+=FOOD(HF_SWORD_EDGE);if(gHandoffState.charm_mask&HC_FARORE)d=d*3/2;if(gHandoffState.charm_mask&HC_DIN)d*=2;return MAX(1,d);}
int handoff_incoming_damage(int d){if(d<=0)return 0;if(s.invulnerable)return 0;if(gHandoffState.charm_mask&HC_NAYRU)d/=4;if(gHandoffState.charm_mask&HC_FARORE)d/=2;return MAX(1,d);}
int handoff_walk_speed(int v){return FOOD(HF_WALK_SPEED)?v*3/2:v;}
int handoff_player_knockback(int v){return FOOD(HF_STEADFAST)?0:v;}
int handoff_sword_knockback(int v){return FOOD(HF_SWORD_KNOCKBACK)?v*2:v;}
int handoff_immunities(void){return (FOOD(HF_IMMUNE_FIRE)?1:0)|(FOOD(HF_IMMUNE_ICE)?2:0)|(FOOD(HF_IMMUNE_SHOCK)?4:0);}
bool8 handoff_beam_any_health(void){return FOOD(HF_BEAM_ANY);}
int handoff_shop_price(int p){return FOOD(HF_CHEAP_SHOP) && p > 0 ? CLAMP(p * 3 / 4, 1, 50) : p;}
int handoff_drop_bias(int k){
 int base=k==0?FOOD(HF_DROP_GILT):k==1?FOOD(HF_DROP_KINSTONES):k==2?FOOD(HF_DROP_HEARTS):0;
 int p=s.picolyte_ticks?s.picolyte:0;
 return base||(p==4)||(k==0&&(p==2||p==3))||(k==1&&p==5)||(k==2&&(p==1||p==2))||(k==3&&p==6);
}
/* Handoff difficulty table, including genuinely empty easy bands. */
static const u8 sTierWeights[13][6]={
 {100,0,0,0,0,0},{75,25,0,0,0,0},{50,45,5,0,0,0},{25,40,26,6,2,1},
 {18,37,32,10,2,1},{13,33,34,16,3,1},{9,27,35,22,6,1},{6,22,34,27,10,1},
 {4,17,32,31,15,1},{3,13,29,33,21,1},{3,10,25,34,26,2},{2,8,22,34,31,3},{1,7,19,34,35,4}};
int handoff_pick_enemy(int d,int role,u32 roll){
 int i,r=roll%100,tier=1,count=0,chosen=-1;d=CLAMP(d,0,12);
 for(i=0;i<6;i++){if(r<sTierWeights[d][i]){tier=i+1;break;}r-=sTierWeights[d][i];}
 for(i=LEGACY_ENEMY_BASE;i<LE_GIANT_CHUCHU_GREEN;i++){
  const LegacyEnemyDef*def=legacy_enemy_def(i);
  if(!def||def->tier!=tier||(role&&!(def->roles&role))||!legacy_enemy_can_spawn(i))continue;
  if(hash32(roll,i)%(++count)==0)chosen=i;
 }
 return chosen>=0?chosen:legacy_enemy_pick(tier,hash32(roll,d));
}
/* Opt-in entitlement rules never affect the ordinary world or required tool
   trials. The source's paused meta vision is exposed as a separate contract. */
bool8 handoff_entitlement_earned(enum HandoffEntitlement kind){
 switch(kind){
 case HENT_FIELD:return gHandoffState.score>=500||gHandoffState.wins>=1;
 case HENT_POTS:return gHandoffState.score>=500;
 case HENT_FAIRY:return gHandoffState.wins>=1;
 case HENT_ADVANCED:return gHandoffState.score>=1500||gHandoffState.wins>=2;
 }
 return FALSE;
}
bool8 handoff_item_unlocked(int item){
 const LegacyItemDef*d=legacy_item_def(item);if(!gHandoffState.entitlement_mode||!d)return TRUE;
 if(d->category&LCAT_KEY)return TRUE;
 if(d->tier==0)return TRUE;
 return handoff_entitlement_earned(d->tier==1?HENT_FIELD:HENT_ADVANCED);
}
bool8 handoff_event_unlocked(int kind){
 if(!gHandoffState.entitlement_mode)return TRUE;
 if(kind==HS_POTS||kind==HS_QUEST_POT)return handoff_entitlement_earned(HENT_POTS);
 if(kind==HS_FAIRY)return handoff_entitlement_earned(HENT_FAIRY);
 if(kind==HS_PORTAL||kind==HS_POCKET||kind==HS_BOSS)return handoff_entitlement_earned(HENT_ADVANCED);
 if(kind==HS_MEMORY_SHOW||kind==HS_MEMORY_INPUT||kind==HS_BLOCK_TEMPLATE||kind==HS_BLOCK_MAZE||(kind>=HS_QUEST_HUNT&&kind<=HS_QUEST_BLOCKS))return handoff_entitlement_earned(HENT_FIELD);
 return TRUE;
}
bool8 handoff_region_unlocked(int area){return !gHandoffState.entitlement_mode||area!=AREA_CREAM||handoff_entitlement_earned(HENT_FIELD);}
int handoff_difficulty_cap(void){return gHandoffState.entitlement_mode?MIN(12,3+2*gHandoffState.wins+gHandoffState.score/1500):12;}
u8 handoff_switch_facts(int site){if((unsigned)site>=HANDOFF_SITE_LIMIT)return 0;if(HBIT(gHandoffState.completed,site))return 0xFF;return gGame.area==AREA_HANDOFF&&s.site==site&&s.kind==HS_SWITCHES?s.switch_mask:0;}

/* Native original push boards. These have certificates, not blind random
   blocks that happen to resemble a puzzle. */
#include "handoff_puzzles.inc"
const HandoffPuzzle* handoff_puzzle(int index){return &sPuzzlePool[(unsigned)index%HANDOFF_PUZZLE_COUNT];}
static int step(int c,int d){int x=c%5+sDX[d&3],y=c/5+sDY[d&3];return x<0||x>=5||y<0||y>=5?-1:y*5+x;}
static bool8 axis_ok(int a,int d){return !a||(a==1&&(d&1))||(a==2&&!(d&1));}
static u32 occupied(const u8* blocks){return (1u<<blocks[0])|(1u<<blocks[1])|(1u<<blocks[2]);}
static u32 flood(u32 walls,const u8* blocks,int at){
 u32 seen=0,old,blocked=walls|occupied(blocks);int c,d;
 if(at<0||at>=25||(blocked&(1u<<at)))return 0;
 seen=1u<<at;
 do{old=seen;for(c=0;c<25;c++)if(seen&(1u<<c))for(d=0;d<4;d++){int n=step(c,d);if(n>=0&&!(blocked&(1u<<n)))seen|=1u<<n;}}while(old!=seen);
 return seen;
}
bool8 handoff_puzzle_verify(const HandoffPuzzle* p){
 u8 b[3];int i,player=p->player;
 if(p->length>32||p->minimum>p->length||p->player>=25||p->entry>=25||p->goal>=25)return FALSE;
 for(i=0;i<3;i++){b[i]=p->blocks[i];if(b[i]>=25||p->axes[i]>2||(p->walls&(1u<<b[i])))return FALSE;}
 if(b[0]==b[1]||b[0]==b[2]||b[1]==b[2]||!(flood(p->walls,b,p->entry)&(1u<<player)))return FALSE;
 for(i=0;i<p->length;i++){
  int m=p->solution[i],which=m>>2,d=m&3,c,n,back;
  if(which>2)return FALSE;
  c=b[which];n=step(c,d);back=step(c,(d+2)&3);
  if(n<0||back<0||n==p->entry||n==p->goal||!axis_ok(p->axes[which],d)||((p->walls|occupied(b))&(1u<<n))||!(flood(p->walls,b,player)&(1u<<back)))return FALSE;
  b[which]=n;player=c;
 }
 return p->kind?!!(flood(p->walls,b,player)&(1u<<p->goal)):occupied(b)==p->goals;
}
static bool8 board_kind(void){return s.kind==HS_BLOCK_TEMPLATE||s.kind==HS_BLOCK_MAZE||s.kind==HS_QUEST_BLOCKS;}
static bool8 outside_entry(int x,int y,int c){
 return(c%5==0&&x==-1&&y==c/5)||(c%5==4&&x==5&&y==c/5)||(c/5==0&&y==-1&&x==c%5)||(c/5==4&&y==5&&x==c%5);
}
static void board_paint(void){
 const HandoffPuzzle* p=handoff_puzzle(gHandoffPuzzleIndex);int c,x,y;
 for(y=-1;y<=5;y++)for(x=-1;x<=5;x++){
  if(x>=0&&x<5&&y>=0&&y<5)continue;
  room_set(BOARD_X+x,BOARD_Y+y,(outside_entry(x,y,p->entry)||(p->kind&&outside_entry(x,y,p->goal)))?MT_CAVE_FLOOR0:MT_CAVE_WALL);
 }
 for(c=0;c<25;c++){
  u16 tile=p->walls&(1u<<c)?MT_CAVE_WALL:MT_CAVE_FLOOR0;
  room_set(BOARD_X+c%5,BOARD_Y+c/5,tile);
  if(!p->kind)room_set(19+c%5,BOARD_Y+c/5,p->goals&(1u<<c)?MT_CAVE_FLOOR_SWITCH:MT_CAVE_FLOOR0);
 }
}
void handoff_board_reset(void){
 const HandoffPuzzle* p=handoff_puzzle(gHandoffPuzzleIndex);int i;
 for(i=0;i<3;i++)gHandoffBoardBlocks[i]=p->blocks[i];
 gHandoffBoardPlayer=p->entry;gHandoffPushes=gHandoffBoardSolved=0;
 if(gPlayer)player_set_pos(sx(BOARD_X+p->entry%5),sy(BOARD_Y+p->entry/5));
 sfx_play(SFX_MENU);
}
bool8 handoff_board_push(int d){
 const HandoffPuzzle* p=handoff_puzzle(gHandoffPuzzleIndex);int i,c,next,back,bx,by;u32 region;
 if(!board_kind()||gHandoffBoardSolved||!gPlayer)return FALSE;
 bx=PX(gPlayer->x)/16-BOARD_X;by=PX(gPlayer->y)/16-BOARD_Y;
 if(bx<0||by<0||bx>=5||by>=5)return FALSE;
 c=bx+5*by;
 next=step(c,d);if(next<0)return FALSE;
 for(i=0;i<3;i++)if(gHandoffBoardBlocks[i]==next)break;
 if(i==3)return FALSE;
 back=step(next,d);
 if(back<0||back==p->entry||back==p->goal||!axis_ok(p->axes[i],d)||((p->walls|occupied(gHandoffBoardBlocks))&(1u<<back))){sfx_play(SFX_BUMP);return TRUE;}
 gHandoffBoardBlocks[i]=back;gHandoffBoardPlayer=next;gHandoffPushes++;
 player_set_pos(sx(BOARD_X+next%5),sy(BOARD_Y+next/5));sfx_play(SFX_HIT);
 region=flood(p->walls,gHandoffBoardBlocks,next);
 gHandoffBoardSolved=p->kind?!!(region&(1u<<p->goal)):occupied(gHandoffBoardBlocks)==p->goals;
 return TRUE;
}
bool8 handoff_box_solid(int x0,int y0,int x1,int y1){
 const HandoffPuzzle* p;int tx,ty,i;
 if(gGame.area!=AREA_HANDOFF){if(regional_door_solid(x0,y0,x1,y1)||handoff_objects_box_solid(x0,y0,x1,y1)||handoff_mobility_box_solid(x0,y0,x1,y1))return TRUE;if(!regional_quest_local()||!r.board)return FALSE;}
 if(s.kind==HS_TRAVERSAL)return handoff_mobility_box_solid(x0,y0,x1,y1);
 if(s.kind==HS_OBJECT_COURSE)return handoff_objects_box_solid(x0,y0,x1,y1);
 if(!board_kind())return FALSE;
 p=handoff_puzzle(gHandoffPuzzleIndex);
 for(ty=y0/16;ty<=y1/16;ty++)for(tx=x0/16;tx<=x1/16;tx++){
  int x=tx-BOARD_X,y=ty-BOARD_Y,c=y*5+x;
  if(x>=0&&x<5&&y>=0&&y<5){if(p->walls&(1u<<c))return TRUE;for(i=0;i<3;i++)if(gHandoffBoardBlocks[i]==c)return TRUE;}
  /* Only the certified entry/goal pierce the board's ring. */
  else if(x>=-1&&x<=5&&y>=-1&&y<=5){
   int entry=p->entry,goal=p->goal;
   bool8 e=outside_entry(x,y,entry);
   bool8 g=outside_entry(x,y,goal);
   if(!e&&!(p->kind&&g&&gHandoffBoardSolved))return TRUE;
  }
 }
 return FALSE;
}
static void finish(void){
 if(finished())return;
 HSET(gHandoffState.completed,s.site);HSET(gHandoffState.won,s.site);
 s.phase=9;s.prize=1;room_change_overlay(NODE_X,NODE_Y,MT_MYST_CHEST);sfx_play(SFX_SECRET);fx_spawn(FX_SPARK,sx(NODE_X),sy(NODE_Y));
 handoff_notify(s.kind==HS_WAVES||s.kind==HS_ARENA?HN_WAVE:(s.kind==HS_BOSS||(s.kind==HS_MINIBOSS&&gHandoffState.contract_kind==HC_BOSS&&gHandoffState.contract_target==s.site))?HN_BOSS:HN_EVENT,AREA_HANDOFF,s.site,0);
}
static void claim(void){
 int item;if(!s.prize||!HBIT(gHandoffState.won,s.site))return;
 s.prize=0;room_change_overlay(NODE_X,NODE_Y,MT_MYST_CHEST_OPEN);gHandoffState.won[s.site>>3]&=~(1<<(s.site&7));
 if(s.site>=CREAM_TRIAL_FIRST&&s.site<CREAM_TRIAL_FIRST+CREAM_TRIAL_COUNT) {
  cream_runtime_claim_trial(s.site);sfx_play(SFX_CHEST);return;
 }
 item=gHandoffState.contract_state==1&&gHandoffState.contract_kind==HC_ITEM&&s.site==gHandoffState.contract_target?gHandoffState.contract_item:random_reward(s.kind==HS_BOSS?2:s.kind==HS_MINIBOSS?1:-1);
 cache_award(item);sfx_play(SFX_CHEST);
}
typedef struct{u8 min_diff,weight,slots,percent,force;u8 role[5],share[5];} WaveShape;
/* Source's ten ordinary shapes plus its later Elite Trio addition. */
static const WaveShape sShapes[]={
 {0,30,3,100,0,{0,0,0},{34,33,33}},
 {0,12,1,150,0,{LE_ROLE_CHAFF},{100}},
 {2,14,5,100,0,{LE_ROLE_CHAFF,LE_ROLE_FAST,LE_ROLE_FLYER,LE_ROLE_AMBUSH,LE_ROLE_RANGED},{20,20,20,20,20}},
 {2,10,2,100,0,{LE_ROLE_FLYER|LE_ROLE_FAST,LE_ROLE_SLOW},{60,40}},
 {3,10,2,100,0,{LE_ROLE_AMBUSH,LE_ROLE_FAST},{65,35}},
 {4,10,3,90,0,{LE_ROLE_RANGED,LE_ROLE_RANGED,LE_ROLE_FAST},{35,35,30}},
 {4,8,3,100,0,{LE_ROLE_HEAVY,LE_ROLE_CHAFF,LE_ROLE_CHAFF},{15,45,40}},
 {5,6,2,100,0,{LE_ROLE_THIEF,LE_ROLE_FAST},{50,50}},
 {6,6,2,35,0,{LE_ROLE_HEAVY,LE_ROLE_HEAVY},{50,50}},
 {6,8,2,100,0,{LE_ROLE_RANGED,LE_ROLE_SLOW},{40,60}},
 {8,7,1,25,6,{LE_ROLE_HEAVY},{100}}
};
static void cast_wave_at(int difficulty){
 int i,j,total=0,roll,shape=0,budget=20;
 for(i=0;i<ARRAY_COUNT(sShapes);i++)if(sShapes[i].min_diff<=difficulty)total+=sShapes[i].weight;
 roll=rng_range(&s.rng,total);
 for(i=0;i<ARRAY_COUNT(sShapes);i++)if(sShapes[i].min_diff<=difficulty){if(roll<sShapes[i].weight){shape=i;break;}roll-=sShapes[i].weight;}
 s.theme=shape;s.cast_count=0;s.flavor=rng_range(&s.rng,4)==0?1+rng_range(&s.rng,5):0;
 for(i=0;i<sShapes[shape].slots;i++){
  int type=-1;
  for(j=0;j<48;j++){
   int n=sShapes[shape].force?legacy_enemy_pick(sShapes[shape].force,rng_next(&s.rng)):handoff_pick_enemy(difficulty,sShapes[shape].role[i],rng_next(&s.rng));
   const LegacyEnemyDef*d=legacy_enemy_def(n);int k;
   if(!d||d->cost>budget||!legacy_enemy_can_spawn(n))continue;
   for(k=0;k<s.cast_count;k++)if(s.cast[k]==n)break;
   if(k<s.cast_count&&j<32)continue;
   if(s.flavor&&d->theme!=s.flavor&&j<24)continue;
   type=n;budget-=d->cost;break;
  }
  if(type>=0){s.cast[s.cast_count]=type;s.shares[s.cast_count]=sShapes[shape].share[i];s.cast_count++;}
 }
 if(!s.cast_count){s.cast[0]=handoff_pick_enemy(difficulty,0,rng_next(&s.rng));s.shares[0]=100;s.cast_count=1;}
}
static void cast_wave(void){cast_wave_at(gHandoffState.difficulty);}
static int wave_pick(void){
 int i,total=0,r;for(i=0;i<s.cast_count;i++)total+=s.shares[i];if(!total)return handoff_pick_enemy(gHandoffState.difficulty,0,rng_next(&s.rng));
 r=rng_range(&s.rng,total);for(i=0;i<s.cast_count;i++){if(r<s.shares[i])return s.cast[i];r-=s.shares[i];}return s.cast[0];
}
static bool8 spawn_one(int forced){
 int attempt,chosen=forced;
 for(attempt=0;attempt<48;attempt++){
  int x=3+rng_range(&s.rng,26),y=4+rng_range(&s.rng,15),px=sx(x),py=sy(y);
  if(gPlayer&&ABS(px-PX(gPlayer->x))<56&&ABS(py-PX(gPlayer->y))<48)continue;
  if(room_box_solid(px-8,py-14,px+8,py)||room_type(x,y)!=TT_FLOOR)continue;
  if(forced<0){
   const LegacyEnemyDef* def;int budget=10+MIN(30,gHandoffState.wave[s.site]);
   chosen=s.cast_count&&attempt<32?wave_pick():handoff_pick_enemy(gHandoffState.difficulty,0,rng_next(&s.rng));def=legacy_enemy_def(chosen);
   if(def&&def->cost>budget/MAX(1,enemies_alive()+1))continue;
  }
  if(!legacy_enemy_can_spawn(chosen))continue;
  if(enemy_spawn(chosen,px,py)){fx_spawn(FX_PUFF,px,py-8);return TRUE;}
 }
 return FALSE;
}
static int chamber_boss_type(void){
 static const u8 bosses[]={LE_GIANT_CHUCHU_GREEN,LE_GIANT_CHUCHU_ELECTRIC,LE_BIG_OCTOROK};
 int first=hash32(s.seed,s.site)%3;
 for(int i=0;i<3;i++){int type=bosses[(first+i)%3];if(legacy_enemy_can_spawn(type))return type;}
 return bosses[first];
}
static void refill(int target){int i;for(i=enemies_alive();i<target&&i<7;i++)if(!spawn_one(-1))break;}
static void wave_begin(void){
 int wave=gHandoffState.wave[s.site];
 if(!wave)gHandoffState.wave[s.site]=1;
 cast_wave();
 gHandoffState.remaining[s.site]=MAX(1,(3+MIN(9,wave/2)+gHandoffState.difficulty/3)*sShapes[s.theme].percent/100);
 s.wave_target=CLAMP(gHandoffState.remaining[s.site],1,7);
 refill(s.wave_target);
}
static void quest_fail(void){
 HandoffQuest* q=&gHandoffState.quest;
 if(q->state!=2)return;
 if(q->kind==HQ_CARRY&&q->cargo_held){q->cargo_held=0;gPl.carry=CARRY_NONE;}
 q->state=4;
 if(q->stake){int cost=q->stake==1?50:q->stake==2?100:200;gPl.gilt-=MIN(gPl.gilt,cost);}
 if(q->stake>=2&&gPl.hp>8)gPl.hp=MAX(1,gPl.hp/2);
 if(q->stake>=3){
  /* Only the original food blessings can be staked. A player without a
     blessing has already paid the full health and gilt penalty. */
  for(int i=0;i<=HF_CHEAP_SHOP;i++)if(sFoodItems[i]&&FOOD(i)){
   gHandoffState.food_mask&=~(1u<<i);
   break;
  }
 }
 say("The contract is lost. Its announced stake has been paid. You can retry or leave.");
}
static void quest_win(void){
 HandoffQuest* q=&gHandoffState.quest;
 if(q->state==3)return;
 q->state=3;gHandoffState.score+=20+5*q->difficulty;refresh_rank();
 handoff_notify(HN_QUEST,gGame.area,gGame.cell,0);finish();
}

static void quest_guidance(const HandoffQuest* q,bool8 repeat){
 char message[320];
 char* p=cat(message,repeat?"":"Quest accepted. ");
 switch(q->kind){
  case HQ_POT:
   p=cat(p,q->origin_area==AREA_HANDOFF?"Break the marked pots with your sword to find the prize.":"Search the marked pots. Press A beside one or break it with your sword.");
   break;
  case HQ_HUNT:
   p=cat(p,"Defeat ");p=num(p,MAX(0,(int)q->quota-q->count));
   p=cat(p,repeat?" more foes in ":" foes in ");p=num(p,(q->timer+59)/60);
   p=cat(p," seconds. Stay in this clearing.");
   break;
  case HQ_SCAV:
   if(q->mode==2)p=cat(p,"Equip the Mole Mitts. Hold their button at the soil marked by the gold glint.");
   else if(q->mode==1)p=cat(p,"Cut the brush marked by the glint with your sword.");
   else p=cat(p,"Follow the moving glint and touch it before time runs out.");
   break;
  case HQ_STEALTH:
   p=cat(p,"Reach the gold seal. Keep your feet off the red crosses. Hide behind a wall or wait for the watchers to turn.");
   break;
  case HQ_CARRY:
   p=cat(p,"Press A to lift the pot. Clear both ambushes, then press A at the receiver. Press R to throw the pot onto dry ground and free your hands.");
   break;
  case HQ_COURIER:{
   bool8 forest=q->target_area==AREA_FOREST;
   if(forest){
    p=cat(p,"Take the Drain's left ladder. Find the messenger at the Forest entrance (");
    p=num(p,cell_x(q->target_cell)+1);p=cat(p,",");p=num(p,cell_y(q->target_cell)+1);p=cat(p,").");
   }else{
    p=cat(p,"Take the Drain's right ladder. Find the messenger at the Cream entrance in ");
    *p++='A'+q->target_cell%CC_WIDTH;*p=0;p=num(p,q->target_cell/CC_WIDTH+1);p=cat(p,".");
   }
   p=cat(p," Press A to deliver the parcel.");
   break;}
  case HQ_BLOCKS:
   if(handoff_puzzle(gHandoffPuzzleIndex)->kind)
    p=cat(p,"Face a block and press A to push. Striped blocks slide along their stripes. Reach the gold square. Select resets the board.");
   else p=cat(p,"Face a block and press A to push it onto the matching square. Select resets the board.");
   break;
  default:return;
 }
 if(!repeat){
  p=cat(p,"|Failure costs ");
  p=cat(p,q->stake==0?"nothing":q->stake==1?"up to 50 gilt":q->stake==2?"up to 100 gilt and half health":"up to 200 gilt, half health and one blessing if you have one");
  cat(p,".");
 }
 say(message);
}

static void quest_start(int kind){
 HandoffQuest* q=&gHandoffState.quest;
 clear_bytes(q,sizeof(*q));q->kind=kind;q->state=1;q->difficulty=gHandoffState.difficulty;
 q->stake=q->difficulty<4?0:q->difficulty<8?1:q->difficulty<12?2:3;
 q->origin_area=AREA_HANDOFF;q->origin_cell=s.site;q->quota=kind==HQ_HUNT?7+rng_range(&s.rng,7):kind==HQ_POT?6:1;
 q->timer=kind==HQ_HUNT?1800:kind==HQ_STEALTH?2400:kind==HQ_SCAV?2700:0;
 q->target_area=AREA_FOREST;q->target_cell=gWorld.entry;
 q->cargo_x=sx(8);q->cargo_y=sy(17);q->receiver_x=sx(24);q->receiver_y=sy(5);q->cargo_ground=1;
 q->mode=rng_range(&s.rng,3);
 if(kind==HQ_SCAV&&q->mode==2&&!legacy_item_owned(LI_MOLE_MITTS))q->mode=1;
 if(kind==HQ_SCAV&&q->mode){
  Spot found,origin={23,8},start={16,20};
  if(q->mode==1)room_change(23,8,MT_CAVE_FLOOR_LIFT);
  else {room_change(23,8,MT_LH_DIG);legacy_surface_set(23,8,LS_DIG);}
  if(world_hidden_find(q->mode==1?WH_CUT:WH_DIG,origin,start,8,&found)){
   q->cargo_x=sx(found.x);q->cargo_y=sy(found.y);
  }else q->mode=0;
 }
 quest_guidance(q,FALSE);
 if(kind==HQ_HUNT)refill(4);
 if(kind==HQ_COURIER)q->cargo_held=1;
}
/* The themed selection desk is a real transaction UI. It shares the approved
   menu frame/palette; no new global screen state or enlarged HUD is required. */
/* Keep the surviving menu IDs stable for saves and native inspection. */
enum { HM_NONE,HM_INN=2,HM_SHOP,HM_FUSE,HM_TROPHY,HM_HINT,HM_CHALLENGE,HM_CONTRACT,HM_DIFFICULTY,HM_RUN_OPTIONS };
static struct{u16 display,bg3,blend,alpha,brightness; s16 x,y;u8 active,cursor,top,repeat,old_anim;} m __attribute__((section(".ewram_bss.handoff_menu")));
static int menu_count(void){return m.active==HM_INN?3:m.active==HM_SHOP?6:m.active==HM_FUSE?5:m.active==HM_TROPHY?3:m.active==HM_CHALLENGE?HS_COUNT+2:m.active==HM_CONTRACT?3:m.active==HM_DIFFICULTY?13:m.active==HM_RUN_OPTIONS?3:1;}
static const char* menu_title(void){
 return m.active==HM_INN?"The Three Beds":m.active==HM_SHOP?"Peddler Exchange":m.active==HM_FUSE?"Card & Seal Broker":m.active==HM_TROPHY?"Trophy & Entitlements":m.active==HM_HINT?"A Quiet Hint":m.active==HM_CHALLENGE?"Optional Challenges":m.active==HM_DIFFICULTY?"Difficulty 0 to 12":m.active==HM_RUN_OPTIONS?"Run Options":"Four-step Contract";
}
static void menu_close(void){
 gAnimTiles=m.old_anim;bg0_clear();gBg3Dirty=0;REG_BG3CNT=m.bg3;gBgScroll[3][0]=m.x;gBgScroll[3][1]=m.y;
 room_render();video_show(m.display);REG_BLDCNT=m.blend;REG_BLDALPHA=m.alpha;REG_BLDY=m.brightness;m.active=0;gKeysDown=0;
}
static bool8 decode_site(int site,RegionalContentPlan* out){
 int region,cell;
 for(region=0;region<2;region++)for(cell=0;cell<(region?CC_ROOMS:CELLS);cell++){
  RegionalContentPlan p;if(!regional_content_get(region?AREA_CREAM:AREA_FOREST,cell,&p))continue;
  if(p.field_site==site||p.interior_site==site){if(out)*out=p;return TRUE;}
 }
 return FALSE;
}
bool8 handoff_chain_target_valid(int site){return site>=RC_FIELD_BASE&&site<128&&decode_site(site,NULL);}
static bool8 event_completable(int kind){
 if(kind==HS_TORCHES)return legacy_item_owned(LI_LANTERN_OFF)||legacy_item_owned(LI_FIRE_ROD);
 if(kind==HS_CLEANUP)return legacy_item_owned(LI_LANTERN_OFF)||legacy_item_owned(LI_FIRE_ROD)||legacy_item_owned(LI_GUST_JAR);
 if(kind==HS_NPC)return gPl.gilt>=10;
 if(kind==HS_MEMORY_INPUT)return gHandoffState.memory_known!=0;
 if(kind==HS_GOLD_GATE)return (gHandoffState.gold_owned&15)==15;
 if(kind==HS_BOSS)return TRUE; /* all three original boss adaptations have ordinary-weapon fallbacks */
 return kind!=HS_MEMORY_SHOW&&kind!=HS_WAVES&&kind!=HS_ARENA;
}
static bool8 regional_trials_ready(void){
 if((gCreamProgress.rewards&7)==7)return TRUE;
 for(int i=0;i<3;i++){int cell=gWorld.key_cell[i];if(cell>=CELLS||!(gWorld.cells[cell].flags&CF_ITEM_TAKEN)||!(gWorld.myst_flags[cell]&MF_WON))return FALSE;}
 return TRUE;
}
static void contract_next(void){
 int step=gHandoffState.contract_step,region,cell,chosen=255,count=0,kind=HC_EVENT;
 u32 reachable[2],roll=hash32(gGame.seed,0xC4A100u+step);
 gHandoffState.contract_state=1;
 if(step==3&&!regional_trials_ready()){gHandoffState.contract_state=0;gHandoffState.contract_kind=HC_BOSS;gHandoffState.contract_target=0;return;}
 if(step>=4){gHandoffState.contract_kind=HC_ITEM;gHandoffState.contract_item=LI_EARTH_ELEMENT;materialize_goal();return;}
 /* Each next objective is dealt against live traversal facts. The item step
    is a guaranteed cache in a reachable field, never a lucky reward draw. */
 if(step==2)kind=HC_ITEM;
 else if(step==3)kind=HC_BOSS;
 else if(step==1)kind=(roll&1)?HC_QUEST:HC_WAVE;
 /* One traversal snapshot serves the entire deal. Re-solving both region
    graphs for each candidate stalled the ARM7 for dozens of video frames. */
 regional_content_reach_masks(reachable);
 for(int pass=0;pass<3&&chosen==255;pass++){
  for(region=0;region<2;region++)for(cell=0;cell<(region?CC_ROOMS:CELLS);cell++){
   RegionalContentPlan p;int site=255;
   if(!(reachable[region]&(1u<<cell))||!regional_content_get(region?AREA_CREAM:AREA_FOREST,cell,&p))continue;
   if(kind==HC_ITEM){RegionalContentDiscovery d;regional_content_marks(p.area,p.cell,&d);if(p.interior_site!=RC_NONE&&p.fusion_color==RC_NONE&&d.cache.x&&d.cache.y)site=p.field_site;}
   else if(kind==HC_QUEST){HandoffQuest*q=&gHandoffState.quest;if(p.quest_kind&&(q->state==1||q->state==2)&&q->origin_area==p.area&&q->origin_cell==p.cell&&!HBIT(gHandoffState.completed,p.field_site))site=p.field_site;}
   else if(kind==HC_WAVE){if(p.has_wave)site=p.field_site;}
   else if(p.interior_site!=RC_NONE&&regional_content_door_open(p.area,p.cell)&&event_completable(p.event_kind)&&(p.event_kind!=HS_OBJECT_COURSE||handoff_objects_can_solve(p.mechanism_variant))&&(!HBIT(gHandoffState.completed,p.interior_site)||(kind==HC_BOSS&&pass>0))){
    if(kind==HC_BOSS?(p.event_kind==HS_BOSS||(p.event_kind==HS_MINIBOSS&&(p.stage>=2||pass==2))):p.event_kind!=HS_BOSS)site=p.interior_site;
   }
   if(site!=255&&hash32(roll,site)%(++count)==0)chosen=site;
  }
  /* A depleted event pool or unavailable side quest becomes the next regional
     wave; a fresh physical item cache is the final bounded fallback. */
  if(chosen==255){if(step<3)kind=pass?HC_ITEM:HC_WAVE;count=0;}
 }
 if(chosen==255){gHandoffState.contract_state=0;gHandoffState.contract_kind=step==3?HC_BOSS:kind;gHandoffState.contract_target=0;return;}
 if(step==3&&HBIT(gHandoffState.completed,chosen)){
  gHandoffState.completed[chosen>>3]&=~(1u<<(chosen&7));gHandoffState.won[chosen>>3]&=~(1u<<(chosen&7));
 }
 gHandoffState.contract_kind=kind;gHandoffState.contract_target=chosen;
 if(kind==HC_ITEM)gHandoffState.contract_item=reward_pick(LCAT_KEY,1,hash32(roll,17));
}
static bool8 entitlement_would_strand_cream(void){
 HandoffQuest*q=&gHandoffState.quest;RegionalContentPlan p;
 if(gHandoffState.entitlement_mode||gHandoffState.score>=500||gHandoffState.wins)return FALSE;
 if((q->state==1||q->state==2)&&(q->origin_area==AREA_CREAM||(q->kind==HQ_COURIER&&q->target_area==AREA_CREAM)))return TRUE;
 return gHandoffState.contract_state==1&&decode_site(gHandoffState.contract_target,&p)&&p.area==AREA_CREAM;
}
/* The old key pool included a second return tool. Keep the promised room
   and step and replace just the withdrawn prize, without consuming RNG.
   Gold puzzle pieces and Fleet live outside the legacy item ID space. */
static bool8 withdrawn_reward(int item){
 return item>LI_NONE&&item<HANDOFF_GOLD_FLOW&&
        (!legacy_item_active(item)||item==LI_MAP||item==LI_COMPASS);
}
static void restore_rewards(void){
 /* Earlier runs may have active curses or the Lucky Shells blessing.
    Discard those effects while retaining all current buffs and Fleet. */
 for(int i=0;i<ARRAY_COUNT(sFoodItems);i++)if(!sFoodItems[i])gHandoffState.food_mask&=~(1u<<i);
 if(withdrawn_reward(gHandoffState.inn_reward))gHandoffState.inn_reward=LI_RUPEE50;
 for(int i=0;i<ARRAY_COUNT(gHandoffState.stock);i++)if(withdrawn_reward(gHandoffState.stock[i])){
  static const u8 supplies[]={LI_HEART_PIECE,LI_BOMBS5,LI_ARROWS10};
  gHandoffState.stock[i]=i<3?supplies[i]:reward_pick(LCAT_REWARD|LCAT_WEAPON|LCAT_SKILL|LCAT_STAT,i<5?1:2,hash32(gGame.seed,i));
 }
 if(gHandoffState.contract_state==1&&gHandoffState.contract_kind==HC_ITEM&&withdrawn_reward(gHandoffState.contract_item)){
  u32 roll=hash32(gGame.seed,0xC4A100u+gHandoffState.contract_step);
  gHandoffState.contract_item=gHandoffState.contract_step==4?LI_EARTH_ELEMENT:reward_pick(LCAT_KEY,1,hash32(roll,17));
 }
}
void handoff_resume_regional(bool8 legacy){
 restore_rewards();
 if(legacy){gHandoffState.contract_step=0;gHandoffState.contract_state=0;gHandoffState.contract_target=0;if(gHandoffState.quest.origin_area==AREA_HANDOFF)clear_bytes(&gHandoffState.quest,sizeof(gHandoffState.quest));}
 if(gHandoffState.contract_state==2)return;
 if(!gHandoffState.contract_state||!handoff_chain_target_valid(gHandoffState.contract_target))contract_next();
}
bool8 handoff_chain_location(int* area,int* cell,int* tx,int* ty){
 RegionalContentPlan p;RegionalContentDiscovery d;int site=gHandoffState.contract_target;
 if(gHandoffState.contract_state!=1||!decode_site(site,&p))return FALSE;
 if(area)*area=p.area;
 if(cell)*cell=p.cell;
 regional_content_marks(p.area,p.cell,&d);
 Spot point=site==p.interior_site?d.door:gHandoffState.contract_kind==HC_ITEM?d.cache:d.npc;
 if(tx)*tx=point.x&&point.y?point.x:-1;
 if(ty)*ty=point.x&&point.y?point.y:-1;
 return TRUE;
}
void handoff_chain_text(char* out,int capacity){
 char text[160],*p=text;int area,cell;const char* action;
 if(capacity<1)return;
 if(gHandoffState.contract_step==3&&gHandoffState.contract_state==0){const char*message=regional_trials_ready()?"Final seal: explore the regions to reach a guardian's chamber.":"Final seal awaits three earned Forest or Cream trials. Finish their tasks and claim their tools.";for(int i=0;i<capacity-1;i++){out[i]=message[i];if(!message[i])return;}out[capacity-1]=0;return;}
 if(gHandoffState.contract_state==1&&gHandoffState.contract_step==4){const char*message="Final seal: collect the Earth Element at the marked reward.";for(int i=0;i<capacity-1;i++){out[i]=message[i];if(!message[i])return;}out[capacity-1]=0;return;}
 if(!handoff_chain_location(&area,&cell,NULL,NULL)){p=cat(p,gHandoffState.contract_state==2?"Four regional seals complete.":"Explore a region to discover the next seal.");}
 else{
  action=gHandoffState.contract_kind==HC_EVENT?"Solve the marked chamber":gHandoffState.contract_kind==HC_WAVE?"Clear the next field wave":gHandoffState.contract_kind==HC_BOSS?"Defeat the chamber guardian":gHandoffState.contract_kind==HC_QUEST?"Complete the local quest":"Open the marked gift cache";
  p=cat(p,"Seal ");p=num(p,gHandoffState.contract_step+1);p=cat(p,"/4: ");p=cat(p,action);p=cat(p," in ");p=cat(p,area==AREA_FOREST?"Forest ":"Cream ");p=num(p,cell%(area==AREA_FOREST?MAZE_W:CC_WIDTH)+1);p=cat(p,",");p=num(p,cell/(area==AREA_FOREST?MAZE_W:CC_WIDTH)+1);cat(p,".");
 }
 for(int i=0;i<capacity-1;i++){out[i]=text[i];if(!text[i])return;}out[capacity-1]=0;
}
static void regional_hint(char* out,int capacity){
 char text[240],*p=text;int missing=-1;
 for(int i=0;i<3;i++){int c=gWorld.key_cell[i];if(c<CELLS&&(!(gWorld.cells[c].flags&CF_ITEM_TAKEN)||!(gWorld.myst_flags[c]&MF_WON))){missing=i;break;}}
 if(missing>=0){int c=gWorld.key_cell[missing];p=cat(p,"A trial in Forest ");p=num(p,cell_x(c)+1);p=cat(p,",");p=num(p,cell_y(c)+1);p=cat(p,missing==0?" holds the seeds for cracked stone.":missing==1?" holds the flame for silk and brush.":" holds the cape for the broken path.");cat(p," Its chamber must be won and its gift claimed.");}
 else if((gCreamProgress.rewards&7)!=7){
  int i=0;while(i<CREAM_TRIAL_COUNT&&(gCreamProgress.rewards&(1<<i)))i++;
  int node=gCreamWorld.reward_node[i],cell=cream_cell(node);
  p=cat(p,cream_trial_name(i));p=cat(p," waits at Cream ");
  *p++='A'+cell%CC_WIDTH;*p=0;p=num(p,cell/CC_WIDTH+1);
  p=cat(p,cream_terrace(node)==CC_UPPER?" on the upper shelf.":" on the lower shelf.");
  cat(p," Complete its task and open the chest for the ascent tool.");
 }
 else{handoff_chain_text(text,sizeof(text));}
 for(int i=0;i<capacity-1;i++){out[i]=text[i];if(!text[i])return;}if(capacity>0)out[capacity-1]=0;
}
static void menu_row(int index,char* out){
 char* p=out;out[0]=0;
 switch(m.active){
 case HM_INN:p=cat(p,index==0?"Plain bed / 50 gilt":index==1?"Soft bed + common / 200 gilt":"Canopy bed + uncommon / 500 gilt");break;
 case HM_SHOP:{int cost=gHandoffState.prices[index]+(index==0?25*gHandoffState.heart_purchases:0);p=cat(p,gHandoffState.shop_bought&(1<<index)?"SOLD":item_name(gHandoffState.stock[index]));p=cat(p," / ");p=num(p,handoff_shop_price(MIN(999,cost)));break;}
 case HM_FUSE:{static const char*const names[]={"Locate Moss Archivist","Locate Brook Locksmith","Locate Rind Collector","Locate Flow gold seal","Locate three gold statues"};p=cat(p,names[index]);break;}
 case HM_TROPHY:p=cat(p,index==0?"View rank and record":index==1?"Toggle optional entitlement challenge":"Choose run difficulty");break;
 case HM_RUN_OPTIONS:
  if(index==0)p=cat(p,gHandoffState.entitlement_mode?"Optional challenge mode / On":"Optional challenge mode / Off");
  else if(index==1){p=cat(p,"Run difficulty / ");p=num(p,gHandoffState.difficulty);}
  else p=cat(p,"Save expedition");
  break;
 case HM_CHALLENGE:p=cat(p,index+1<HS_COUNT?sSiteNames[index+1]:index==HS_COUNT-1?"Moving Crossing Workshop":index==HS_COUNT?"Secrets & Weather Workshop":"Tool Targets Workshop");break;
 case HM_DIFFICULTY:p=cat(p,"Difficulty ");p=num(p,index);p=cat(p,index==gHandoffState.difficulty?" / current":"");break;
 case HM_CONTRACT:p=cat(p,index==0?"Inspect current regional seal":index==1?"Read route directions":"Set aside regional seals");break;
 default:p=cat(p,"Follow the small gilt lanterns.");break;
 }
 (void)p;
}
static const char* menu_note(void){
 if(m.active==HM_INN)return m.cursor==0?"Restore 25% max health; at least one heart.":m.cursor==1?"Restore 50%; at least two hearts. Common chest.":"Restore all health. Uncommon chest; never rare.";
 if(m.active==HM_SHOP){const LegacyItemDef*d=legacy_item_def(gHandoffState.stock[m.cursor]);return d?d->description:"A practical supply.";}
 if(m.active==HM_FUSE)return "Find a trader and press Select when a card floats above their head.";
 if(m.active==HM_CHALLENGE)return "Optional annex rooms preserve every existing Forest trial. Exit south whenever safe.";
 if(m.active==HM_HINT)return "Paths tell one story. Lanterns can tell another. A keyhole, cracked rock, web or gap each asks for its tool.";
 if(m.active==HM_CONTRACT)return "Four adaptive steps: event, waves/quest, key item, boss. Current regions and boss wins are unchanged.";
 if(m.active==HM_RUN_OPTIONS && m.cursor==2)return "Keep your gear and route. Continue wakes Bloom in the Drain.";
 if(m.active==HM_RUN_OPTIONS)return m.cursor==0?"Earn access to harder difficulties through wins and score.":"Set regional wave odds and stakes for future quests.";
 if(m.active==HM_DIFFICULTY)return "Higher difficulty changes regional wave odds and announced quest stakes. Zero is a gentle first run.";
 return "Ranks unlock optional challenge access, never remove tools or access from the existing game.";
}
static void menu_paint(void){
 Canvas c;int row;char label[80],status[48];char*p;
 const int list_height=8,note_top=15,note_width=26;
 bg0_clear();bg0_pool_reset_full();ui_backdrop_clear();ui_frame(gBg3,UI_BG3,0,0,30,20,FR_PANEL);
 bg0_canvas(&c,2,1,18,2);vwf_text(&c,2,3,menu_title(),UI_INK_HIGH);vwf_flush(&c,FALSE);
 ui_frame(gBg3,UI_BG3,2,4,26,list_height+2,FR_PANEL);bg0_canvas(&c,4,5,23,list_height);
 for(row=0;row<4&&m.top+row<menu_count();row++){
  int index=m.top+row;menu_row(index,label);
  bool8 selected=index==m.cursor;
  ui_frame(gBg3,UI_BG3,3,5+row*2,24,2,selected?FR_SROW:FR_ROW);
  if(selected)vwf_text(&c,0,row*16+3,">",UI_INK_PALE);
  vwf_text(&c,8,row*16+3,label,selected?UI_INK_HIGH:UI_INK_CREAM);
 }
 vwf_flush(&c,FALSE);bg0_canvas(&c,2,note_top,note_width,19-note_top);
 vwf_block(&c,0,0,note_width*8,10,menu_note(),UI_INK_CREAM,2);
 p=cat(status,"A Choose  B Back");
 if(m.active!=HM_RUN_OPTIONS&&m.active!=HM_DIFFICULTY){p=cat(p,"    Gilt ");num(p,gPl.gilt);}
 vwf_text(&c,0,143-note_top*8,status,UI_INK_GOLD);vwf_flush(&c,FALSE);gBg3Dirty=1;
}
static void menu_open(int kind){
 if(m.active)return;
 m.display=REG_DISPCNT;m.bg3=REG_BG3CNT;m.x=gBgScroll[3][0];m.y=gBgScroll[3][1];m.blend=REG_BLDCNT;m.alpha=REG_BLDALPHA;m.brightness=REG_BLDY;m.old_anim=gAnimTiles;
 m.active=kind;m.cursor=m.top=0;m.repeat=16;gAnimTiles=0;
 REG_BG3CNT=BGCNT_PRIO(3)|BGCNT_CHARBASE(3)|BGCNT_SCREENBASE(22)|BGCNT_SIZE_32x32;gBgScroll[3][0]=gBgScroll[3][1]=0;REG_BLDCNT=REG_BLDY=0;
 ui_backdrop_open();video_show(DCNT_MODE0|DCNT_BG0|DCNT_BG3|DCNT_OBJ|DCNT_OBJ_1D);menu_paint();gKeysDown=0;sfx_play(SFX_MENU);
}
bool8 handoff_open_run_options(void){
 if(gGame.area!=AREA_SEWER||m.active||textbox_active())return FALSE;
 menu_open(HM_RUN_OPTIONS);return TRUE;
}
bool8 handoff_claim_inn_reward(void){
 int item=gHandoffState.inn_reward;if(!item)return FALSE;
 gHandoffState.inn_reward=0;award(item);sfx_play(SFX_CHEST);return TRUE;
}
bool8 handoff_menu_active(void){return m.active!=0;}
/* A seal owns one half of the gate. The last one reveals a normal
   claimable chest, including when the statues were fitted first. */
static void fuse_gold(bool8 flow){
 int mask=flow?1:14, left=flow?11:16;
 if((gHandoffState.gold_fused&mask)==mask){
  say(finished()?(s.prize?"The chest awaits between the stands.":"The chest is empty."):"This seal is already fitted.");
  return;
 }
 if((gHandoffState.gold_owned&mask)!=mask){
  say(flow?"The Flow seal needs its gold half.":"Bring the left, middle and right statue halves.");
  return;
 }
 gHandoffState.gold_fused|=mask;
 for(int i=left;i<left+5;i++)room_change(i,8,MT_CAVE_FLOOR0);
 if((gHandoffState.gold_fused&15)==15){
  finish();
  say("All four seals shine. Press A at the chest between the stands.");
 }else{
  sfx_play(SFX_SECRET);
  say(flow?"The Flow seal opens. Fit the three statues on the right.":"Three statues awaken. Fit the Flow seal on the left.");
 }
}
static void fusion_hint(int index){
 static char message[180] EWRAM_BSS;
 RegionalContentPlan p;char*out=message;bool8 found;
 if(index<3)found=regional_content_fusion(index,&p);
 else found=regional_content_find(HS_GOLD_GATE,-1,FALSE,&p);
 if(!found){say("No one sent word from that part of the region yet. Explore and return.");return;}
 if(index<3){out=cat(out,card_traders_name(CARD_TRADER_GREEN+index));out=cat(out," waits in ");}
 else out=cat(out,index==3?"Bring the Flow gold half to the sealed chamber in ":"Bring left, middle and right gold halves to the statues in ");
 out=cat(out,p.area==AREA_FOREST?"Forest ":"Cream ");out=num(out,p.cell%(p.area==AREA_FOREST?MAZE_W:CC_WIDTH)+1);out=cat(out,",");out=num(out,p.cell/(p.area==AREA_FOREST?MAZE_W:CC_WIDTH)+1);out=cat(out,".");
 if(index<3){out=cat(out," Requests ");out=cat(out,gTradingCards[card_traders_request(CARD_TRADER_GREEN+index)].name);cat(out,".");}
 say(message);
}
static void toggle_entitlement_mode(void){
 if(entitlement_would_strand_cream()){
  say("Finish your current Cream quest or seal before enabling this restriction. Its accepted task stays available.");
  return;
 }
 gHandoffState.entitlement_mode^=1;
 gHandoffState.difficulty=MIN(gHandoffState.difficulty,handoff_difficulty_cap());
 save_write();
 say(gHandoffState.entitlement_mode?"Optional entitlement challenges enabled. Existing world features remain available.":"Optional entitlement challenges disabled.");
}
void handoff_menu_update(void){
 u16 move=gKeysDown&(KEY_UP|KEY_DOWN);bool8 dirty=FALSE;
 if(!m.active)return;
 oam_clear();
 if(gKeysDown&(KEY_B|KEY_START)){
  int mode=m.active;
  bool8 back=(gKeysDown&KEY_B)!=0;
  menu_close();
  if(back&&mode==HM_RUN_OPTIONS)arcade_open();
  else if(back&&mode==HM_DIFFICULTY&&gGame.area==AREA_SEWER)handoff_open_run_options();
  return;
 }
 if(!move&&(gKeysHeld&(KEY_UP|KEY_DOWN))){if(m.repeat)m.repeat--;else{move=gKeysHeld;m.repeat=5;}}else m.repeat=16;
 if(move){int old=m.cursor;m.cursor=CLAMP((int)m.cursor+((move&KEY_UP)?-1:1),0,menu_count()-1);if(m.cursor<m.top)m.top=m.cursor;if(m.cursor>=m.top+4)m.top=m.cursor-3;dirty=old!=m.cursor;}
 if(gKeysDown&KEY_A){int mode=m.active,choice=m.cursor;menu_close();
  switch(mode){
  case HM_INN:{int price=handoff_shop_price(choice==0?50:choice==1?200:500);if(gPl.gilt<price){say("Not enough gilt for that bed.");return;}
   if(gHandoffState.inn_reward){say("Collect the chest beside your bed before buying another stay.");return;}
   gPl.gilt-=price;s.sleep_timer=150;s.sleep_choice=choice;gPlayer->state=PS_FROZEN;gPl.input_lock=1;fade_start(16,1);sfx_play(SFX_MENU);return;}
  case HM_SHOP:{int raw=MIN(999,gHandoffState.prices[choice]+(choice==0?25*gHandoffState.heart_purchases:0));int price=handoff_shop_price(raw);
   if(gHandoffState.shop_bought&(1<<choice)){say("That item has sold.");return;}if(gPl.gilt<price){say("Not enough gilt.");return;}
   if(choice>2&&!eligible(gHandoffState.stock[choice])){say("You already own that gift, or need its prerequisite. No gilt taken.");return;}
   gPl.gilt-=price;give(gHandoffState.stock[choice]);if(choice==0)gHandoffState.heart_purchases++;else if(choice>2)gHandoffState.shop_bought|=1<<choice;return;}
  case HM_FUSE:fusion_hint(choice);return;
  case HM_TROPHY:
   if(choice==1)toggle_entitlement_mode();
   else if(choice==2)menu_open(HM_DIFFICULTY);
   else{char msg[130];char*p=cat(msg,"Rank ");p=num(p,gHandoffState.rank);p=cat(p," / score ");p=num(p,gHandoffState.score);p=cat(p," / wins ");p=num(p,gHandoffState.wins);p=cat(p," / deaths ");p=num(p,gHandoffState.deaths);cat(p,". Ranks: 50, 250, 800, 2000 points.");say(msg);}return;
  case HM_RUN_OPTIONS:
   if(choice==0)toggle_entitlement_mode();
   else if(choice==1)menu_open(HM_DIFFICULTY);
   else{
    save_write();
    say(gWorld.cells[gWorld.goal].flags&CF_CLEARED?
        "Expedition saved. The Grail awaits in the Heart's clearing.":
        "Expedition saved. Choose Continue at the title to wake here with your gear.");
   }
   return;
  case HM_DIFFICULTY:
   if(choice>handoff_difficulty_cap()){say("That optional difficulty is beyond this save's entitlement cap. Wins and score raise the cap; ordinary mode offers all twelve steps.");return;}
   gHandoffState.difficulty=choice;save_write();say("Optional challenge difficulty set. Accepted quests keep their announced stakes.");return;
  case HM_CHALLENGE:
   if(!handoff_event_unlocked(choice+1)){say("This optional event is not yet earned in entitlement mode. First win opens the fairy; 500 score opens pots and puzzles; 1500 score opens portal and boss contracts.");return;}
   if((choice+1==HS_TORCHES)&&!legacy_item_owned(LI_LANTERN_OFF)&&!legacy_item_owned(LI_FIRE_ROD)){say("The censers need a lantern or flame rod. Find one, then return.");return;}
   if((choice+1==HS_CLEANUP)&&!legacy_item_owned(LI_LANTERN_OFF)&&!legacy_item_owned(LI_FIRE_ROD)&&!legacy_item_owned(LI_GUST_JAR)){say("Clean-up needs a lantern or Gust Jar. Find either, then return.");return;}
   s.request=choice+1;return;
  case HM_CONTRACT:
   if(choice==2){gHandoffState.contract_state=0;say("The seals are set aside. The Heart and summit routes remain open.");return;}
   if(!gHandoffState.contract_state){if(gHandoffState.contract_step!=3)gHandoffState.contract_step=0;contract_next();}
   {char msg[160];handoff_chain_text(msg,sizeof(msg));say(msg);}return;
  default:{char message[240];regional_hint(message,sizeof(message));say(message);}return;
  }
 }
 if(dirty){menu_paint();sfx_play(SFX_MENU);}
}
/* Small native props have a single vocabulary: dark contour, gold highlight,
   and teal/wine axis marks. The chamber supplies the local floor and wall art. */
enum { HA_DESK,HA_FUSER,HA_GOLD,HA_PORTAL,HA_TOKEN,HA_BLOCK_FREE,HA_BLOCK_H,
 HA_BLOCK_V,HA_GOAL,HA_RESET,HA_WEB,HA_DUST,HA_TORCH_OFF,HA_TORCH_LIT,
 HA_WATCH_N,HA_WATCH_E,HA_WATCH_S,HA_WATCH_W,HA_PARCEL,HA_POT,HA_RECIPIENT,
 HA_GREEN_HALF,HA_GREEN_1,HA_GREEN_2,HA_BLUE_HALF,HA_BLUE_1,HA_BLUE_2,HA_RED_HALF,HA_RED_1,HA_RED_2,HA_LEAF,HA_WARNING,HA_COUNT };
static u16 sFieldTile __attribute__((section(".ewram_bss.handoff_field_tile")));
static bool8 inside_hand(void){return gGame.area==AREA_HANDOFF;}
#include "cream_trials.inc"
static void paint_border(void){
 int x,y;room_clear(32,24,MT_CAVE_FLOOR0);
 for(y=0;y<24;y++)for(x=0;x<32;x++){
  if(x<2||x>29||y<3||y>21)room_set(x,y,y==2?MT_CAVE_FACE:y==22?MT_CAVE_CROWN:MT_CAVE_WALL);
  else if((hash32(s.seed,x+y*32)&31)==0)room_set(x,y,MT_CAVE_FLOOR1);
 }
 room_set(15,22,MT_CAVE_EXIT);room_set(16,22,MT_CAVE_EXIT);
}
static void regional_theme(const RegionalContentPlan* p){
 int style=!p?MY_CAVE:p->area==AREA_FOREST?hash32(gGame.seed,p->cell+0x5448454du)%3:CH_CLOISTER;
 int layout=CH_ALTAR;
 switch(s.kind){
 case HS_FAIRY:layout=CH_POOL;break;
 case HS_POTS:case HS_QUEST_POT:layout=CH_POTS;break;
 case HS_TORCHES:layout=CH_CENSERS;break;
 case HS_GOLD_GATE:layout=CH_SEALS;break;
 case HS_MEMORY_INPUT:case HS_MEMORY_SHOW:case HS_SWITCHES:layout=CH_MEMORY;break;
 case HS_BLOCK_MAZE:case HS_BLOCK_TEMPLATE:case HS_QUEST_BLOCKS:layout=CH_BOARD;break;
 case HS_WAVES:case HS_MINIBOSS:case HS_BOSS:case HS_SURVIVE:case HS_ARENA:layout=CH_ARENA;break;
 case HS_TRAVERSAL:case HS_OBJECT_COURSE:layout=CH_WORKS;break;
 default:break;
 }
 chamber_begin(style,layout,s.seed);
 if(s.kind==HS_OBJECT_COURSE)handoff_objects_decorate();
 if(style==MY_CAVE||style==CH_CLOISTER)return;
 /* Existing native cave/hollow/thicket families carry identical semantic
    members. A regional chamber therefore inherits its woodland material
    without altering any earlier asset or substituting an outdoor room. */
 for(int y=0;y<gRoom.h;y++)for(int x=0;x<gRoom.w;x++){
  int t=room_get(x,y),mapped=t;
  if(t>=MT_CAVE_WALL&&t<=MT_CAVE_FLOOR_CHEST)mapped=t+style*10;
  else if(t>=MT_CAVE_CROWN&&t<=MT_CAVE_SPRING)mapped=t+style*17;
  if(mapped!=t)room_set(x,y,mapped);
 }
}
enum { MEMORY_BOOK_X=15, MEMORY_BOOK_Y=12 };
static const char* chamber_clue(void) {
 switch(s.kind) {
 case HS_ITEM: return "Press A at the relic to collect it.";
 case HS_NPC: return "Press A at the keeper. A piece of heart costs ten gilt.";
 case HS_FAIRY: return "Press A by the spring to restore your hearts.";
 case HS_POTS: return "Find the gold-sealed jar. Face it and press R to lift it. The sealed jar reveals the chest.";
 case HS_SWITCHES:
  if(s.theme==1)return "Each plate flips its own light and the next light. Light all four.";
  if(s.theme==2)return "Step on the plates left to right before the lights fade. A wrong step resets the row.";
  return "Step on all four plates. The raised plates stay down after you touch them.";
 case HS_MEMORY_SHOW: return "Walk north to the book by the plates. Stay there for all four flashes. Press A by that book to replay.|Step on the plates in the same order in Recall.";
 case HS_MEMORY_INPUT: return gHandoffState.memory_known
    ? "Follow the flashes you saw in Learn. To repeat a plate, step off and back on. A wrong step resets the row."
    : "Find the Learn chamber and watch its four plates before you try this one.";
 case HS_BLOCK_TEMPLATE: return "Face a block and press A to push. Match all three marked squares. Select resets the board.";
 case HS_BLOCK_MAZE: return "Face a block and press A to push. Reach the goal mark. Select resets the board.";
 case HS_TORCHES: return finished()&&!s.prize?"All three burn. You already claimed the chest.":
   "Go north to the three hollow sparks. One is in the center. Look west and east for the others.|Use the Grail Lamp up close or aim the Fire Rod. Light all three to reveal the chest.";
 case HS_CLEANUP:
  if(s.theme==1)return "Use the Gust Jar to draw away the dust from each marked pile.";
  return s.quota>6 ? "Use the Grail Lamp or Fire Rod on silk, then use the Gust Jar to clear the dust."
                   : "Use the Grail Lamp or Fire Rod to burn every sheet of silk.";
 case HS_WAVES: return "Defeat all three enemy waves to earn the chest. The south stairs are open if you need to retreat.";
 case HS_SURVIVE: return "Stay alive until the siege ends. Roll past attackers and keep moving. The south stairs allow retreat.";
 case HS_MINIBOSS: return "Draw the guard's swing, step aside, and strike its back during recovery.";
 case HS_BOSS: return "Watch the guardian's attacks and strike its exposed face as it recovers.";
 case HS_GOLD_GATE: return "Bring four gold seals. Press A at each brass seal stand to fit them. Claim the chest between them when all four shine.";
 default: return NULL;
 }
}

void handoff_build(int site,int kind,u32 seed){
 int i;RegionalContentPlan rp;bool8 regional=decode_site(site,&rp)&&site==rp.interior_site;
 clear_bytes(&r,sizeof(r));
 if(regional)kind=rp.event_kind;
 if(gHandoffState.quest.state==2&&gHandoffState.quest.origin_area==AREA_HANDOFF&&gHandoffState.quest.kind!=HQ_COURIER&&gHandoffState.quest.origin_cell!=site)quest_fail();
 handoff_objects_reset();handoff_mobility_reset();
 if(site>=HANDOFF_CONTRACT_BASE&&site<HANDOFF_CONTRACT_BASE+4)kind=gHandoffState.contract_state==1?gHandoffState.contract_target:HS_ITEM;
 if(site>=HANDOFF_OBJECT_SITE1&&site<=HANDOFF_OBJECT_SITE3){kind=HS_OBJECT_COURSE;seed=(seed&~0x300u)|((site-HANDOFF_OBJECT_SITE1+1)<<8);}
 else if(kind==HS_OBJECT_COURSE)seed&=~0x300u;
 s.board_x=7;s.board_y=8;s.site=CLAMP(site,0,255);s.kind=CLAMP(kind,0,HS_COUNT-1);s.seed=seed;s.clock=0;s.phase=0;s.count=0;s.quota=0;s.timer=0;s.plate=255;s.last_plate=255;s.memory_input=0;s.memory_show=255;s.exit=0;s.request=255;s.clean=0;s.switch_mask=0;s.cast_count=0;s.goal_spawned=0;s.prize=HBIT(gHandoffState.won,s.site);s.recipient_x=s.recipient_y=-1;
 rng_seed(&s.rng,hash32(seed,site+kind*257));
 /* Previous builds saved a second, hidden chest under the Stranger.
    Its heart piece was already credited when the player paid. */
 if(s.kind==HS_NPC&&finished()){
  gHandoffState.won[s.site>>3]&=~(1u<<(s.site&7));s.prize=0;
 }
 tiles_load(TS_MYST);paint_border();
 if(cream_trial_index()>=0) {
  chamber_begin(CH_CLOISTER,cream_trial_index()?CH_CREAM_BATTLE:CH_CREAM_PLATES,s.seed);
  cream_trial_build();
  HSET(gHandoffState.visited,s.site);room_build_solid();room_render();
  return;
 }
 if(board_kind()){
  int base=s.kind==HS_BLOCK_MAZE?768:s.kind==HS_QUEST_BLOCKS?(rng_range(&s.rng,2)?768:0):0;
  gHandoffPuzzleIndex=base+rng_range(&s.rng,base?760:768);
  if(!handoff_puzzle_verify(handoff_puzzle(gHandoffPuzzleIndex)))gHandoffPuzzleIndex=base;
  board_paint();
  for(i=0;i<3;i++)gHandoffBoardBlocks[i]=handoff_puzzle(gHandoffPuzzleIndex)->blocks[i];
  gHandoffBoardPlayer=handoff_puzzle(gHandoffPuzzleIndex)->entry;gHandoffPushes=0;gHandoffBoardSolved=finished();
 }
 if(s.kind==HS_POTS||s.kind==HS_QUEST_POT){
  s.count=rng_range(&s.rng,6);
  s.quota=6;for(i=0;i<6;i++){room_set(7+(i%3)*8,7+(i/3)*8,MT_CAVE_FLOOR_LIFT);room_set_overlay(7+(i%3)*8,7+(i/3)*8,i==s.count?MT_MYST_SEALED_POT:MT_MYST_POT);}
 }
 if(s.kind==HS_SWITCHES||s.kind==HS_MEMORY_SHOW||s.kind==HS_MEMORY_INPUT){
  for(i=0;i<4;i++)room_set_overlay(9+i*4,10,MT_MYST_SWITCH);
  s.theme=rng_range(&s.rng,3);
  if(s.kind==HS_MEMORY_SHOW)room_set_overlay(MEMORY_BOOK_X,MEMORY_BOOK_Y,MT_MYST_LECTERN);
 }
 if(s.kind==HS_TORCHES){
  /* Each bit records an ignition. Older completed rooms have no mask. */
  s.quota=3;s.clean=finished()?0:(7&~gHandoffState.remaining[s.site]);
  if(finished()&&!s.prize)room_set_overlay(NODE_X,NODE_Y,MT_MYST_CHEST_OPEN);
 }
 if(s.kind==HS_CLEANUP){bool8 fire=legacy_item_owned(LI_LANTERN_OFF)||legacy_item_owned(LI_FIRE_ROD);s.theme=fire?0:1;s.quota=fire&&legacy_item_owned(LI_GUST_JAR)?12:6;s.clean=(1u<<s.quota)-1;}
 if(s.kind==HS_QUEST_STEALTH){
  /* Authored cover creates safe waiting pockets, never a sealed route. */
  for(i=0;i<3;i++){int x=9+i*6;room_set(x,9,MT_CAVE_WALL);room_set(x,10,MT_CAVE_WALL);room_set(x,13,MT_CAVE_WALL);room_set(x,14,MT_CAVE_WALL);}
 }
 if(s.kind==HS_GOLD_GATE){
  for(i=11;i<=20;i++){
   int mask=i<16?1:14;
   if((gHandoffState.gold_fused&mask)!=mask)room_set(i,8,MT_CAVE_WALL);
  }
  if(finished()&&!s.prize)room_set_overlay(NODE_X,NODE_Y,MT_MYST_CHEST_OPEN);
 }
 if(s.kind==HS_FAIRY)room_set_overlay(NODE_X,NODE_Y,MT_MYST_SPRING);
 if(s.kind==HS_HUB&&gHandoffState.inn_reward)room_set_overlay(12,10,MT_MYST_CHEST);
 if(s.prize)room_set_overlay(NODE_X,NODE_Y,MT_MYST_CHEST);
 if(s.kind==HS_TRAVERSAL){if(regional)handoff_mobility_build_regional(seed,rp.traversal_variant,site);else handoff_mobility_build(seed);}
 if(s.kind==HS_OBJECT_COURSE){if(regional)handoff_objects_build_regional(seed,rp.mechanism_variant);else handoff_objects_build(seed);}
 if(chamber_clue()&&!board_kind())room_set_overlay(16,18,MT_MYST_LECTERN);
 regional_theme(regional?&rp:NULL);
 HSET(gHandoffState.visited,s.site);room_build_solid();room_render();
}
void handoff_start_pos(int* x,int* y){
 *x=sx(16);*y=sy(20);
 if(board_kind()){const HandoffPuzzle*p=handoff_puzzle(gHandoffPuzzleIndex);*x=sx(BOARD_X+p->entry%5);*y=sy(BOARD_Y+p->entry/5);}
}
void handoff_enter(void){
 card_traders_room_reset();
 s.scene_active=1;sFieldTile=0;s.cadence=0;
 if(s.kind==HS_OBJECT_COURSE){s.tile=0;handoff_objects_enter();return;}
 if(s.kind==HS_TRAVERSAL){s.tile=0;return;}
 s.tile=sprite_load_sheet(SHEET_HANDOFF);
 if(FOOD(HF_FLEET))s.invulnerable=MAX(s.invulnerable,120);
 /* Older saves could have both seals fitted without a visible chest. */
 if(s.kind==HS_GOLD_GATE&&(gHandoffState.gold_fused&15)==15&&!finished())finish();
 if(finished()){s.phase=9;materialize_goal();return;}
 if(cream_trial_index()>=0){cream_trial_hint();return;}
 if(board_kind()&&chamber_clue()){say(chamber_clue());return;}
 switch(s.kind){
 case HS_ITEM:case HS_NPC:s.phase=0;break;
 case HS_TORCHES:if(s.clean==7)say(chamber_clue());break;
 case HS_FAIRY:legacy_item_spawn(LI_FAIRY,sx(14),sy(11));legacy_item_spawn(LI_FAIRY,sx(18),sy(11));break;
 case HS_WAVES:case HS_ARENA:case HS_SURVIVE:wave_begin();s.timer=s.kind==HS_SURVIVE?1200:0;break;
 case HS_MINIBOSS:s.phase=spawn_one(LE_DARK_NUT_0)?1:0;break;
 case HS_BOSS:s.phase=spawn_one(chamber_boss_type())?1:0;break;
 case HS_MEMORY_INPUT:
  if(!gHandoffState.memory_known)say("Four plates answer a memory from the paired Learn chamber. Visit it, then return. South remains open.");
  break;
 case HS_QUEST_POT:case HS_QUEST_HUNT:case HS_QUEST_SCAV:case HS_QUEST_STEALTH:case HS_QUEST_CARRY:case HS_QUEST_COURIER:case HS_QUEST_BLOCKS:
  if(gHandoffState.quest.state==2&&gHandoffState.quest.kind==HQ_COURIER&&s.kind==HS_QUEST_COURIER)break;
  quest_start(s.kind-HS_QUEST_POT+HQ_POT);break;
 case HS_PORTAL:
  if(s.site>=RC_INTERIOR_BASE&&s.site<128){wave_begin();s.phase=1;say("Three waves sleep around this arch. Clear them to wake the paired pocket entrance.");}
  else say("The violet arch leads to a sealed pocket. An escape tool is supplied before entry if needed.");
  break;
 case HS_POCKET:
  if(!legacy_item_owned(LI_ROCS_CAPE))give(LI_ROCS_CAPE);
  wave_begin();s.phase=1;break;
 default:break;
 }
}
static bool8 flood_from_hero(int tx,int ty){
 /* Recipient/fuser spawn within a short clear footpath from entry. */
 int px=PX(gPlayer->x),py=PX(gPlayer->y),x=sx(tx),y=sy(ty),i,n=MAX(ABS(x-px),ABS(y-py))/8+1;
 if(room_box_solid(x-6,y-10,x+6,y))return FALSE;
 for(i=0;i<=n;i++)if(room_box_solid(px+(x-px)*i/n-5,py+(y-py)*i/n-9,px+(x-px)*i/n+5,py+(y-py)*i/n))return FALSE;
 return TRUE;
}
void handoff_suspend_region(void){
 card_traders_room_reset();
 clear_bytes(&r,sizeof(r));handoff_objects_reset();handoff_mobility_reset();
 sFieldTile=0;s.recipient_x=s.recipient_y=-1;
}
void handoff_room_enter(int area,int cell){
 card_traders_room_reset();
 handoff_objects_reset();handoff_mobility_reset();clear_bytes(&r,sizeof(r));
 s.scene_active=0;sFieldTile=0;s.recipient_x=s.recipient_y=-1;
 if(FOOD(HF_FLEET))s.invulnerable=MAX(s.invulnerable,120);
 if(!gPlayer)return;
 if(area==AREA_FOREST||area==AREA_CREAM)regional_enter(area,cell);
 else if(area==AREA_SEWER){
  Actor* peddler=actor_find(AK_NPC,NPC_MERCHANT);
  if(peddler)card_traders_place(CARD_TRADER_PEDDLER,PX(peddler->x),PX(peddler->y),PX(peddler->y)-24,0);
 }
}
int handoff_map_mark(int area,int cell){
 RegionalContentPlan p;
 if(!area_tool_owned(area,AREA_TOOL_ASTROLABE)||!regional_content_get(area,cell,&p))return 0;
 if(p.fusion_color!=RC_NONE&&!card_traders_completed(CARD_TRADER_GREEN+p.fusion_color))return 1;
 if(gHandoffState.quest.kind==HQ_COURIER&&gHandoffState.quest.state==2&&gHandoffState.quest.target_area==area&&gHandoffState.quest.target_cell==cell)return 2;
 return 0;
}
static void materialize_goal(void){
 int x,y;u8* spawned;
 if(gGame.state!=GS_PLAY||gHandoffState.contract_state!=1||gHandoffState.contract_step!=4||gHandoffState.contract_item!=LI_EARTH_ELEMENT)return;
 if(gGame.area==AREA_HANDOFF&&s.site==gHandoffState.contract_target){x=sx(NODE_X);y=sy(NODE_Y);spawned=&s.goal_spawned;}
 else if(regional_scene()&&r.plan.field_site==gHandoffState.contract_target){x=sx(gRegionalSpots.cache.x);y=sy(gRegionalSpots.cache.y);spawned=&r.goal_spawned;}
 else return;
 if(!*spawned&&legacy_item_spawn(LI_EARTH_ELEMENT,x,y)){*spawned=1;if(gGame.area==AREA_HANDOFF){s.prize=0;room_change_overlay(NODE_X,NODE_Y,MT_MYST_CHEST_OPEN);}sfx_play(SFX_SECRET);}
}
void handoff_notify(int kind,int area,int cell,int item){
 int match=0,site=255,c=gHandoffState.contract_kind;
 if(kind==HN_QUEST)trading_card_reward(CARD_REWARD_QUEST,area,cell);
 /* Annex quest completion reports both the quest and its enclosing event. */
 else if(kind==HN_WAVE||kind==HN_BOSS||
         (kind==HN_EVENT&&(area!=AREA_HANDOFF||s.kind<HS_QUEST_POT||s.kind>HS_QUEST_BLOCKS)))
  trading_card_reward(CARD_REWARD_EVENT,area,cell);
 if(gHandoffState.contract_state!=1)return;
 if(gHandoffState.contract_step==4){
  if(kind==HN_ITEM&&item==LI_EARTH_ELEMENT){gHandoffState.contract_state=2;gHandoffState.contract_target=0;gHandoffState.score+=200;refresh_rank();give(LI_FOURSWORD);game_win_chain();}
  return;
 }
 if(area==AREA_HANDOFF)site=s.site;
 else{RegionalContentPlan p;if(regional_content_get(area,cell,&p))site=p.field_site;}
 if(c==HC_ITEM)match=kind==HN_ITEM&&item==gHandoffState.contract_item;
 else if(site==gHandoffState.contract_target){
  if(c==HC_EVENT)match=kind==HN_EVENT;
  else if(c==HC_WAVE)match=kind==HN_WAVE;
  else if(c==HC_BOSS)match=kind==HN_BOSS;
  else if(c==HC_QUEST)match=kind==HN_QUEST;
 }
 if(match){
  int step=gHandoffState.contract_step;gHandoffState.contract_step++;sfx_play(SFX_SECRET);
  if(step<3){give(LI_FIRE_ELEMENT+step);contract_next();}
  else{gHandoffState.contract_kind=HC_ITEM;gHandoffState.contract_item=LI_EARTH_ELEMENT;materialize_goal();}
 }
}
void handoff_on_enemy_killed(int type,int px,int py){
 HandoffQuest*q=&gHandoffState.quest;
 if(!inside_hand())regional_enemy_killed(type,px,py);
 if(inside_hand()){
  /* Only combat trials use a remaining-enemy count. Other rooms store
     persistent flags in the same slot (vault caches, doors, censers). */
  if((cream_trial_index()>=0||s.kind==HS_WAVES||s.kind==HS_ARENA||
      s.kind==HS_SURVIVE||s.kind==HS_POCKET||s.kind==HS_PORTAL)&&
     gHandoffState.remaining[s.site])gHandoffState.remaining[s.site]--;
  if(q->state==2&&q->kind==HQ_HUNT&&q->origin_cell==s.site){q->count++;if(q->count>=q->quota)quest_win();}
  if(s.kind==HS_BOSS&&type>=LE_GIANT_CHUCHU_GREEN)finish();
 }
}
void handoff_tile_cleared(int tx,int ty){
 int i;if(!inside_hand())return;
 HandoffQuest*q=&gHandoffState.quest;
 if(q->state==2&&q->kind==HQ_SCAV&&q->mode==1&&q->origin_cell==s.site&&tx==q->cargo_x/16&&ty==q->cargo_y/16){quest_win();return;}
 if(s.kind==HS_POTS||s.kind==HS_QUEST_POT)for(i=0;i<6;i++)if(tx==7+(i%3)*8&&ty==7+(i/3)*8){
  s.clean|=1u<<i;
  if(i==s.count){if(s.kind==HS_QUEST_POT)quest_win();else finish();}break;
 }
}
void handoff_tool_box(int kind,int x0,int y0,int x1,int y1){
 HandoffQuest*q=&gHandoffState.quest;int i;
 if(!inside_hand()){regional_tool(kind,x0,y0,x1,y1);return;}
 if(s.kind==HS_OBJECT_COURSE){handoff_objects_tool_box(kind,x0,y0,x1,y1);return;}
 if(s.kind==HS_CLEANUP||s.kind==HS_TORCHES)for(i=0;i<s.quota;i++){
  int x=sx(s.kind==HS_TORCHES?CENSER_X(i):7+(i%4)*6),y=sy(s.kind==HS_TORCHES?CENSER_Y:7+(i/4)*5);
  bool8 correct=s.kind==HS_TORCHES?(kind==LE_HIT_LANTERN||kind==LE_HIT_FIRE):(i<6&&s.theme!=1)?(kind==LE_HIT_LANTERN||kind==LE_HIT_FIRE):(kind==LE_HIT_GUST_SMALL||kind==LE_HIT_GUST_BIG);
  if((s.clean&(1u<<i))&&correct&&x>=x0-8&&x<=x1+8&&y>=y0&&y<=y1+14){
   s.clean&=~(1u<<i);
   if(s.kind==HS_TORCHES)gHandoffState.remaining[s.site]|=1u<<i;
   if(kind==LE_HIT_LANTERN||kind==LE_HIT_FIRE)room_fire_feedback(x,y-8);
   else room_web_gust_feedback(x,y-6);
  }
 }
 if(q->state==2&&q->kind==HQ_SCAV&&q->origin_cell==s.site){
  int x=q->cargo_x,y=q->cargo_y;bool8 correct=q->mode==2?kind==HTOOL_DIG:q->mode==1?kind==LE_HIT_SWORD:FALSE;
  if(correct&&x>=x0-8&&x<=x1+8&&y>=y0&&y<=y1+14){room_change(x/16,y/16,MT_CAVE_FLOOR0);room_change_overlay(x/16,y/16,MT_NONE);quest_win();}
 }
}
void handoff_cargo_depart(void){
 HandoffQuest*q=&gHandoffState.quest;
 if(!regional_quest_local()||q->state!=2||q->kind!=HQ_CARRY||!q->cargo_held||gPl.carry!=CARRY_POT)return;
 /* A room load resets the carry pose. Leave the quest pot for the
    origin room to restore without retaining a carried item on Bloom. */
 q->cargo_held=0;q->cargo_ground=1;gPl.carry=CARRY_NONE;
}
void handoff_cargo_thrown(Actor*a){
 HandoffQuest*q=&gHandoffState.quest;
 if(!a||(!inside_hand()&&!regional_quest_local())||q->state!=2||q->kind!=HQ_CARRY||!q->cargo_held||a->v[0]!=CARRY_POT)return;
 a->v[5]=CARGO_MAGIC;q->cargo_held=0;q->cargo_flying=1;
}
bool8 handoff_cargo_land(Actor*a){
 HandoffQuest*q=&gHandoffState.quest;int x,y;
 if(!a||a->v[5]!=CARGO_MAGIC)return FALSE;
 x=PX(a->x);y=PX(a->y);q->cargo_flying=0;q->cargo_ground=1;
 if(room_type_px(x,y)!=TT_FLOOR){x=!inside_hand()&&regional_scene()?sx(r.giver.x):sx(8);y=!inside_hand()&&regional_scene()?sy(r.giver.y):sy(17);}
 q->cargo_x=x;q->cargo_y=y;actor_free(a);return TRUE;
}
static void draw_prop(int frame,int x,int y,int priority){
 if(x-gCamX<-16||y-gCamY<-16||x-gCamX>256||y-gCamY>176)return;
 draw_sprite(x-8-gCamX,y-16-gCamY,SHEET_HANDOFF,s.tile,frame,0,priority,PAL_OBJ_FX);
}
static int plate_at(void){
 int i;if(!gPlayer||gPlayer->z||gPlayer->state==PS_JUMP||gPlayer->state==PS_FALL)return 255;
 for(i=0;i<4;i++)if(near(sx(9+i*4),sy(10),9))return i;
 return 255;
}
static void memory_restart(void){
 s.timer=0;s.memory_input=0;s.memory_show=255;
}
/* Each 16px plate must fit below the HUD and above the minimap. Check the
   current camera and its destination because it eases after this update. */
static bool8 memory_in_view(int camera_x,int camera_y){
 int row=10*16-camera_y;
 return camera_x<=9*16 && camera_x+240>=22*16 && row>=36 && row+16<=124;
}
static void memory_lesson(void){
 enum { LEAD=24, BEAT=60, FLASH=40 };
 int duration=LEAD+gHandoffState.memory_length*BEAT;
 if(s.timer>=duration)return;
 if(!gPlayer||textbox_active()||!memory_in_view(gCamX,gCamY)||
    !memory_in_view(PX(gPlayer->x)-120,PX(gPlayer->y)-104)){
  /* A partial lesson never counts. Return to the first note on re-entry. */
  memory_restart();return;
 }
 int t=++s.timer-LEAD;
 if(t<0)return;
 if(s.timer==duration){
  gHandoffState.memory_known=1;sfx_play(SFX_SECRET);return;
 }
 if(t%BEAT==0){
  s.memory_show=gHandoffState.memory_code[t/BEAT];
  s.memory_input=t/BEAT+1;
  sfx_play(SFX_PLATE);
 }else if(t%BEAT==FLASH)s.memory_show=255;
}
static void memory_tick(void){
 if(s.kind==HS_MEMORY_SHOW){memory_lesson();return;}
 if(finished()||!gHandoffState.memory_known)return;
 int plate=plate_at();
 if(s.timer&&!--s.timer)s.memory_show=255;
 if(plate!=255&&plate!=s.last_plate){
  s.memory_show=plate;s.timer=30;
  if(plate==gHandoffState.memory_code[s.memory_input]){
   s.memory_input++;room_plate_press_feedback(sx(9+plate*4),sy(10)-6);
   if(s.memory_input>=gHandoffState.memory_length){s.memory_show=255;finish();}
  }else{s.memory_input=0;sfx_play(SFX_BUMP);}
 }
 s.last_plate=plate;
}
static void memory_draw(void){
 bool8 lesson=s.kind==HS_MEMORY_SHOW;
 if(lesson?!s.timer:(!gHandoffState.memory_known||finished()))return;
 /* Count beats, not distinct plates. Consecutive repeats each fill a slot. */
 int count=gHandoffState.memory_length;
 for(int i=0;i<count;i++)
  draw_prop(i<s.memory_input?HA_TOKEN:HA_GOAL,gCamX+120+(2*i+1-count)*8,gCamY+36,1);
 if(s.memory_show<4)
  draw_prop(s.memory_input?HA_TOKEN:HA_RESET,sx(9+s.memory_show*4),sy(10)-(lesson?2:24),1);
}
static void switch_tick(void){
 int p=plate_at();
 if(s.theme==2&&s.timer&&!--s.timer&&!finished()){
  s.count=s.switch_mask=0;
  for(int i=0;i<4;i++)room_change_overlay(9+i*4,10,MT_MYST_SWITCH);
 }
 if(p!=255&&p!=s.last_plate&&!finished()){
  if(s.theme==0)s.switch_mask|=1<<p;
  else if(s.theme==1)s.switch_mask^=(1<<p)|(1<<((p+1)&3));
  else{
   if(p==s.count){s.count++;s.timer=180;}
   else{s.count=s.timer=0;sfx_play(SFX_BUMP);}
   s.switch_mask=(1<<s.count)-1;
  }
  for(int i=0;i<4;i++)room_change_overlay(9+i*4,10,s.switch_mask&(1<<i)?MT_MYST_SWITCH_DOWN:MT_MYST_SWITCH);
  if(s.theme!=2||s.count)room_plate_press_feedback(sx(9+p*4),sy(10)-6);
  if(s.switch_mask==15)finish();
 }
 s.last_plate=p;
}
/* Both the alarm and the overlay use the same tiles. Project half-tile
   samples to tile centres when the watchers turn or walls change. A short
   grace period puts the new footprint on screen before it can catch Bloom. */
static Spot watcher_position(int i){
 return inside_hand()?(Spot){10+i*6,7+i%2*9}:r.points[i];
}
static int watcher_count(void){return inside_hand()?3:MIN(3,r.point_count);}
static bool8 watcher_clear(Spot from,int x,int y,int depth){
 /* Increment the ray in fixed steps. The remainder keeps the endpoint
    exact without dividing on each sample on the ARM7. */
 int dx=x-from.x,dy=y-from.y;
 int px=sx(from.x),py=from.y*16+8,rx=0,ry=0;
 int ix=dx*8/depth,iy=dy*8/depth;
 int ax=ABS(dx*8-ix*depth),ay=ABS(dy*8-iy*depth);
 for(int j=0;j<2*depth;j++){
  px+=ix;py+=iy;rx+=ax;ry+=ay;
  if(rx>=depth){rx-=depth;px+=dx>0?1:-1;}
  if(ry>=depth){ry-=depth;py+=dy>0?1:-1;}
  if(room_solid_px(px,py))return FALSE;
 }
 return TRUE;
}
static bool8 watcher_alarm(int goal_x,int goal_y){
 int turn=(s.clock/(inside_hand()?90:120))&3;
 if(r.watch_turn!=turn+1||r.watch_revision!=gRoomRevision){
  clear_bytes(r.warning,sizeof(r.warning));
  if(r.watch_turn!=turn+1)r.watch_grace=12;
  r.watch_turn=turn+1;r.watch_revision=gRoomRevision;
  for(int i=0;i<watcher_count();i++){
   Spot from=watcher_position(i);int face=(turn+i)&3;
   for(int d=1;d<=5;d++)for(int side=-(d/2);side<=d/2;side++){
    int x=from.x+sDX[face]*d+sDY[face]*side,y=from.y+sDY[face]*d-sDX[face]*side;
    if(x<0||y<0||x>=gRoom.w||y>=gRoom.h)continue;
    if(x==goal_x/16&&y==goal_y/16)continue;
    if(!inside_hand()&&ABS(x-r.giver.x)<=2&&ABS(y-r.giver.y)<=2)continue;
    if(watcher_clear(from,x,y,d))r.warning[y]|=1u<<x;
   }
  }
 }
 if(r.watch_grace){r.watch_grace--;return FALSE;}
 if(!(inside_hand()?s.tile:r.icons[HA_WARNING]))return FALSE;
 int x=PX(gPlayer->x)>>4,y=(PX(gPlayer->y)-4)>>4;
 return (unsigned)x<gRoom.w&&(unsigned)y<gRoom.h&&(r.warning[y]&(1u<<x))!=0;
}
static void watcher_draw(int goal_x,int goal_y){
 bool8 annex=inside_hand();
 int turn=r.watch_turn?r.watch_turn-1:0;
 for(int i=0;i<watcher_count();i++){
  Spot p=watcher_position(i);int frame=HA_WATCH_N+((turn+i)&3);
  if(annex)draw_prop(frame,sx(p.x),sy(p.y),1);
  else field_prop(frame,sx(p.x),sy(p.y),1);
 }
 if(annex)draw_prop(HA_GOAL,goal_x,goal_y,1);
 else field_prop(HA_GOAL,goal_x,goal_y,1);
 /* Don't cover the gold destination, other actors or HUD. Overlapping
    cones share the same warning and consume just one OAM slot per tile. */
 u16 tile=annex?s.tile+HA_WARNING*sheets[SHEET_HANDOFF].frame_tiles:r.icons[HA_WARNING];
 if(!tile)return;
 for(int y=gCamY>>4;y<=MIN(gRoom.h-1,(gCamY+159)>>4);y++){
  if(y<0||!r.warning[y])continue;
  for(int x=MAX(0,gCamX>>4);x<=MIN(gRoom.w-1,(gCamX+239)>>4);x++){
   if(!(r.warning[y]&(1u<<x)))continue;
   draw_sprite(x*16-gCamX,y*16-gCamY,SHEET_HANDOFF,tile,0,0,2,PAL_OBJ_HERO);
  }
 }
}
bool8 handoff_try_interact(void){
 HandoffQuest*q=&gHandoffState.quest;int i;
 if(!inside_hand()&&regional_interact())return TRUE;
 if(s.recipient_x>=0&&!inside_hand()&&near(s.recipient_x,s.recipient_y,24)){
  if(q->state==2&&q->kind==HQ_COURIER&&q->target_area==gGame.area&&q->target_cell==gGame.cell){
   q->state=3;q->cargo_held=0;gHandoffState.score+=30;refresh_rank();award(random_reward(1));handoff_notify(HN_QUEST,gGame.area,gGame.cell,0);
   HSET(gHandoffState.completed,HS_QUEST_COURIER);HSET(gHandoffState.won,HS_QUEST_COURIER);say("Parcel delivered. Your reward is in your satchel.");
  }else card_traders_explain(CARD_TRADER_GREEN+MIN(2,s.visited_courier));return TRUE;
 }
 if(!inside_hand())return FALSE;
 if(cream_trial_index()>=0) {
  if(gPlayer->state!=PS_NORMAL || gPlayer->z)return FALSE;
  if(s.prize&&near(sx(NODE_X),sy(NODE_Y),22)){claim();return TRUE;}
  if(near(sx(16),sy(CREAM_TRIAL_CLUE_Y),26)){cream_trial_hint();return TRUE;}
  return FALSE;
 }
 if(s.kind==HS_TRAVERSAL)return handoff_mobility_interact();
 if(s.kind==HS_OBJECT_COURSE)return handoff_objects_hint();
 if(s.kind==HS_MEMORY_SHOW&&near(sx(MEMORY_BOOK_X),sy(MEMORY_BOOK_Y),16)){
  memory_restart();sfx_play(SFX_MENU);return TRUE;
 }
 if(!board_kind()&&near(sx(16),sy(18),20)){
  const char* clue=chamber_clue();
  if(clue){say(s.prize?"The trial is won. Press A at the chest to claim its gift.":clue);return TRUE;}
 }
 if(s.kind==HS_HUB){
  if(gHandoffState.inn_reward&&near(sx(12),sy(10),22)){int item=gHandoffState.inn_reward;gHandoffState.inn_reward=0;room_change_overlay(12,10,MT_MYST_CHEST_OPEN);cache_award(item);sfx_play(SFX_CHEST);return TRUE;}
  static const u8 service[]={HM_INN,HM_SHOP,HM_FUSE,HM_TROPHY,HM_HINT,HM_CHALLENGE,HM_CONTRACT};
  for(i=0;i<ARRAY_COUNT(sDesk);i++)if(near(sx(sDesk[i][0]),sy(sDesk[i][1]),22)){
   menu_open(service[i]);return TRUE;
  }
  /* Physical examples of optional soft fusion gates; opening never edits a
     pre-existing room gate. */
  if(near(sx(5),sy(5),24)){
   if(gHandoffState.fusion_flags&1){s.request=HS_ITEM;return TRUE;}say("Trade with the Moss Archivist to open this cache.");return TRUE;}
  if(near(sx(25),sy(5),24)){
   if(gHandoffState.fusion_flags&2){s.request=HS_PORTAL;return TRUE;}say("Trade with the Brook Locksmith to open this pocket.");return TRUE;}
  return FALSE;
 }
 if(s.prize&&near(sx(NODE_X),sy(NODE_Y),22)){claim();return TRUE;}
 if(board_kind()){
  if(near(sx(14),sy(15),22)){handoff_board_reset();return TRUE;}
  if(handoff_board_push(gPlayer->facing))return TRUE;
 }
 if(s.kind==HS_ITEM&&near(sx(NODE_X),sy(NODE_Y),24)&&!finished()){finish();claim();return TRUE;}
 if(s.kind==HS_FAIRY&&near(sx(NODE_X),sy(NODE_Y),24)){player_heal(gPl.hp_max);finish();sfx_play(SFX_HEART);return TRUE;}
 if(s.kind==HS_NPC&&near(sx(NODE_X),sy(NODE_Y),24)){
  if(!finished()&&gPl.gilt>=10){
   /* The sale is the whole reward. finish() would also create a chest. */
   gPl.gilt-=10;HSET(gHandoffState.completed,s.site);s.phase=9;
   give(LI_HEART_PIECE);handoff_notify(HN_EVENT,AREA_HANDOFF,s.site,0);
   sfx_play(SFX_HEART);say("You bought a Heart Piece for 10 gilt.");
  }
  else say(finished()?"The stranger is at peace.":"Ten gilt buys a small piece of heart. No debt.");
  return TRUE;
 }
 if(s.kind==HS_PORTAL&&near(sx(NODE_X),sy(NODE_Y),28)){
  if(s.site>=RC_INTERIOR_BASE&&s.site<128&&!finished()){say("The portal sleeps until its three waves are cleared.");return TRUE;}
  if(!legacy_item_owned(LI_ROCS_CAPE))give(LI_ROCS_CAPE);
  finish();
  if(s.site>=RC_INTERIOR_BASE&&s.site<128){RegionalContentPlan p;int after=-1;bool8 found=FALSE;
   while(regional_content_find(HS_POCKET,after,TRUE,&p)){if(p.fusion_color!=1){s.request=p.interior_site;found=TRUE;break;}after=regional_content_index(p.area,p.cell);}
   if(!found)s.exit=1;
  }
  else s.request=HS_POCKET;
  return TRUE;
 }
 if(s.kind==HS_POCKET&&finished()&&near(sx(16),sy(19),24)){if(s.site>=RC_INTERIOR_BASE&&s.site<128)s.exit=1;else s.request=HS_HUB;return TRUE;}
 if(s.kind==HS_GOLD_GATE){
  if(near(sx(12),sy(10),24)){fuse_gold(TRUE);return TRUE;}
  if(near(sx(19),sy(10),24)){fuse_gold(FALSE);return TRUE;}
 }
 if(q->state==2&&q->kind==HQ_CARRY&&q->origin_cell==s.site){
  if(q->cargo_ground&&near(q->cargo_x,q->cargo_y,22)&&!gPl.carry){
   q->cargo_ground=0;q->cargo_held=1;gPl.carry=CARRY_POT;gPlayer->state=PS_LIFT;gPlayer->timer=0;gPl.input_lock=0;sfx_play(SFX_ITEM);return TRUE;}
  if(q->cargo_held&&near(q->receiver_x,q->receiver_y,24)){
   if(q->wave<2||enemies_alive()){say("Keep the pot safe until both ambushes are clear.");return TRUE;}
   q->cargo_held=0;gPl.carry=CARRY_NONE;gPlayer->state=PS_NORMAL;quest_win();say("Not a crack. A careful delivery earns its keep.");return TRUE;}
 }
 if(q->kind==HQ_COURIER&&q->state==2&&s.kind==HS_QUEST_COURIER&&near(sx(8),sy(17),24)){quest_guidance(q,TRUE);return TRUE;}
 if(q->state==4&&q->origin_cell==s.site&&near(sx(8),sy(17),24)){quest_start(q->kind);return TRUE;}
 return FALSE;
}
bool8 handoff_pre_player(void){
 if(!inside_hand()&&regional_scene()&&(handoff_mobility_pre_player()||handoff_objects_pre_player()))return TRUE;
 if((!inside_hand()&&(!regional_quest_local()||!r.board||gHandoffState.quest.state!=2))||!gPlayer)return FALSE;
 if(s.sleep_timer){gKeysDown=0;gKeysHeld=0;return TRUE;}
 if(s.kind==HS_TRAVERSAL)return handoff_mobility_pre_player();
 if(s.kind==HS_OBJECT_COURSE)return handoff_objects_pre_player();
 if(board_kind()){
  const HandoffPuzzle*p=handoff_puzzle(gHandoffPuzzleIndex);
  if(gKeysDown&KEY_SELECT){handoff_board_reset();return TRUE;}
  /* The 5x5 board is grounded: jumping cannot cross block/wall boundaries.
     Walking and deliberate one-cell pushes retain the usual controls. */
  if(PX(gPlayer->x)>=BOARD_X*16-8&&PX(gPlayer->x)<(BOARD_X+5)*16+8&&PX(gPlayer->y)>=BOARD_Y*16-8&&PX(gPlayer->y)<(BOARD_Y+5)*16+16){
   gKeysHeld&=~player_equip_keys(EQ_CLOAK);gKeysDown&=~player_equip_keys(EQ_CLOAK);
   if(gPlayer->state==PS_JUMP){gPlayer->z=0;gPlayer->state=PS_NORMAL;}
  }
  (void)p;
 }
 return FALSE;
}
void handoff_update(void){
 HandoffQuest*q=&gHandoffState.quest;int x0,y0,x1,y1;
 if(gGame.state==GS_WIN||gGame.state==GS_DEAD||gGame.state==GS_TRANSITION)return;
 if(q->origin_area!=AREA_HANDOFF){
  if(q->state==1&&!textbox_active())q->state=2;
  if(q->state==2&&q->timer&&!--q->timer)quest_fail();
 }
 if(!gHandoffState.contract_state&&gHandoffState.contract_step==3&&(gFrame&31)==0)contract_next();
 materialize_goal();
 s.clock++;if(s.invulnerable)s.invulnerable--;if(s.picolyte_ticks)s.picolyte_ticks--;
 if(s.sleep_timer){
  s.sleep_timer--;
  if(s.sleep_timer==90){player_heal(s.sleep_choice==0?MAX(8,gPl.hp_max/4):s.sleep_choice==1?MAX(16,gPl.hp_max/2):gPl.hp_max);if(s.sleep_choice){gHandoffState.inn_reward=random_reward(s.sleep_choice-1);if(inside_hand())room_change_overlay(12,10,MT_MYST_CHEST);}}
  if(s.sleep_timer==45)fade_start(0,1);
  if(!s.sleep_timer){gPlayer->state=PS_NORMAL;gPl.input_lock=0;sfx_play(SFX_HEART);say(gHandoffState.inn_reward?"Rested. Your promised chest waits beside the bed.":"Rested. The Drain murmurs beyond the wall.");}
  return;
 }
 if(!inside_hand()){regional_tick();return;}
 if(gPlayer&&PX(gPlayer->y)>22*16&&PX(gPlayer->x)>14*16&&PX(gPlayer->x)<18*16&&
    (cream_trial_index()<0 || (gKeysHeld&KEY_DOWN))){
  if(s.kind==HS_POCKET&&(s.site<RC_INTERIOR_BASE||s.site>=128)){s.request=HS_HUB;return;}
  s.exit=1;return;
 }
 if(cream_trial_index()>=0){cream_trial_update();return;}
 if(s.kind==HS_TRAVERSAL){handoff_mobility_update();return;}
 if(s.kind==HS_OBJECT_COURSE){handoff_objects_update();if(handoff_objects_complete()&&!finished()){HSET(gHandoffState.completed,s.site);award(random_reward(1));sfx_play(SFX_CHEST);handoff_notify(HN_EVENT,AREA_HANDOFF,s.site,0);}return;}
 if(q->state==1&&!textbox_active())q->state=2;
 if(q->state==2&&q->origin_area==AREA_HANDOFF&&q->origin_cell==s.site){
  if(q->timer&&!--q->timer)quest_fail();
  if(q->kind==HQ_HUNT&&s.cadence==0)refill(CLAMP((int)q->quota-q->count,3,6));
  if(q->kind==HQ_SCAV&&q->mode==0){int x=sx(23)+(int)((s.clock/45)%4)*8,y=sy(8);if(near(x,y,14))quest_win();}
  if(q->kind==HQ_STEALTH){
   if(watcher_alarm(sx(25),sy(5)))quest_fail();
   else if(near(sx(25),sy(5),15))quest_win();
  }
  if(q->kind==HQ_CARRY){
   if(q->cargo_held&&gPl.carry!=CARRY_POT&&!q->cargo_flying){q->cargo_held=0;q->cargo_ground=1;q->cargo_x=PX(gPlayer->x);q->cargo_y=PX(gPlayer->y);}
   if(q->cargo_held&&((q->wave==0&&PX(gPlayer->x)>14*16)||(q->wave==1&&!enemies_alive()&&PX(gPlayer->y)<10*16))){q->wave++;refill(q->wave+2);sfx_play(SFX_SPIT);}
  }
 }
 if(player_lamp_box(&x0,&y0,&x1,&y1))handoff_tool_box(LE_HIT_LANTERN,x0,y0,x1,y1);
 if(player_sword_box(&x0,&y0,&x1,&y1))handoff_tool_box(LE_HIT_SWORD,x0,y0,x1,y1);
 if(board_kind()&&!finished()&&gHandoffBoardSolved){if(s.kind==HS_QUEST_BLOCKS)quest_win();else finish();}
 if(s.kind==HS_MEMORY_SHOW||s.kind==HS_MEMORY_INPUT)memory_tick();
 if(s.kind==HS_SWITCHES)switch_tick();
 if((s.kind==HS_CLEANUP||s.kind==HS_TORCHES)&&!s.clean&&!finished())finish();
 if((s.kind==HS_MINIBOSS||s.kind==HS_BOSS)&&!s.phase&&!s.cadence)s.phase=spawn_one(s.kind==HS_MINIBOSS?LE_DARK_NUT_0:chamber_boss_type())?1:0;
 if(s.kind==HS_MINIBOSS&&s.phase==1&&!enemies_alive())finish();
 if(s.kind==HS_WAVES||s.kind==HS_ARENA||s.kind==HS_SURVIVE||s.kind==HS_POCKET||(s.kind==HS_PORTAL&&s.site>=RC_INTERIOR_BASE&&s.site<128)){
  if(s.kind==HS_SURVIVE&&s.timer&&!--s.timer)finish();
  if(!s.cadence&&(!finished()||(s.prize&&(s.site<160||s.site>162))||s.kind==HS_ARENA)){
   if(!gHandoffState.remaining[s.site]&&s.kind!=HS_SURVIVE&&enemies_alive()==0){
    if(s.kind==HS_ARENA){if(gHandoffState.wave[s.site]++==5&&!FOOD(HF_FLEET)){give(HANDOFF_FLEET);say("Five waves. A golden croissant grants Fleet: brief safety on entering each room.");}if(!finished())finish();wave_begin();}
    else if(gHandoffState.wave[s.site]>=3)finish();
    else{gHandoffState.wave[s.site]++;wave_begin();}
   }
   /* Cleared challenge rooms never repopulate after prize collection. */
   if(!finished()||s.kind==HS_ARENA){
    int target=MIN(3,s.wave_target);
    if(s.kind!=HS_SURVIVE&&s.kind!=HS_ARENA)target=MIN(target,gHandoffState.remaining[s.site]);
    if(enemies_alive()<target)refill(target);
   }
  }
 }
 s.cadence=(s.cadence+1)%20;
}
void handoff_draw(void){
 int i;HandoffQuest*q=&gHandoffState.quest;
 if(!inside_hand()){
  card_traders_draw();
  regional_draw();
  if(s.recipient_x>=0&&sFieldTile)draw_sprite(s.recipient_x-8-gCamX,s.recipient_y-16-gCamY,SHEET_HANDOFF,sFieldTile,0,0,1,PAL_OBJ_FX);
  return;
 }
 if(s.kind==HS_TRAVERSAL){handoff_mobility_draw();return;}
 if(s.kind==HS_OBJECT_COURSE){handoff_objects_draw();return;}
 if(!s.tile)return;
 if(s.kind==HS_HUB){
  for(i=0;i<ARRAY_COUNT(sDesk);i++)draw_prop(HA_DESK,sx(sDesk[i][0]),sy(sDesk[i][1]),1);
  draw_prop(HA_FUSER,sx(5),sy(5),1);draw_prop(HA_PORTAL,sx(25),sy(5),1);
 }
 if(s.kind==HS_MEMORY_SHOW||s.kind==HS_MEMORY_INPUT)memory_draw();
 if(board_kind()){
  const HandoffPuzzle*p=handoff_puzzle(gHandoffPuzzleIndex);
  for(i=0;i<3;i++)draw_prop(HA_BLOCK_FREE+p->axes[i],sx(BOARD_X+gHandoffBoardBlocks[i]%5),sy(BOARD_Y+gHandoffBoardBlocks[i]/5),1);
  if(p->kind)draw_prop(HA_GOAL,sx(BOARD_X+p->goal%5),sy(BOARD_Y+p->goal/5),2);
  draw_prop(HA_RESET,sx(14),sy(15),1);
 }
 if(s.kind==HS_TORCHES)for(i=0;i<3;i++)draw_prop(s.clean&(1u<<i)?HA_TORCH_OFF:HA_TORCH_LIT,sx(CENSER_X(i)),sy(CENSER_Y),1);
 if(s.kind==HS_CLEANUP)for(i=0;i<s.quota;i++)if(s.clean&(1u<<i))draw_prop(i<6&&s.theme!=1?HA_WEB:HA_DUST,sx(7+(i%4)*6),sy(7+(i/4)*5),2);
 if(s.kind==HS_PORTAL||s.kind==HS_POCKET)draw_prop(s.kind==HS_PORTAL&&!finished()?HA_GOAL:HA_PORTAL,sx(16),sy(s.kind==HS_PORTAL?11:19),1);
 if(s.kind==HS_GOLD_GATE){draw_prop(HA_GOLD,sx(12),sy(10),1);draw_prop(HA_GOLD,sx(19),sy(10),1);}
 if(s.kind==HS_NPC)draw_prop(HA_FUSER,sx(NODE_X),sy(NODE_Y),1);
 if(s.kind==HS_ITEM&&!finished())draw_prop(HA_TOKEN,sx(NODE_X),sy(NODE_Y),1);
 if(q->state==2&&q->origin_cell==s.site){
  if(q->kind==HQ_SCAV)draw_prop(q->mode==0?HA_TOKEN:q->mode==1?HA_LEAF:HA_GOAL,q->mode==0?sx(23)+(int)((s.clock/45)%4)*8:q->cargo_x,q->mode==0?sy(8):q->cargo_y,2);
  if(q->kind==HQ_STEALTH)watcher_draw(sx(25),sy(5));
  if(q->kind==HQ_CARRY){if(q->cargo_ground)draw_prop(HA_POT,q->cargo_x,q->cargo_y,1);draw_prop(HA_RECIPIENT,q->receiver_x,q->receiver_y,1);}
  if(q->kind==HQ_COURIER)draw_prop(HA_PARCEL,sx(8),sy(17),1);
 }
}
#include "handoff_field.inc"
bool8 handoff_wants_exit(void){return s.exit;}
int handoff_requested_site(void){return s.request;}
void handoff_clear_request(void){s.request=255;s.exit=0;}
int handoff_current_site(void){return s.site;}
int handoff_current_kind(void){return s.kind;}
int handoff_site_kind(int site){RegionalContentPlan p;if(decode_site(site,&p)&&site==p.interior_site)return p.event_kind;return site>=0&&site<HS_COUNT?site:site>=HANDOFF_OBJECT_SITE1&&site<=HANDOFF_OBJECT_SITE3?HS_OBJECT_COURSE:HS_ITEM;}
