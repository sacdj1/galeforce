from srv import *
PACK=os.environ.get('GALE_PACK') or os.path.expanduser('~/Desktop/datapcks/galeforce project/galeforce')
v=sys.argv[1]; PART=sys.argv[2]; s=Srv(v,'vault',26480+['26.2','26.3','26.4.1'].index(v),[PACK]); c=s.c; n=0; bad=[]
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
    def fly(s,vy,maxt=200):
        "client physics until landing on y=-60; returns peak height"
        top=s.pos[1]
        for _ in range(maxt):
            x,y,z=s.pos; y+=vy; vy=(vy-.08)*.98; g=y<=-60
            s.pos=(x,max(y,-60.),z); s.move(g); top=max(top,s.pos[1]); time.sleep(.05)
            if g: break
        return top+60
b0=Bot; import srv; srv.Bot=P
b=s.join('tester'); c('gamemode survival tester','effect give tester saturation infinite 0 true','tp tester 0.5 -60 0.5',w=.5)

KIND={'orange':('false','reward','trial_key'),'cyan':('true','reward_ominous','ominous_trial_key')}
spots=[(x,y,z) for x in range(-2,3) for z in range(-2,3) for y in(-60,-58) if max(abs(x),abs(z))==2]
c('tp tester 0.5 -60 0.5','function galeforce:menu/save {boost:1,up:6,down:6,height:3,cooldown:0,cost:1,updraft_chance:9,downburst_chance:9}',w=.3)
for k,(om,tb,key) in KIND.items():
    V='vault[ominous=%s]{config:{loot_table:"minecraft:chests/trial_chambers/%s",key_item:{id:"minecraft:%s",count:1}}}'%(om,tb,key)
    c('kill @e[type=item]','clear tester',f'item replace entity tester weapon.mainhand with {key} 64',*[f'setblock {x} {y} {z} air' for x,y,z in spots],w=.2)
    c(*[f'setblock {x} {y} {z} {V}' for x,y,z in spots],w=1.8)
    for x,y,z in spots: b.use_on(x,y,z); b.move(True); time.sleep(.05)
    time.sleep(7); o=c('execute as @e[type=item] run data get entity @s Item',w=1)+c('data get entity tester Inventory',w=.4)
    got={e:o.count(f'"galeforce:{e}": 1') for e in('updraft','downburst')}; want={'updraft':32*(k=='orange'),'downburst':32*(k=='cyan')}
    t(f'{k} vaults',got==want,got); print(v,k,'32 vaults at 100%:',got)
print(f'## vaults {v}: {n-len(bad)}/{n} passed',bad); s.stop()
