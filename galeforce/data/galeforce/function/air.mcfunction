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
