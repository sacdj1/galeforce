scoreboard players set @s gf.b8 0
execute if score @s gf.tmp matches 8.. run scoreboard players set @s gf.b8 1
execute if score @s gf.tmp matches 8.. run scoreboard players remove @s gf.tmp 8
scoreboard players set @s gf.b4 0
execute if score @s gf.tmp matches 4.. run scoreboard players set @s gf.b4 1
execute if score @s gf.tmp matches 4.. run scoreboard players remove @s gf.tmp 4
scoreboard players set @s gf.b2 0
execute if score @s gf.tmp matches 2.. run scoreboard players set @s gf.b2 1
execute if score @s gf.tmp matches 2.. run scoreboard players remove @s gf.tmp 2
scoreboard players set @s gf.b1 0
execute if score @s gf.tmp matches 1.. run scoreboard players set @s gf.b1 1
execute if score @s gf.tmp matches 1.. run scoreboard players remove @s gf.tmp 1
