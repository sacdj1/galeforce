"""Generates the Galeforce datapack into ./galeforce and zips it."""
import json,math,os,shutil,zipfile
H=os.path.dirname(os.path.abspath(__file__)); R=H+'/galeforce'; VERSION='1.0'
UP=(1.0,0.3)      # upward speed: level 1, extra per level
DOWN=(1.5,0.5)    # downward speed: level 1, extra per level
STEP=20           # degrees of pitch covered by each impulse entry
png=open(H+'/icon.png','rb').read()  # sacdj's 32x32 icon
shutil.rmtree(R,ignore_errors=True)
def w(p,s):
    p=R+'/'+p; os.makedirs(os.path.dirname(p),exist_ok=True)
    open(p,'w').write(s if isinstance(s,str) else json.dumps(s,indent=2)+'\n')
def fn(n,s): w(f'data/galeforce/function/{n}.mcfunction',s.strip()+'\n')
w('pack.mcmeta',{'pack':{'description':'Galeforce: right click your mace to ride the wind','min_format':[107,1],'max_format':129}})
if png: open(R+'/pack.png','wb').write(png)

# --- enchantment -----------------------------------------------------------
# 26.2 calls the condition key "condition", 26.3+ calls it "type": send both.
def score(**k): return {'condition':'minecraft:entity_scores','type':'minecraft:entity_scores','entity':'this','scores':k}
def impulse(go,sign,speed,c,bit):
    # power is 1..15 (10%..150%), sent as bits because effects cannot read scores
    # apply_impulse is relative to the view, so aim it straight up for this pitch
    t=math.radians(c)
    return {'requirements':score(**{'gf.go':go,'gf.pitch':{'min':c-STEP//2,'max':c+STEP//2-1 if c<80 else 90},f'gf.b{bit}':1}),
        'effect':{'type':'minecraft:apply_impulse','direction':[0.0,round(sign*math.cos(t),5),round(-sign*math.sin(t),5)],'coordinate_scale':[0.0,1.0,0.0],
            'magnitude':{'type':'minecraft:linear','base':round(speed[0]*bit/10,4),'per_level_above_first':round(speed[1]*bit/10,4)}}}
run=lambda f:{'type':'minecraft:run_function','function':'galeforce:'+f}
C=range(-80,81,STEP)
# Updraft = launch from the ground, Downburst = slam from the air. Each only reacts to its own gf.go value.
ENCH={'updraft':('Updraft',1,1,UP),'downburst':('Downburst',2,-1,DOWN)}
IDS=['galeforce:'+k for k in ENCH]
for k,(name,go,sign,speed) in ENCH.items(): w(f'data/galeforce/enchantment/{k}.json',{
    'description':{'translate':'enchantment.galeforce.'+k,'fallback':name},
    'supported_items':'#minecraft:enchantable/mace','weight':2,'max_level':3,
    'min_cost':{'base':15,'per_level_above_first':9},'max_cost':{'base':65,'per_level_above_first':9},'anvil_cost':4,'slots':['mainhand'],
    'effects':{'minecraft:tick':[{'effect':run('setup')}]+[impulse(go,sign,speed,c,b) for c in C for b in(8,4,2,1)]+[{'requirements':score(**{'gf.go':go}),'effect':run('launched')}]}})
w('data/minecraft/tags/enchantment/treasure.json',{'values':IDS})

# --- only source: trial chamber vaults ------------------------------------------
# Updraft: normal (orange) vaults. Downburst: ominous (cyan) vaults. Level 1 books, own pool,
# with the chance read from the settings when the vault is opened.
# vanilla/*.json are the untouched 26.4 tables. 26.2 reads conditions/condition and
# functions/function, 26.3+ reads condition/type and modifier/type: send both.
def both(pool):
    if c:=pool.get('condition'): c['condition']=c['type']; pool['conditions']=[c]
    return pool
for table,k in(('reward','updraft'),('reward_ominous','downburst')):
    loot=json.load(open(f'{H}/vanilla/{table}.json'))
    m={'type':'minecraft:set_enchantments','function':'minecraft:set_enchantments','enchantments':{'galeforce:'+k:1}}
    loot['pools'].append({'rolls':1,'condition':{'type':'minecraft:random_chance','chance':{'type':'minecraft:storage','storage':'galeforce:chance','path':k}},
        'entries':[{'type':'minecraft:item','name':'minecraft:book','modifier':m,'functions':[m]}]})
    for p in loot['pools']: both(p)
    w(f'data/minecraft/loot_table/chests/trial_chambers/{table}.json',loot)

# --- right click detection ---------------------------------------------------
CONS='{consume_seconds:72001f,animation:"none",has_consume_particles:false}'
mace=lambda e:f'minecraft:mace[minecraft:enchantments~[{{enchantments:{json.dumps(e)}}}]]'
GF=mace(IDS)  # either enchantment
w('data/galeforce/item_modifier/clickable.json',{'function':'minecraft:set_components','type':'minecraft:set_components','components':{
    'minecraft:consumable':{'consume_seconds':72001.0,'animation':'none','has_consume_particles':False},
    'minecraft:use_effects':{'can_sprint':True,'interact_vibrations':False,'speed_multiplier':1.0}}})
w('data/galeforce/item_modifier/unclickable.json',{'function':'minecraft:set_components','type':'minecraft:set_components','components':{'!minecraft:consumable':{},'!minecraft:use_effects':{}}})
w('data/galeforce/advancement/use.json',{'criteria':{'use':{'trigger':'minecraft:using_item','conditions':{'item':{'items':'minecraft:mace','predicates':{'minecraft:enchantments':[{'enchantments':IDS}]}}}}},'rewards':{'function':'galeforce:use'}})

# --- functions ---------------------------------------------------------------
# settings: name -> (menu label, tooltip-ish unit formatter, ten choices, index of the default)
def peak(v):
    y=0; v-=.08
    while v>0: y+=v; v=(v-.08)*.98
    return y
LV=lambda sp,x:[(sp[0]+sp[1]*l)*x/10 for l in range(3)]
PC=[1,3,5,7,8,9,10,11,13,15]
CH=[0,1,2,3,5,8,10,15,25,100]  # percent per vault
CFG={'boost':('Upward boost',lambda x:'on' if x else 'off',[0,1],1),
     'up':('Upward cap',lambda x:f'{x*10}% ('+' / '.join(f'{peak(v):.0f}' for v in LV(UP,x))+' blocks)',PC,6),        # tenths, heights for level 1/2/3
     'down':('Downward cap',lambda x:f'{x*10}% ('+' / '.join(f'{v*20:.0f}' for v in LV(DOWN,x))+' blocks/s)',PC,6),
     'height':('Minimum air height',lambda x:f'{x/2:g} blocks',[0,1,2,3,4,5,6,8,10,20],3),       # half blocks
     'cooldown':('Cooldown',lambda x:f'{x/20:g} s' if x else 'none',[0,5,10,20,30,40,60,100,140,200],0),  # ticks
     'cost':('Wind charge cost',lambda x:str(x) if x else 'free',[0,1,2,3,4,5,6,8,12,16],1),
     'updraft_chance':('Updraft book, orange vaults',lambda x:f'{x}%' if x else 'never',CH,5),
     'downburst_chance':('Downburst book, cyan vaults',lambda x:f'{x}%' if x else 'never',CH,4)}
fn('load','\n'.join([f'scoreboard objectives add gf.{o} dummy' for o in('hold','go','pitch','air','charges','dir','steps','tmp','cd','b8','b4','b2','b1','cfg','pick','lvl','vy','unit','left','y','hello')]
    +['scoreboard players set #2 gf.cfg 2']
    +[f'execute unless score #{k} gf.pick matches 0..{len(v[2])-1} run scoreboard players set #{k} gf.pick {v[3]}' for k,v in CFG.items()]+['function galeforce:menu/apply','# after /reload; new players get it from tick','execute as @a[scores={gf.hello=1}] run function galeforce:message']))
LINK='"click_event":{"action":"open_url","url":"https://modrinth.com/user/sacdj"},"hover_event":{"action":"show_text","value":"Check out all my other stuff!"}'
fn('message','tellraw @s ["",{"text":"(✔) ","bold":true,"color":"green"},{"text":"Galeforce","italic":true,"color":"aqua"},{"text":" by","color":"gold"},{"text":" sacdj ","color":"dark_purple",'+LINK+'},{"player":"sacdj",'+LINK+'}," ",{"text":"Loaded!","color":"green"}]')
fn('welcome','# once per player, the first time they are online with the pack\nscoreboard players set @s gf.hello 1\nfunction galeforce:message')
fn('tick',f'''
execute as @a unless score @s gf.hello matches 1 run function galeforce:welcome
execute as @a[scores={{gf.hold=1..}}] run function galeforce:hold
execute as @a[scores={{gf.air=1..}}] run function galeforce:air
scoreboard players remove @a[scores={{gf.cd=1..}}] gf.cd 1
# enchantment was removed (grindstone): make it a normal mace again
execute as @a if items entity @s weapon.mainhand minecraft:mace[minecraft:consumable={CONS}] unless items entity @s weapon.mainhand {GF} run item modify entity @s weapon.mainhand galeforce:unclickable
''')
fn('setup','''
# runs every tick from the enchantment while the mace is in the main hand
execute if entity @s[type=minecraft:player] unless items entity @s weapon.mainhand *[minecraft:consumable] run item modify entity @s weapon.mainhand galeforce:clickable
''')
fn('use','''
# runs every tick while right click is held: only the first one counts
advancement revoke @s only galeforce:use
execute if score @s gf.hold matches 1.. run return run scoreboard players set @s gf.hold 2
scoreboard players set @s gf.hold 2
execute at @s run function galeforce:press
''')
fn('hold','''
scoreboard players remove @s gf.hold 1
execute if score @s gf.hold matches 0 run scoreboard players set @s gf.go 0
''')
fn('press',f'''
execute unless items entity @s weapon.mainhand {GF} run return 0
execute if entity @s[gamemode=spectator] run return 0
execute if score @s gf.cd matches 1.. run return 0
# 1 = launch, 2 = slam. Close to the ground still counts as a launch
scoreboard players set @s gf.dir 2
execute if entity @s[nbt={{OnGround:1b}}] run scoreboard players set @s gf.dir 1
scoreboard players operation @s gf.steps = #height gf.cfg
execute if score @s gf.dir matches 2 if score @s gf.steps matches 1.. positioned ~ ~-0.5 ~ run function galeforce:ground
# a double click right after launching does nothing
execute if score @s gf.dir matches 1 if score @s gf.air matches 1..9 run return 0
execute if score @s gf.dir matches 1 if score #boost gf.cfg matches 0 run return 0
execute if score @s gf.dir matches 1 unless items entity @s weapon.mainhand {mace(IDS[0])} run return 0
execute if score @s gf.dir matches 2 unless items entity @s weapon.mainhand {mace(IDS[1])} run return 0
execute if score @s gf.dir matches 1 run scoreboard players operation @s gf.tmp = #up gf.cfg
# already falling as fast as the cap: nothing to do, keep the wind charge
execute if score @s gf.dir matches 2 run function galeforce:slam_power
execute if score @s gf.tmp matches ..0 run return 0
execute store result score @s gf.charges run clear @s minecraft:wind_charge 0
execute if entity @s[gamemode=!creative] if score @s gf.charges < #cost gf.cfg run return run function galeforce:empty
execute store result storage galeforce:pay count int 1 run scoreboard players get #cost gf.cfg
execute if entity @s[gamemode=!creative] if score #cost gf.cfg matches 1.. run function galeforce:pay with storage galeforce:pay
scoreboard players operation @s gf.cd = #cooldown gf.cfg
execute store result score @s gf.pitch run data get entity @s Rotation[1]
execute if score @s gf.dir matches 1 run return run function galeforce:up
function galeforce:down
''')
fn('slam_power',f'''
# gf.tmp = tenths of slam power missing to reach the cap at the current fall speed
execute store result score @s gf.lvl run data get entity @s SelectedItem.components."minecraft:enchantments"."galeforce:downburst"
scoreboard players set @s gf.unit {round(DOWN[1]*100)}
scoreboard players operation @s gf.unit *= @s gf.lvl
scoreboard players add @s gf.unit {round((DOWN[0]-DOWN[1])*100)}
execute store result score @s gf.vy run data get entity @s Motion[1] 1000
scoreboard players operation @s gf.tmp = #down gf.cfg
scoreboard players operation @s gf.tmp *= @s gf.unit
scoreboard players operation @s gf.tmp += @s gf.vy
scoreboard players operation @s gf.steps = @s gf.unit
scoreboard players operation @s gf.steps /= #2 gf.cfg
scoreboard players operation @s gf.tmp += @s gf.steps
scoreboard players operation @s gf.tmp /= @s gf.unit
execute if score @s gf.tmp matches 16.. run scoreboard players set @s gf.tmp 15
''')
fn('pay','$clear @s minecraft:wind_charge $(count)')
P='#galeforce:passable'
fn('ground',f'''
# looks down half a block at a time, under the middle and the corners of the player
execute unless block ~ ~ ~ {P} run return run scoreboard players set @s gf.dir 1
execute unless block ~0.3 ~ ~0.3 {P} run return run scoreboard players set @s gf.dir 1
execute unless block ~0.3 ~ ~-0.3 {P} run return run scoreboard players set @s gf.dir 1
execute unless block ~-0.3 ~ ~0.3 {P} run return run scoreboard players set @s gf.dir 1
execute unless block ~-0.3 ~ ~-0.3 {P} run return run scoreboard players set @s gf.dir 1
scoreboard players remove @s gf.steps 1
execute if score @s gf.steps matches 1.. positioned ~ ~-0.5 ~ run function galeforce:ground
''')
opt=lambda *a:[{'id':x,'required':False} for x in a]
w('data/galeforce/tags/block/passable.json',{'values':opt('#minecraft:air','#minecraft:replaceable','#minecraft:small_flowers','#minecraft:saplings','#minecraft:crops','#minecraft:buttons','#minecraft:pressure_plates','#minecraft:all_signs','#minecraft:banners','#minecraft:rails','#minecraft:fire','#minecraft:cave_vines')
    +opt(*['minecraft:'+x for x in('air','cave_air','void_air','water','lava','bubble_column','kelp','kelp_plant','torch','wall_torch','soul_torch','soul_wall_torch','redstone_torch','redstone_wall_torch','copper_torch','copper_wall_torch','redstone_wire','tripwire','tripwire_hook','lever','sugar_cane','sunflower','lilac','rose_bush','peony','pitcher_plant','brown_mushroom','red_mushroom','cobweb','nether_wart','sweet_berry_bush','weeping_vines','weeping_vines_plant','twisting_vines','twisting_vines_plant','spore_blossom','small_dripleaf','pink_petals','wildflowers','leaf_litter','firefly_bush','end_portal','nether_portal','light','structure_void')])})
fn('empty','''
title @s actionbar {"translate":"galeforce.empty","fallback":"Not enough wind charges","color":"gray"}
playsound minecraft:block.dispenser.fail player @s ~ ~ ~ 0.6 1.4
''')
fn('power','\n'.join(f'scoreboard players set @s gf.b{b} 0\nexecute if score @s gf.tmp matches {b}.. run scoreboard players set @s gf.b{b} 1\nexecute if score @s gf.tmp matches {b}.. run scoreboard players remove @s gf.tmp {b}' for b in(8,4,2,1)))
fn('up','''
# launching while already falling: stop the fall first
execute unless entity @s[nbt={OnGround:1b}] run tp @s ~ ~ ~
function galeforce:power
scoreboard players set @s gf.go 1
scoreboard players set @s gf.air 1
scoreboard players set @s gf.left 0
execute store result score @s gf.y run data get entity @s Pos[1] 10
# no fall damage until landing
attribute @s minecraft:fall_damage_multiplier modifier remove galeforce:launch
attribute @s minecraft:fall_damage_multiplier modifier add galeforce:launch -1 add_multiplied_total
particle minecraft:gust_emitter_small ~ ~0.1 ~
playsound minecraft:entity.wind_charge.wind_burst player @a ~ ~ ~ 1 1
''')
fn('down','''
function galeforce:power
scoreboard players set @s gf.go 2
particle minecraft:gust_emitter_small ~ ~2 ~
playsound minecraft:entity.wind_charge.wind_burst player @a ~ ~ ~ 1 0.7
''')
fn('launched','scoreboard players set @s gf.go 0')
fn('air','''
scoreboard players add @s gf.air 1
# landed: keep the protection for 10 more ticks, the server can see the landing before the player gets there
execute if score @s gf.left matches 2.. run scoreboard players add @s gf.left 1
execute if score @s gf.left matches 12.. run return run function galeforce:land
execute if score @s gf.left matches 2.. run return 0
# only a landing if the player really took off: a lagging client is still standing where it launched
execute if score @s gf.left matches 0 run function galeforce:took_off
execute unless entity @s[nbt={OnGround:1b}] run return 0
# OnGround is the server's own guess and is wrong while a client lags, so look for real ground under the feet
scoreboard players set @s gf.dir 2
scoreboard players set @s gf.steps 2
execute if score @s gf.left matches 1 at @s positioned ~ ~-0.05 ~ run function galeforce:ground
execute if score @s gf.left matches 1 if score @s gf.dir matches 1 run return run scoreboard players set @s gf.left 2
execute if score @s gf.air matches 200.. run function galeforce:land
''')
fn('took_off','''
# moved at least half a block up or down since the launch
execute store result score @s gf.steps run data get entity @s Pos[1] 10
scoreboard players operation @s gf.steps -= @s gf.y
execute unless score @s gf.steps matches -4..4 run scoreboard players set @s gf.left 1
''')
fn('land','''
scoreboard players set @s gf.air 0
attribute @s minecraft:fall_damage_multiplier modifier remove galeforce:launch
''')
# --- admin menu --------------------------------------------------------------
# operators only: /function galeforce:menu
fn('menu/save','\n'.join(f'$scoreboard players set #{k} gf.pick $({k})' for k in CFG)+'\nfunction galeforce:menu/apply\ntitle @s actionbar {"translate":"galeforce.saved","fallback":"Galeforce settings saved","color":"green"}')
fn('menu/reset','\n'.join(f'scoreboard players set #{k} gf.pick {v[3]}' for k,v in CFG.items())+'\nfunction galeforce:menu/apply\nfunction galeforce:menu')
fn('menu/apply','# turns each picked choice into its real value\n'+'\n'.join(f'execute if score #{k} gf.pick matches {n} run scoreboard players set #{k} gf.cfg {x}' for k,v in CFG.items() for n,x in enumerate(v[2]))
    +'\n# read by the vault loot tables\n'+'\n'.join(f'execute store result storage galeforce:chance {k} float 0.01 run scoreboard players get #{k}_chance gf.cfg' for k in ENCH))
snbt=lambda x:json.dumps(x)
fn('menu','\n'.join([f'data modify storage galeforce:menu {k} set value '+snbt([{'id':str(n),'display':v[1](x)} for n,x in enumerate(v[2])])+f'\nexecute store result storage galeforce:menu pick.{k} int 1 run scoreboard players get #{k} gf.pick' for k,v in CFG.items()]
    +['function galeforce:menu/mark with storage galeforce:menu pick','data modify storage galeforce:menu save set value "function galeforce:menu/save {'+','.join(f'{k}:$({k})' for k in CFG)+'}"','function galeforce:menu/show with storage galeforce:menu']))
fn('menu/mark','\n'.join(f'$data modify storage galeforce:menu {k}[$({k})].initial set value true' for k in CFG))
inputs=','.join('{type:"minecraft:single_option",key:"%s",label:"%s",width:250,options:$(%s)}'%(k,v[0],k) for k,v in CFG.items())
fn('menu/show','$dialog show @s {type:"minecraft:multi_action",title:"Galeforce settings",body:[{type:"minecraft:plain_message",contents:"Numbers are for enchantment level 1 / 2 / 3. Below the minimum air height you count as on the ground, so right click launches instead of slams.",width:250}],inputs:['+inputs+'],columns:2,pause:false,after_action:"close",'
    'actions:[{label:{text:"Save",color:"green"},width:120,action:{type:"minecraft:dynamic/run_command",template:"$(save)"}},{label:{text:"Reset to defaults",color:"red"},width:120,action:{type:"minecraft:run_command",command:"function galeforce:menu/reset"}}],exit_action:{label:"Cancel",width:120}}')
for t in('load','tick'): w(f'data/minecraft/tags/function/{t}.json',{'values':['galeforce:'+t]})
z=f'{H}/Galeforce-{VERSION}.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:
    for r,_,fs in sorted(os.walk(R)):
        for n in sorted(fs): f.write(r+'/'+n,os.path.relpath(r+'/'+n,R))
print(z)
