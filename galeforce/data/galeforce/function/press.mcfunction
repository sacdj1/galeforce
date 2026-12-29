execute unless items entity @s weapon.mainhand minecraft:mace[minecraft:enchantments~[{enchantments:["galeforce:updraft", "galeforce:downburst"]}]] run return 0
execute if entity @s[gamemode=spectator] run return 0
execute if score @s gf.cd matches 1.. run return 0
# 1 = launch, 2 = slam. Close to the ground still counts as a launch
scoreboard players set @s gf.dir 2
execute if entity @s[nbt={OnGround:1b}] run scoreboard players set @s gf.dir 1
scoreboard players operation @s gf.steps = #height gf.cfg
execute if score @s gf.dir matches 2 if score @s gf.steps matches 1.. positioned ~ ~-0.5 ~ run function galeforce:ground
# a double click right after launching does nothing
execute if score @s gf.dir matches 1 if score @s gf.air matches 1..9 run return 0
execute if score @s gf.dir matches 1 if score #boost gf.cfg matches 0 run return 0
execute if score @s gf.dir matches 1 unless items entity @s weapon.mainhand minecraft:mace[minecraft:enchantments~[{enchantments:"galeforce:updraft"}]] run return 0
execute if score @s gf.dir matches 2 unless items entity @s weapon.mainhand minecraft:mace[minecraft:enchantments~[{enchantments:"galeforce:downburst"}]] run return 0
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
