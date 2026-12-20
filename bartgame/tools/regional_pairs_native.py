#!/usr/bin/env python3
"""Native paired-event and fusion consequence checks on a frozen ROM.

Fixtures are fresh private SRAM, deterministic title seed, hero navigation,
ordinary regional room-load requests, and explicitly logged tool/card
ownership and trader eligibility. All fusions, gates, chamber completion, waves and rewards use actual
mGBA input. No completion, enemy, terrain, clock, video or outcome is assigned.
This isolates mechanics; it is not an unassisted traversal or a source-art render.
"""
import argparse,json,struct,subprocess
from pathlib import Path
import probe as P
from regional_journey_review import Journey,sha


class Pairs(Journey):
    def __init__(self,bundle,out):
        super().__init__(bundle,out)
        directory=self.out/'private-abi'
        fields={name:'offsetof(HandoffState,'+name+')' for name in
                ('memory_known','memory_code','memory_length','fusion_flags',
                 'gold_owned','gold_fused','food_mask')}
        fields.update({'fleet_bit':'HF_FLEET', 's_memory_input':'offsetof(__typeof__(s),memory_input)',
                       's_memory_show':'offsetof(__typeof__(s),memory_show)',
                       'r_door_frame':'offsetof(__typeof__(r),door_frame)',
                       'inventory_level':'offsetof(LegacyInventory,sword_level)',
                       'bombs':'LI_BOMBS','lamp':'LI_LANTERN_OFF','cape':'LI_ROCS_CAPE',
                       'spatula':'LI_PACCI_CANE','travel':'ITEM_BOMBS|ITEM_LAMP|ITEM_CLOAK',
                       'card_moth':'CARD_SPORE_BAT','card_tree':'CARD_BLIGHTED_TREE',
                       'card_counts':'offsetof(TradingCardProgress,counts)',
                       'card_visits':'offsetof(TradingCardProgress,visits)',
                       'kills':'offsetof(GameState,kills)'})
        unit=directory/'pairs-observe.c'
        unit.write_text((directory/'handoff-observe.c').read_text()+
            '\n__attribute__((used,section(".qa_pairs"))) const unsigned pairs_abi[]={'+','.join(fields.values())+'};\n')
        obj=directory/'pairs.o';raw=directory/'pairs.bin'
        command=['arm-none-eabi-gcc','-mcpu=arm7tdmi','-mthumb','-O2','-fno-builtin',
                 '-DBART_FOREST_VARIANT=32','-I',str(self.out/'abi/headers'),'-I',str(directory),'-c',str(unit),'-o',str(obj)]
        result=subprocess.run(command,capture_output=True,text=True)
        (directory/'pairs-compile.log').write_text(result.stdout+result.stderr);result.check_returncode()
        subprocess.run(['arm-none-eabi-objcopy','-O','binary','-j','.qa_pairs',str(obj),str(raw)],check=True)
        self.pair_abi=dict(zip(fields,struct.unpack('<'+'I'*len(fields),raw.read_bytes())))
        (directory/'pairs-provenance.json').write_text(json.dumps(dict(source_commit=(self.bundle/'source-commit.txt').read_text().strip(),command=command,unit_sha256=sha(unit),offsets=self.pair_abi),indent=2)+'\n')
        self.harness_sha256=sha(__file__)
        (self.out/'review-pairs-harness.py').write_bytes(Path(__file__).read_bytes())

    def byte(self,field):return P.r8(self.c,P.sym('gHandoffState')+self.pair_abi[field])
    def tools(self):
        address=P.sym('gLegacyInventory')+self.run.abi['inventory_owned']
        # Use the strongest retained blade, with its predecessor, without
        # seeding unrelated archive flags or locking out the reward pool.
        P.w8(self.c,address,P.r8(self.c,address)|(1<<3)|(1<<4))
        P.w8(self.c,P.sym('gLegacyInventory')+self.pair_abi['inventory_level'],3)
        self.run.fixtures.append(dict(kind='Red and Blue Sword ownership, level 3. Health and enemy state unchanged.'))

    def go_plan(self,plan):
        self.request_room(plan['area'],plan['cell'],plan['cell']*2+plan['terrace'])

    def point_action(self,point,label=None):
        self.wait_normal();self.nav(point[0]*16+8,point[1]*16+14,0)
        if label:self.run.image(label+'-before')
        self.run.tap('A',8);self.run.dismiss();self.run.keys([],4)
        if label:self.run.image(label+'-after')

    def trade(self, color, point):
        # Isolate chamber gating from card RNG. Only the copies and the
        # pre-trade eligibility are fixtures. Select and A commit the trade.
        card=self.pair_abi['card_moth' if color==0 else 'card_tree']
        active=P.sym('gTradingCardProgress')
        copies=active+self.pair_abi['card_counts']+card
        P.w8(self.c,copies,1)
        if color==0:
            P.w16(self.c,P.sym('gGame')+self.pair_abi['kills'],4)
        else:
            P.w8(self.c,active+self.pair_abi['card_visits']+2,3)
        self.run.fixtures.append(dict(kind='one requested card and trader eligibility',card=card,eligible='four kills' if color==0 else 'third visit'))
        self.wait_normal();self.nav(point[0]*16+8,point[1]*16+31,0)
        self.run.tap('SELECT',8)
        self.check('Select opens the correct trade',P.r8(self.c,P.sym('gCardUiMode'))==3 and P.r8(self.c,P.sym('gCardUiRequest'))==card)
        self.run.image('trade-'+str(color))
        self.run.tap('A',12)
        for _ in range(60):
            if self.byte('fusion_flags')&(1<<color):break
            self.run.keys([],1)
        self.check('trade consumes exactly one requested card',P.r8(self.c,copies)==0 and self.byte('fusion_flags')&(1<<color))
        self.run.dismiss();self.wait_normal()

    def green(self):
        plan=next(p for p in self.plans() if p['fusion_color']==0);self.go_plan(plan)
        view=self.run.snapshot();self.check('green real giver and cache physically placed',view['spots']['flags']['npc'] and view['spots']['flags']['cache'],view)
        site=plan['field_site'];before=self.run.u16('gHandoffState',self.run.abi['handoff_remaining']+site*2)
        self.point_action(view['spots']['cache'],'green-locked-cache')
        self.check('green cache refuses claim before trading',self.run.u16('gHandoffState',self.run.abi['handoff_remaining']+site*2)==before and not(self.byte('fusion_flags')&1))
        self.point_action(view['spots']['npc'])
        self.check('green trader keeps cache closed before exchange',not(self.byte('fusion_flags')&1))
        self.trade(0,view['spots']['npc'])
        gilt=self.run.snapshot()['gilt'];self.point_action(view['spots']['cache'],'green-claim')
        first=self.run.snapshot()['gilt'];claimed=self.run.u16('gHandoffState',self.run.abi['handoff_remaining']+site*2)
        self.check('green cache grants actual100gilt once',first==min(999,gilt+100) and claimed&0x4000,dict(before=gilt,after=first,claimed=claimed))
        self.go_plan(plan);self.point_action(self.run.snapshot()['spots']['cache'])
        self.check('green cache remains claimed on revisit',self.run.snapshot()['gilt']==first and self.run.u16('gHandoffState',self.run.abi['handoff_remaining']+site*2)&0x4000)

    def blue(self):
        plan=next(p for p in self.plans() if p['fusion_color']==1);self.go_plan(plan);view=self.run.snapshot()
        frame_before=P.r8(self.c,self.r_addr+self.pair_abi['r_door_frame'])
        self.point_action(view['spots']['door'],'blue-closed-door')
        self.check('blue physical pocket refuses entry before trading',self.area()==plan['area'] and self.cell()==plan['cell'] and not(self.byte('fusion_flags')&2),self.run.snapshot())
        self.trade(1,view['spots']['npc'])
        frame_after=P.r8(self.c,self.r_addr+self.pair_abi['r_door_frame'])
        self.check('blue trade changes actual door frame',self.byte('fusion_flags')&2 and frame_after!=frame_before,dict(before=frame_before,after=frame_after))
        self.enter_interior(plan);self.check('blue trade opens its own actual pocket',self.area()==4 and self.private('s_site')==plan['interior_site'],self.run.snapshot())
        self.run.image('blue-open-pocket-inside');self.leave_interior()
        self.check('blue pocket exit returns to real regional origin',self.area()==plan['area'] and self.cell()==plan['cell'],self.run.snapshot())

    def gold(self):
        plan=next(p for p in self.plans() if p['event_kind']==26);self.enter_interior(plan)
        def barrier(xs):return [self.tile_type(x,8) for x in xs]
        sealed=barrier(range(11,21))
        self.check('Twin Locks starts sealed with no pieces',not self.byte('gold_owned') and not self.byte('gold_fused') and all(sealed))
        self.point_action((12,10),'locks-left')
        left=barrier(range(11,21))
        self.check('left lock opens only its own wall',self.byte('gold_fused')==1 and not any(left[:5]) and left[5:]==sealed[5:],dict(sealed=sealed,opened=left))
        self.point_action((12,10))
        self.check('the same switch cannot open both locks',self.byte('gold_fused')==1 and barrier(range(11,21))==left)
        self.point_action((19,10),'locks-right')
        self.check('right lock opens remaining wall',self.byte('gold_fused')==15 and not any(barrier(range(11,21))) and not self.byte('gold_owned'))
        self.check('second lock reveals a closed chest',self.completed(plan['interior_site']) and
                   (16,11) in self.tiles_mt('MT_MYST_CHEST',True))
        self.point_action((16,11),'gold-final-cache')
        self.check('Twin Locks chest opens on interaction',(16,11) in self.tiles_mt('MT_MYST_CHEST_OPEN',True))
        self.leave_interior();self.enter_interior(plan)
        self.check('opened locks and chest persist on revisit',self.byte('gold_fused')==15 and
                   all(t==0 for t in barrier(range(11,21))) and (16,11) in self.tiles_mt('MT_MYST_CHEST_OPEN',True))
        self.leave_interior()

    def memory(self):
        learn=next(p for p in self.plans() if p['event_kind']==7)
        recall=next(p for p in self.plans() if p['event_kind']==8)
        self.enter_interior(recall);self.run.image('memory-recall-unlearned')
        for i in range(4):self.wait_normal();self.nav((9+i*4)*16+8,10*16+14);self.run.keys([],3)
        self.check('real Recall rejects plates until paired Learn is watched',not self.completed(recall['interior_site']) and not self.byte('memory_known'))
        self.leave_interior();self.enter_interior(learn)
        def show():return P.r8(self.c,self.s_addr+self.pair_abi['s_memory_show'])
        def count():return P.r8(self.c,self.s_addr+self.pair_abi['s_memory_input'])
        def visible():
            x,y=(P.r16(self.c,P.sym('gCam'+axis)) for axis in 'XY')
            return x<=9*16 and x+240>=22*16 and y+36<=160 and 176<=y+124
        length=self.byte('memory_length')
        code=list(self.read(P.sym('gHandoffState')+self.pair_abi['memory_code'],length))
        self.run.keys([],300);self.run.image('memory-learn-idle')
        self.check('idling at the entrance for a full lesson teaches nothing',
                   not visible() and not self.byte('memory_known') and show()==255 and count()==0)
        self.nav(264,318);self.run.tap('A',6)
        self.check('entrance lectern still explains how to learn and replay',self.run.snapshot()['text'])
        self.run.dismiss()
        for _ in range(100):
            if self.run.snapshot()['actor']['y']<=206:break
            self.run.keys('UP',1)
        self.run.keys([],24);self.run.image('memory-learn-approach')
        self.check('walking north from the clue starts the first beat at the upper book',
                   visible() and show()==code[0] and count()==1,self.run.snapshot())
        self.nav(334,222);self.run.keys([],300);self.run.image('memory-learn-interrupted')
        self.check('losing sight of one end cancels an incomplete demonstration',
                   not visible() and not self.byte('memory_known') and show()==255 and count()==0)
        self.nav(248,222)
        def watch(replay):
            observed=[];progress=[];previous=255;in_view=True;early=False
            for i in range(85):
                self.movie.extend(self.run.keys([],4,record=not replay))
                if show()!=255 and previous==255:
                    observed.append(show());progress.append(count())
                if show()!=255:
                    in_view &= visible()
                    if count()==2 and i%5==0:self.run.image('memory-learn-replay' if replay else 'memory-learn-sequence')
                if not replay and len(observed)<length and self.byte('memory_known'):early=True
                previous=show()
            return dict(expected=code,observed=observed,in_view=in_view,early=early,progress=progress)
        for replay in (False,True):
            if replay:self.run.tap('A',4)
            proof=watch(replay)
            self.check(('A replays' if replay else 'returning to the row restarts')+
                       ' the entire visible sequence, including repeats',
                       self.byte('memory_known') and proof['in_view'] and not proof['early']
                       and proof['observed']==code and proof['progress']==list(range(1,length+1)),proof)
        self.leave_interior();self.enter_interior(recall)
        self.wait_normal();self.nav(248,222);self.run.keys([],32)
        wrong=(code[0]+1)%4;self.nav((9+wrong*4)*16+8,10*16+14);self.run.keys([],3)
        self.check('wrong Recall plate cannot complete sequence',not self.completed(recall['interior_site']) and P.r8(self.c,self.s_addr+self.pair_abi['s_memory_input'])==0)
        self.run.keys([],18);self.run.image('memory-recall-mistake')
        for index,plate in enumerate(code,1):
            self.wait_normal();self.nav(264,238);self.run.keys([],2)
            self.nav((9+plate*4)*16+8,10*16+14);self.run.keys([],3)
            self.check('Recall accepts step '+str(index)+' only once',count()==index)
        self.run.image('memory-recall-complete');self.check('real paired Recall sequence completes once',self.completed(recall['interior_site']))
        self.leave_interior();self.enter_interior(recall);self.check('Recall completion survives actual exit and revisit',self.completed(recall['interior_site']));self.leave_interior()

    def portal(self):
        # The nested exit is offered only if its remote door is reachable.
        # Supply Cream traversal gear, leaving both chamber locks untouched.
        items=P.sym('gPl')+self.run.abi['player_items']
        P.w8(self.c,items,P.r8(self.c,items)|self.pair_abi['travel'])
        for key in ('bombs','lamp','cape','spatula'):
            item=self.pair_abi[key]
            addr=P.sym('gLegacyInventory')+self.run.abi['inventory_owned']+item//8
            P.w8(self.c,addr,P.r8(self.c,addr)|(1<<(item%8)))
        self.run.fixtures.append(dict(kind='Cream route access with bombs, lamp, cape and Spatula'))
        plan=next((p for p in self.plans() if p['event_kind']==23),None)
        if not self.check('seed contains normal three-wave paired portal',plan is not None,self.plans()):return
        pocket=next(p for p in self.plans() if p['event_kind']==24 and p['fusion_color']!=1)
        self.go_plan(pocket);v=self.run.snapshot();self.point_action(v['spots']['door'],'portal-paired-door-asleep')
        self.check('paired pocket door refuses before portal trial',self.area()==pocket['area'] and self.cell()==pocket['cell'])
        self.enter_interior(plan);self.point_action((16,11),'portal-before-waves')
        self.check('portal cannot bypass its actual waves',self.area()==4 and self.private('s_site')==plan['interior_site'] and not self.completed(plan['interior_site']))
        result=self.fight(lambda:self.completed(plan['interior_site']),limit=4000)
        wave=self.run.u16('gHandoffState',self.run.abi['handoff_wave']+plan['interior_site']*2)
        self.run.image('portal-three-waves-cleared');self.check('portal requires three genuine waves before clear',result and wave>=3,dict(wave=wave,state=self.run.snapshot()))
        self.point_action((16,11));self.run.settle(4)
        if self.private('s_site')==plan['interior_site']:self.point_action((16,11));self.run.settle(4)
        self.check('earned portal enters paired nonblue pocket',self.private('s_site')==pocket['interior_site'] and not(self.byte('fusion_flags')&2),dict(pocket=pocket,state=self.run.snapshot(),site=self.private('s_site')))
        self.run.image('portal-paired-pocket-inside');self.leave_interior()
        self.check('nested pocket returns original portal room origin',self.area()==plan['area'] and self.cell()==plan['cell'],self.run.snapshot())
        self.enter_interior(pocket);self.check('trial permanently wakes the separate regional pocket door',self.private('s_site')==pocket['interior_site']);self.leave_interior()

    def wave(self):
        plan=next(p for p in self.plans() if p['has_wave'] and p['area']==1)
        self.go_plan(plan);p=self.run.snapshot()['spots']['npc'];self.wait_normal();self.nav(p[0]*16+8,p[1]*16+14)
        self.run.keys([],10);site=self.private('r_wave_site')
        view=self.run.snapshot();anchor=view['spots']['cache'] if view['spots']['flags']['cache'] else view['spots']['npc']
        def anchored_prizes():
            prizes=[]
            for i in range(1,96):
                actor=P.actor(self.c,i)
                if actor['kind']==6 and actor['type']==22 and (actor['x'],actor['y'])==(anchor[0]*16+8,anchor[1]*16+14):
                    prizes.append(actor|dict(item=P.r8(self.c,P.sym('gActors')+i*64+48)))
            return prizes
        self.check('real field wave uses regional persistent identity',site==132)
        before_seen=list(self.read(P.sym('gLegacyInventory')+self.run.abi['inventory_seen'],16))
        self.fight(lambda:self.completed(site),limit=2400,owned=True)
        self.run.keys([],8);first_prizes=anchored_prizes()
        self.check('first actual field wave grants persistent first-clear',self.completed(site),self.run.snapshot());self.run.image('field-wave-first-clear')
        after_seen=list(self.read(P.sym('gLegacyInventory')+self.run.abi['inventory_seen'],16))
        self.check('first field prize goes directly into inventory',not first_prizes and not self.byte('gold_owned') and after_seen!=before_seen and self.run.snapshot()['text'],
                   dict(anchor=anchor,prizes=first_prizes,seen_before=before_seen,seen_after=after_seen))
        self.run.dismiss();self.run.keys([],3);self.run.dismiss()
        self.stage_log.append(dict(kind='field first-clear source fact',site=site,first_clear=self.completed(site),wave=self.run.u16('gHandoffState',self.run.abi['handoff_wave']+site*2),prizes=first_prizes))
        self.go_plan(plan);self.wait_normal();v=self.run.snapshot();p=v['spots']['npc'];self.nav(p[0]*16+8,p[1]*16+14)
        self.run.keys([],200);before=self.run.u16('gHandoffState',self.run.abi['handoff_wave']+site*2)
        self.fight(lambda:self.run.u16('gHandoffState',self.run.abi['handoff_wave']+site*2)>before,limit=2400,owned=True)
        after=self.run.u16('gHandoffState',self.run.abi['handoff_wave']+site*2)
        self.check('field endless waves resume and escalate on revisit',after>before and self.completed(site),dict(before=before,after=after))
        self.run.keys([],8)
        self.check('second field wave cannot repeat first-clear reward',not anchored_prizes() and not self.byte('gold_owned') and not self.run.snapshot()['text'],
                   dict(anchor=anchor,prizes=anchored_prizes(),state=self.run.snapshot()))

        def fleet():
            return bool(P.r32(self.c,P.sym('gHandoffState')+self.pair_abi['food_mask']) &
                        (1<<self.pair_abi['fleet_bit']))
        def active_wave():
            return self.run.u16('gHandoffState',self.run.abi['handoff_wave']+site*2)
        self.check('second clear leads to wave three without Fleet',active_wave()==3 and not fleet())
        for n in range(3,6):
            self.run.dismiss()
            result=self.fight(lambda:active_wave()>n,limit=2400,owned=True)
            self.run.keys([],4)
            self.check('Fleet after field clear '+str(n),result and active_wave()==n+1 and fleet()==(n==5),
                       dict(next_wave=active_wave(),fleet=fleet()))
            if n==5:self.run.keys([],50)  # Capture the full Fleet message.
            self.run.image('field-wave-clear-'+str(n))

    def save(self):
        super().save()
        path=self.out/'report.json';report=json.loads(path.read_text())
        report.update(method=__doc__,input_method='Actual mGBA controls produce effects. Listed title seed, navigation, ordinary room-load requests and tool/card ownership and trader eligibility are fixtures; no completion, enemy, terrain, clock or video assignments.',private_pair_abi=self.pair_abi)
        path.write_text(json.dumps(report,indent=2)+'\n')


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--bundle',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--seed',type=lambda s:int(s,0),default=0xb4a7)
    ap.add_argument('--suite',choices=('fusions','gold','memory','portal','wave'),default='fusions')
    args=ap.parse_args();r=Pairs(args.bundle,args.out)
    try:
        r.start(args.seed);r.tools()
        if args.suite=='fusions':r.green();r.blue();r.gold()
        else:getattr(r,args.suite)()
        r.scope_complete=all(c['passed'] for c in r.checks)
    except Exception as exc:r.errors.append(str(exc));raise
    finally:r.save()
    raise SystemExit(0 if r.scope_complete else 1)

if __name__=='__main__':main()
