from srv import *
PACK=os.environ.get('GALE_PACK') or os.path.expanduser('~/Desktop/datapcks/galeforce project/galeforce')
v=sys.argv[1]; PART=sys.argv[2]; s=Srv(v,'gale-'+PART,26440+10*'abcd'.index(PART)+['26.2','26.3','26.4.1'].index(v),[PACK]); c=s.c; n=0; bad=[]
def t(name,ok,o=''):
    global n; n+=1
    if not ok: bad.append(name+' :: '+str(o).strip()[-300:].replace('\n',' | '))
def lp(b):
    if b[0]==0: return (0.,0.,0.)
    buf=b[0]|b[1]<<8|struct.unpack('>I',b[2:6])[0]<<16; sc=buf&3
    if buf&4: sc|=rv(b,6)[0]<<2
    return tuple((min(buf>>k&32767,32766)*2/32766-1)*sc for k in(3,18,33))
class P(Bot):
    m=(); 
    def on(s,n,b):
        if s.state=='play' and n=='player_position' and s.pos:
            _,i=rv(b,0); f=struct.unpack('>i',b[i+56:i+60])[0]; xyz=struct.unpack('>3d',b[i:i+24]); b=b[:i]+struct.pack('>3d',*[q+(p if f>>k&1 else 0) for k,(q,p) in enumerate(zip(xyz,s.pos))])+b[i+24:]
        if s.state=='play' and n in('set_entity_motion','add_entity_motion'):
            i,j=rv(b,0)
            if i==s.eid: s.m=s.m+((n,lp(b[j:])),)
        super().on(n,b)
    def rel(s): s.seq+=1; s.send('player_action',vi(5 if s.v=='26.2' else 6)+b'\0'*8+b'\0'+vi(s.seq))
    def fly(s,vy,maxt=200,freeze=None,hover=None):
        "client physics until landing on y=-60; returns peak height"
        top=s.pos[1]
        for _ in range(maxt):
            if _==freeze: time.sleep(1.5)
            x,y,z=s.pos; y+=vy; vy=(vy-.08)*.98; g=y<=-60
            if g and hover: s.pos=(x,-60+hover,z); s.move(False); time.sleep(.3)
            s.pos=(x,max(y,-60.),z); s.move(g); top=max(top,s.pos[1]); time.sleep(.05)
            if g: break
        return top+60
b0=Bot; import srv; srv.Bot=P
b=s.join('tester'); time.sleep(1); MSG=lambda: sum('Galeforce' in x and 'modrinth.com/user/sacdj' in x and 'Loaded!' in x for _,x in b.pop()); k=MSG(); t('welcome message once on first join',k==1,k); time.sleep(.5); k=MSG(); t('welcome not repeated',k==0,k); c('reload',w=2.5); k=MSG(); t('message on reload',k==1,k); c('gamemode survival tester','effect give tester saturation infinite 0 true','tp tester 0.5 -60 0.5',w=.5)
def count(i): 
    m=re.search(r'(\d+)',c(f'clear tester {i} 0',w=.12).split('ound')[-1] or ''); return int(m[1]) if m else 0
def hp(): m=re.search(r'data: ([\d.]+)f',c('data get entity tester Health',w=.2)); return m and float(m[1])
def give(l,d=None):
    d=l if d is None else d; e=','.join(f'"galeforce:{k}":{x}' for k,x in(('updraft',l),('downburst',d)) if x)
    c(f'item replace entity tester weapon.mainhand with mace[enchantments={{{e}}}]',w=.4)
def click(p=0,hold=.12):
    b.rot=(0.,float(p)); b.move(b.pos[1]<=-60); time.sleep(.08); b.m=(); b.use(); time.sleep(hold); b.rel(); time.sleep(.17); return b.m[-1:]
def ground():
    c('tp tester 0.5 -60 0.5',w=.15)
    for _ in range(3): b.move(True); time.sleep(.05)
def air(h=30): c(f'tp tester 0.5 {-60+h} 0.5',w=.15); b.move(False); time.sleep(.05)
give(1); t('component applied',str(c('data get entity tester SelectedItem',w=.3)).count('consumable'),c('data get entity tester SelectedItem',w=.3))
c('give tester wind_charge 10',w=.3); t('has 10',count('wind_charge')==10,count('wind_charge'))
if PART=='a':
    V={}
    for l in(1,2,3):
        give(l); c('give tester wind_charge 40'); 
        for p in(-90,-47,0,33,71,90):
            for d in('up','down'):
                c('scoreboard players set tester gf.air 0',w=.02); ground() if d=='up' else air(); q0=count('wind_charge'); m=click(p); q=count('wind_charge')
                V.setdefault((l,d),[]).append(m[0][1][1] if m else 0)
                t(f'L{l} pitch{p} {d}',len(m)==1 and (m[0][1][1]>0)==(d=='up') and abs(m[0][1][0])+abs(m[0][1][2])<.02,m); t(f'L{l} pitch{p} {d} cost 1',q0-q==1,(q0,q))
    for k,x in V.items(): print(v,k,'speed %.2f..%.2f'%(min(x),max(x))); t(f'{k} same speed at every pitch',max(x)-min(x)<.12,x)
    for d in('up','down'): t(d+' grows with level',abs(V[1,d][2])<abs(V[2,d][2])<abs(V[3,d][2]),V)
    print(v,'dead?',b.dead)
if PART=='d':
    c('give tester stick'); give(1); c('give tester wind_charge 64')
    for l in(1,2,3):
        give(l); c('give tester wind_charge 10'); ground(); time.sleep(1.2); h0=hp(); m=click(-20); a0=c('attribute tester minecraft:fall_damage_multiplier get',w=.1); pk=b.fly(m[0][1][1]); time.sleep(.3); print(v,f'L{l} peak {pk:.1f} blocks, hp {h0}->{hp()}'); t(f'L{l} no fall damage',hp()>=h0,(hp(),a0,m))
        time.sleep(.8); t('modifier gone after landing','launch' not in c('data get entity tester attributes',w=.3))
if PART=='d':
    # lag: the client only leaves the ground 1.5 s after the server launched it
    give(3); ground(); time.sleep(.5); h0=hp(); m=click(-20); [(b.move(True),time.sleep(.05)) for _ in range(30)]; b.fly(m[0][1][1]); time.sleep(.3); t('late launch: no fall damage',hp()>=h0,(h0,hp()))
    time.sleep(.8); t('late launch: fall damage back on',' 1.0' in c('attribute tester minecraft:fall_damage_multiplier get',w=.15))
    for hv in(.3,.9,1.4):
        c('effect give tester instant_health 1 5',w=.4); ground(); time.sleep(.6); h0=hp(); m=click(-20); b.fly(m[0][1][1],hover=hv); time.sleep(.3); t(f'server lands first ({hv} blocks early): no fall damage',hp()>=h0,(h0,hp()))
        time.sleep(.8)
    for fr in(2,8):
        c('effect give tester instant_health 1 5',w=.4); ground(); time.sleep(.6); h0=hp(); m=click(-20); b.fly(m[0][1][1],freeze=fr); time.sleep(.3); t(f'frozen {fr} ticks into launch: no fall damage',hp()>=h0,(h0,hp()))
        time.sleep(.8); t(f'frozen {fr}: fall damage back on',' 1.0' in c('attribute tester minecraft:fall_damage_multiplier get',w=.15))
if PART=='b':
    vy=lambda m:m[0][1][1] if m else 0
    # normal fall damage is back afterwards; slam from launch is safe
    air(12); b.fly(0); time.sleep(.3); t('ordinary fall still hurts',(hp() or 0)<20,hp()); c('effect give tester instant_health 1 5',w=.6)
    # holding
    ground(); q0=count('wind_charge'); m=click(0,1.5); t('holding = one launch',len(m)==1 and m[0][1][1]<1.6 and q0-count('wind_charge')==1,m)
    # empty
    c('clear tester wind_charge',w=.3); ground(); b.pop(); m=click(); t('no charges = no launch',not m,m); t('empty message',any('wind charges' in x[1] for x in b.txt),b.txt)
    c('gamemode creative tester',w=.3); m=click(); t('creative is free',len(m)==1,m); c('gamemode survival tester',w=.3)
    # plain mace, offhand, grindstone
    c('give tester wind_charge 5','item replace entity tester weapon.mainhand with mace',w=.4); ground(); m=click(); t('plain mace does nothing',not m and count('wind_charge')==5,m)
    c('item replace entity tester weapon.mainhand with air','item replace entity tester weapon.offhand with mace[enchantments={"galeforce:updraft":1,"galeforce:downburst":1},consumable={consume_seconds:72001f,animation:"none",has_consume_particles:false}]',w=.4); b.use(1); time.sleep(.3); b.rel(); t('offhand does nothing',count('wind_charge')==5); c('item replace entity tester weapon.offhand with air')
    give(1); c('item modify entity tester weapon.mainhand {function:"minecraft:set_enchantments",type:"minecraft:set_enchantments",enchantments:{"galeforce:updraft":0,"galeforce:downburst":0}}',w=.5); o=c('data get entity tester SelectedItem',w=.3); t('grindstoned mace is normal','consumable' not in o and 'mace' in o,o)
    [t(f'/enchant {k}',n_ in c(f'enchant tester galeforce:{k} 3',w=.3)) for k,n_ in(('updraft','Updraft'),('downburst','Downburst'))]
    # launch or slam by height above ground
    c('gamemode survival tester','give tester wind_charge 60'); give(1); vy=lambda m:m[0][1][1] if m else 0
    def reset(): c('scoreboard players set tester gf.air 0','scoreboard players set tester gf.cd 0',w=.1)
    def at(h): reset(); air(h); return vy(click())
    cfg=lambda k,x: c(f'scoreboard players set #{k} gf.cfg {x}',w=.1)
    for h,up in((.6,1),(1.25,1),(1.4,1),(2.2,0),(4,0)): y=at(h); t(f'default: {h} blocks up -> '+('launch' if up else 'slam'),(y>.7) if up else y<-1.2,y)
    cfg('height',0); y=at(.6); o=c('scoreboard players get tester gf.dir',w=.1); t('height 0: hop slams',' has 2 ' in o and (y<-1.2 or v=='26.2'),(y,o)); cfg('height',10); y=at(4.5); t('height 5: 4.5 launches',y>.7,y); y=at(6); t('height 5: 6 slams',y<-1.2,y); cfg('height',3)
    reset(); ground(); q0=count('wind_charge'); b.m=(); b.use(); time.sleep(.1); b.rel(); time.sleep(.15); y=vy(b.m); b.m=(); b.use(); time.sleep(.1); b.rel(); time.sleep(.15); m=b.m; t('double click after launch is ignored and free',y>.7 and not m and q0-count('wind_charge')==1,(y,m))
    c('setblock 0 -60 0 short_grass'); y=at(2.3); t('grass is not ground',y<-1.2,y); c('setblock 0 -60 0 air')
    # one enchantment only, and mixed levels
    for u,d in((2,0),(0,2),(3,1),(1,3)):
        give(u,d); reset(); ground(); q0=count('wind_charge'); a=vy(click()); e=at(30); used=q0-count('wind_charge'); wu=1+.3*(u-1)-.08 if u else 0; wd=-(1.5+.5*(d-1)) if d else 0
        t(f'updraft {u} downburst {d}',abs(a-wu)<.12 and abs(e-wd)<.2 and used==bool(u)+bool(d),(a,e,used)); print(v,f'updraft {u} downburst {d}: up {a:.2f} down {e:.2f} charges {used}')
    give(1)
    # menu
    def trig(n=''):
        n=str(n); b.seen.discard(('play','show_dialog')); f='galeforce:menu' if not n else 'galeforce:menu/reset' if n=='2' else 'galeforce:menu/save {'+','.join(f'{k}:{x}' for k,x in zip(('boost','up','down','height','cooldown','cost','updraft_chance','downburst_chance'),(n[1:]+'54')[:8] if len(n)==7 else n[1:]))+'}'
        b.cmd('function '+f); time.sleep(.25); return ('play','show_dialog') in b.seen
    def get(k):
        o=c(f'scoreboard players get #{k} gf.cfg',w=.12); T0=time.time()
        while not (m:=re.search(rf'#{k} has (-?\d+)',o)) and time.time()-T0<10: time.sleep(.1); o+=c('',w=.05)
        return int(m[1])
    trig(1111111); t('menu and save closed to non operators',not trig() and get('height')==3 and get('up')==10)
    c('op tester',w=.25); t('menu opens for operators',trig()); t('opens again',trig())
    ALL=lambda: [get(k) for k in('boost','up','down','height','cooldown','cost')]
    trig(1197531); t('save sets every option',ALL()==[1,15,11,5,20,1],ALL()); t('no dialog after save',('play','show_dialog') not in b.seen); trig(1000000); t('save lowest',ALL()==[0,1,1,0,0,0],ALL())
    trig(); o=c('data get storage galeforce:menu up[0]','data get storage galeforce:menu up[1]',w=.2); t('current choice marked',o.count('initial')==1,o); print(re.findall(r'display: "(.*?)"',c('data get storage galeforce:menu up','data get storage galeforce:menu down',w=.2)))
    b.cmd('function galeforce:menu/save {boost:77,up:77,down:77,height:77,cooldown:77,cost:77,updraft_chance:77,downburst_chance:77}'); time.sleep(.2); t('garbage ignored',(1,ALL()==[0,1,1,0,0,0])[1])
    trig(1066301); reset(); ground(); q0=count('wind_charge'); m=click(); t('boost off: no launch, no cost',not m and count('wind_charge')==q0,m); y=at(20); t('boost off: slam still works',y<-1.2,y)
    trig(1196301)
    for l in(1,3):
        give(l); q0=count('wind_charge'); air(60); ys=[vy(click(hold=.06)) for _ in range(5)]; cap=1.5+.5*(l-1); print(v,f'L{l} slam spam',[round(z,2) for z in ys],'charges',q0-count('wind_charge')); t(f'L{l} slam spam stays at the cap',abs(ys[0]+cap)<.2 and min(ys)>-cap-.2 and q0-count('wind_charge')==sum(z!=0 for z in ys),ys)
    give(1); trig(1196301); reset(); ground(); y=vy(click()); t('150% launch',1.3<y<1.55,y); cfg('up',5); reset(); ground(); y=vy(click()); t('50% launch',.3<y<.55,y); cfg('down',5); y=at(20); t('50% slam weaker',-1.5<y<-.6,y)
    cfg('cooldown',60); reset(); ground(); y=vy(click()); air(20); m=click(); t('cooldown blocks',y>0 and not m,m); time.sleep(3); air(30); m=click(); t('cooldown ends',vy(m)<0,m)
    cfg('cooldown',0); cfg('cost',3); reset(); ground(); q0=count('wind_charge'); click(); t('cost 3',q0-count('wind_charge')==3); c('clear tester wind_charge','give tester wind_charge 2'); reset(); ground(); m=click(); t('2 of 3 charges: nothing',not m and count('wind_charge')==2,m)
    trig(2); t('reset',ALL()==[1,10,10,3,0,1],ALL())
    o=c('data get storage galeforce:menu save',w=.15); t('save button command','function galeforce:menu/save {boost:$(boost),' in o,o); c('deop tester',w=.25); t('operator removed: closed',not trig()); t('no trigger left','trigger' not in c('scoreboard objectives list',w=.15) and 'galeforce' not in c('scoreboard objectives list',w=.15))
if PART=='c':
    def trig(n=''):
        n=str(n); b.seen.discard(('play','show_dialog')); f='galeforce:menu' if not n else 'galeforce:menu/reset' if n=='2' else 'galeforce:menu/save {'+','.join(f'{k}:{x}' for k,x in zip(('boost','up','down','height','cooldown','cost','updraft_chance','downburst_chance'),(n[1:]+'54')[:8] if len(n)==7 else n[1:]))+'}'
        b.cmd('function '+f); time.sleep(.25); return ('play','show_dialog') in b.seen
    def get(k):
        o=c(f'scoreboard players get #{k} gf.cfg',w=.12); T0=time.time()
        while not (m:=re.search(rf'#{k} has (-?\d+)',o)) and time.time()-T0<10: time.sleep(.1); o+=c('',w=.05)
        return int(m[1])
    # sources: only trial chamber vaults
    give(1)
    for tag,exp in(('in_enchanting_table',0),('on_random_loot',0),('tradeable',0),('non_treasure',0),('on_traded_equipment',0),('on_mob_spawn_equipment',0),('treasure',1)):
        o=c(f'execute if items entity tester weapon.mainhand mace[enchantments~[{{enchantments:"#minecraft:{tag}"}}]]',w=.15); t(f'tag {tag}={exp}',('passed' if exp else 'failed') in o,o)
    c('gamerule max_command_sequence_length 1000000','forceload add 64 64',w=.4)
    def roll(table,N=2000):
        c('kill @e[type=item]',w=.2); o=s.c(*[f'loot spawn 72 -58 72 loot minecraft:chests/trial_chambers/{table}']*N,'say rolled',w=.2); T1=time.time()
        while 'rolled' not in o and time.time()-T1<20: time.sleep(.1); o+=c('',w=.05)
        time.sleep(.3); r=[]
        for q in('','minecraft:wind_burst','galeforce:updraft','galeforce:downburst'):
            f=f',nbt={{Item:{{id:"minecraft:enchanted_book",components:{{"minecraft:stored_enchantments":{{"{q}":1}}}}}}}}' if q else ''
            o=c(f'execute if entity @e[type=item,x=72,y=-60,z=72,distance=..12{f}]',w=.1); T0=time.time()
            while not (k:=re.search(r'Count: (\d+)|Test failed',o)) and time.time()-T0<15: time.sleep(.1); o+=c('',w=.05)
            assert k,o; r.append(int(k[1] or 0))
        c('kill @e[type=item]',w=.2); return r
    CHN=lambda: [get('updraft_chance'),get('downburst_chance')]
    t('default chances',CHN()==[8,5],CHN())
    n_=roll('reward',1500); o_=roll('reward_ominous',1500); print(v,'x1500 [all, wind burst, updraft, downburst] orange',n_,'cyan',o_,'(expected updraft ~120, downburst ~75)')
    t('orange vault: updraft 8%, no downburst',78<n_[2]<162 and n_[3]==0,n_); t('cyan vault: downburst 5%, no updraft',45<o_[3]<107 and o_[2]==0 and o_[1]>40,o_)
    time.sleep(2); c('op tester',w=.4); trig(111111199); time.sleep(.5); t('menu sets chances',CHN()==[100,100],CHN()); n_=roll('reward',100); o_=roll('reward_ominous',100); t('100% applies at once',n_[2]==100 and o_[3]==100,(n_,o_))
    trig(111111100); n_=roll('reward',200); o_=roll('reward_ominous',200); t('0% = never',CHN()==[0,0] and n_[2]==0 and o_[3]==0 and n_[0]>200 and o_[0]>200,(n_,o_)); trig(2); t('reset chances',CHN()==[8,5],CHN()); c('deop tester',w=.2)
print(v,PART,'not run:',*sorted(s.fns-s.covered()-{'galeforce:load'}))
t('still connected',not b.dead,b.dead)
e=[l for l in open(s.lf) if ('ERROR' in l or 'WARN' in l) and re.search('gale|parse|Couldn|Failed',l)]; t('no log errors',not e,e)
print(f'## galeforce {v} part {PART}: {n-len(bad)}/{n} passed'); [print('  FAIL',q) for q in bad]; s.stop()
