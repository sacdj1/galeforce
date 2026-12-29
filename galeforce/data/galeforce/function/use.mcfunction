# runs every tick while right click is held: only the first one counts
advancement revoke @s only galeforce:use
execute if score @s gf.hold matches 1.. run return run scoreboard players set @s gf.hold 2
scoreboard players set @s gf.hold 2
execute at @s run function galeforce:press
