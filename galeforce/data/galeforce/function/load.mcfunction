scoreboard objectives add gf.hold dummy
scoreboard objectives add gf.go dummy
scoreboard objectives add gf.pitch dummy
scoreboard objectives add gf.air dummy
scoreboard objectives add gf.charges dummy
scoreboard objectives add gf.dir dummy
scoreboard objectives add gf.steps dummy
scoreboard objectives add gf.tmp dummy
scoreboard objectives add gf.cd dummy
scoreboard objectives add gf.b8 dummy
scoreboard objectives add gf.b4 dummy
scoreboard objectives add gf.b2 dummy
scoreboard objectives add gf.b1 dummy
scoreboard objectives add gf.cfg dummy
scoreboard objectives add gf.pick dummy
scoreboard objectives add gf.lvl dummy
scoreboard objectives add gf.vy dummy
scoreboard objectives add gf.unit dummy
scoreboard objectives add gf.left dummy
scoreboard objectives add gf.y dummy
scoreboard objectives add gf.hello dummy
scoreboard players set #2 gf.cfg 2
execute unless score #boost gf.pick matches 0..1 run scoreboard players set #boost gf.pick 1
execute unless score #up gf.pick matches 0..9 run scoreboard players set #up gf.pick 6
execute unless score #down gf.pick matches 0..9 run scoreboard players set #down gf.pick 6
execute unless score #height gf.pick matches 0..9 run scoreboard players set #height gf.pick 3
execute unless score #cooldown gf.pick matches 0..9 run scoreboard players set #cooldown gf.pick 0
execute unless score #cost gf.pick matches 0..9 run scoreboard players set #cost gf.pick 1
execute unless score #updraft_chance gf.pick matches 0..9 run scoreboard players set #updraft_chance gf.pick 5
execute unless score #downburst_chance gf.pick matches 0..9 run scoreboard players set #downburst_chance gf.pick 4
function galeforce:menu/apply
# after /reload; new players get it from tick
execute as @a[scores={gf.hello=1}] run function galeforce:message
