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
