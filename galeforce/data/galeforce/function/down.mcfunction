function galeforce:power
scoreboard players set @s gf.go 2
particle minecraft:gust_emitter_small ~ ~2 ~
playsound minecraft:entity.wind_charge.wind_burst player @a ~ ~ ~ 1 0.7
