# gf.tmp = tenths of slam power missing to reach the cap at the current fall speed
execute store result score @s gf.lvl run data get entity @s SelectedItem.components."minecraft:enchantments"."galeforce:downburst"
scoreboard players set @s gf.unit 50
scoreboard players operation @s gf.unit *= @s gf.lvl
scoreboard players add @s gf.unit 100
execute store result score @s gf.vy run data get entity @s Motion[1] 1000
scoreboard players operation @s gf.tmp = #down gf.cfg
scoreboard players operation @s gf.tmp *= @s gf.unit
scoreboard players operation @s gf.tmp += @s gf.vy
scoreboard players operation @s gf.steps = @s gf.unit
scoreboard players operation @s gf.steps /= #2 gf.cfg
scoreboard players operation @s gf.tmp += @s gf.steps
scoreboard players operation @s gf.tmp /= @s gf.unit
execute if score @s gf.tmp matches 16.. run scoreboard players set @s gf.tmp 15
