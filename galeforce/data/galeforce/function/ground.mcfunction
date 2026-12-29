# looks down half a block at a time, under the middle and the corners of the player
execute unless block ~ ~ ~ #galeforce:passable run return run scoreboard players set @s gf.dir 1
execute unless block ~0.3 ~ ~0.3 #galeforce:passable run return run scoreboard players set @s gf.dir 1
execute unless block ~0.3 ~ ~-0.3 #galeforce:passable run return run scoreboard players set @s gf.dir 1
execute unless block ~-0.3 ~ ~0.3 #galeforce:passable run return run scoreboard players set @s gf.dir 1
execute unless block ~-0.3 ~ ~-0.3 #galeforce:passable run return run scoreboard players set @s gf.dir 1
scoreboard players remove @s gf.steps 1
execute if score @s gf.steps matches 1.. positioned ~ ~-0.5 ~ run function galeforce:ground
