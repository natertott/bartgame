/* The three Cream trial sites have their own sealed approach and goal.
   Generic annex switch rules, encounter quotas and rewards remain separate. */
enum {
 CREAM_TRIAL_LEFT=8, CREAM_TRIAL_RIGHT=23, CREAM_TRIAL_GATE_Y=13,
 CREAM_TRIAL_PLATE_Y=16, CREAM_TRIAL_CLUE_Y=19, CREAM_TRIAL_WAVES=3,
 CREAM_TRIAL_SIGNAL_Y=16, CREAM_TRIAL_SIGILS=4
};
static const u8 sCreamTrialOrder[][CREAM_TRIAL_SIGILS]={
 {0,2,1,3},{1,3,0,2},{2,0,3,1},{3,1,2,0},
};
static const struct {u8 count,types[3];} sCreamWaves[CREAM_TRIAL_WAVES]={
 {2,{EN_BEETLE,EN_SLIME}},
 {2,{EN_SPITTER,EN_BEETLE}},
 {3,{EN_SLIME,EN_SPITTER,EN_BEETLE}},
};

static int cream_trial_index(void) {
 int index=s.site-CREAM_TRIAL_FIRST;
 return (unsigned)index<CREAM_TRIAL_COUNT?index:-1;
}

static void cream_trial_hint(void) {
 static const char*const clues[CREAM_TRIAL_COUNT]={
  "The tablet shows four seals. Read it left to right. Step on the matching floor plates.|Gold holds your place. A wrong seal resets the row.",
  "Three battles. Watch the sword banners. Each victory earns a gold check. Win all three to open the shutter.",
  "His breastplate turns your blade. When he plants his feet, sidestep the lunge. Cut his flank while he recovers.",
 };
 int trial=cream_trial_index();
 const char* message=finished()?
  (s.prize?"The shutter is open. Claim the chest to the north.":"The chest is empty. Leave by the south stairs."):clues[trial];
 textbox_open_named(cream_trial_name(trial),-1,message);
}

static void cream_trial_signal(int completed) {
 for(int i=0;i<CREAM_TRIAL_WAVES;i++) {
  int mark=i<completed?MT_MYST_CREAM_SIGNAL_LIT:
           i==completed?MT_MYST_CREAM_SIGNAL_ACTIVE:MT_MYST_CREAM_SIGNAL_OFF;
  room_change_overlay(12+i*4,CREAM_TRIAL_SIGNAL_Y,mark);
 }
}

static void cream_trial_complete(void) {
 for(int x=15;x<=16;x++) {
  room_change(x,CREAM_TRIAL_GATE_Y,MT_CAVE_FLOOR0);
  room_change_overlay(x,CREAM_TRIAL_GATE_Y,MT_MYST_CREAM_THRESHOLD);
 }
 finish();
}

static void cream_trial_build(void) {
 int trial=cream_trial_index();
 bool8 complete=finished();
 for(int y=3;y<=21;y++)for(int x=2;x<=29;x++) {
  bool8 wall=x<CREAM_TRIAL_LEFT||x>CREAM_TRIAL_RIGHT||y<7||y==CREAM_TRIAL_GATE_Y||
             (y<CREAM_TRIAL_GATE_Y&&(x<12||x>19));
  room_set(x,y,wall?MT_CAVE_WALL:MT_CAVE_FLOOR0);
 }
 for(int x=15;x<=16;x++) {
  room_set(x,CREAM_TRIAL_GATE_Y,complete?MT_CAVE_FLOOR0:
           x==15?MT_MYST_CREAM_SHUTTER_L:MT_MYST_CREAM_SHUTTER_R);
  if(complete)room_set_overlay(x,CREAM_TRIAL_GATE_Y,MT_MYST_CREAM_THRESHOLD);
 }
 if(complete)room_set_overlay(NODE_X,NODE_Y,s.prize?MT_MYST_CHEST:MT_MYST_CHEST_OPEN);
 if(trial==0) {
  s.flavor=hash32(s.seed,s.site)%ARRAY_COUNT(sCreamTrialOrder);
  for(int i=0;i<CREAM_TRIAL_SIGILS;i++) {
   int x=10+i*4;
   room_set_overlay(x,CREAM_TRIAL_PLATE_Y,complete?MT_MYST_SWITCH_DOWN:MT_MYST_SWITCH);
   room_set_overlay(x,CREAM_TRIAL_PLATE_Y-1,(complete?MT_MYST_CREAM_RUNE_SUN_LIT:MT_MYST_CREAM_RUNE_SUN)+i);
   room_set_overlay(14+i,CREAM_TRIAL_CLUE_Y,MT_MYST_CREAM_RUNE_SUN+sCreamTrialOrder[s.flavor][i]);
  }
 } else {
  room_set_overlay(16,CREAM_TRIAL_CLUE_Y,MT_MYST_CREAM_TABLET);
  if(trial==1) {
   for(int i=0;i<CREAM_TRIAL_WAVES;i++)
    room_set_overlay(12+i*4,CREAM_TRIAL_SIGNAL_Y,complete?MT_MYST_CREAM_SIGNAL_LIT:i?MT_MYST_CREAM_SIGNAL_OFF:MT_MYST_CREAM_SIGNAL_ACTIVE);
   if(!complete)gHandoffState.wave[s.site]=1;
  } else {
   /* Two wide turns around the columns leave room to bait the guard's cut. */
   room_set(10,17,MT_CAVE_WALL);
   room_set(22,17,MT_CAVE_WALL);
   room_set_overlay(16,CREAM_TRIAL_SIGNAL_Y,complete?MT_MYST_CREAM_SIGNAL_LIT:MT_MYST_CREAM_SIGNAL_ACTIVE);
  }
 }
}

static void cream_trial_plates(void) {
 int plate=255;
 if(gPlayer && !gPlayer->z && gPlayer->state==PS_NORMAL) {
  for(int i=0;i<CREAM_TRIAL_SIGILS;i++)
   if(near(sx(10+i*4),sy(CREAM_TRIAL_PLATE_Y),7)){plate=i;break;}
 }
 if(plate!=255 && plate!=s.last_plate) {
  if(plate==sCreamTrialOrder[s.flavor][s.count]) {
   s.count++;
   s.switch_mask|=1u<<plate;
   sfx_play(SFX_KEY);
  } else {
   s.count=0;
   s.switch_mask=0;
   sfx_play(SFX_BUMP);
  }
  for(int i=0;i<CREAM_TRIAL_SIGILS;i++) {
   bool8 lit=(s.switch_mask&(1u<<i))!=0;
   int x=10+i*4;
   room_change_overlay(x,CREAM_TRIAL_PLATE_Y,lit?MT_MYST_SWITCH_DOWN:MT_MYST_SWITCH);
   room_change_overlay(x,CREAM_TRIAL_PLATE_Y-1,(lit?MT_MYST_CREAM_RUNE_SUN_LIT:MT_MYST_CREAM_RUNE_SUN)+i);
  }
  if(s.count==CREAM_TRIAL_SIGILS)cream_trial_complete();
 }
 s.last_plate=plate;
}

static bool8 cream_trial_spawn(int type,int lane) {
 for(int i=0;i<3;i++) {
  int px=sx(11+5*((lane+i)%3)),py=sy(15);
  if(near(px,py,28))continue;
  bool8 occupied=FALSE;
  for(int a=1;a<ACTOR_MAX;a++)if(gActors[a].kind==AK_ENEMY &&
      ABS(PX(gActors[a].x)-px)<16 && ABS(PX(gActors[a].y)-py)<16){occupied=TRUE;break;}
  if(!occupied && enemy_spawn(type,px,py)) {
   fx_spawn(FX_PUFF,px,py-8);
   return TRUE;
  }
 }
 return FALSE;
}

static void cream_trial_encounter(int trial) {
 int count=trial==1?sCreamWaves[s.count].count:1;
 u8 needed=(1u<<count)-1;
 if(s.phase==0) {
  gHandoffState.remaining[s.site]=count;
  s.phase=1;
 }
 for(int i=0;i<count;i++) {
  int type=trial==1?sCreamWaves[s.count].types[i]:LE_DARK_NUT_0;
  if(!(s.clean&(1u<<i)) && cream_trial_spawn(type,trial==1?i:1))
   s.clean|=1u<<i;
 }
 if(s.clean!=needed || gHandoffState.remaining[s.site] || enemies_alive())return;
 if(trial==2) {
  room_change_overlay(16,CREAM_TRIAL_SIGNAL_Y,MT_MYST_CREAM_SIGNAL_LIT);
  cream_trial_complete();
  return;
 }
 cream_trial_signal(++s.count);
 if(s.count==CREAM_TRIAL_WAVES)cream_trial_complete();
 else {
  s.phase=0;
  s.clean=0;
  gHandoffState.wave[s.site]=s.count+1;
  sfx_play(SFX_KEY);
 }
}

static void cream_trial_update(void) {
 int trial=cream_trial_index();
 if(finished() || textbox_active())return;
 if(trial==0)cream_trial_plates();
 else if(!s.cadence)cream_trial_encounter(trial);
 s.cadence=(s.cadence+1)%20;
}
