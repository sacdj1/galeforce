# moved at least half a block up or down since the launch
execute store result score @s gf.steps run data get entity @s Pos[1] 10
scoreboard players operation @s gf.steps -= @s gf.y
execute unless score @s gf.steps matches -4..4 run scoreboard players set @s gf.left 1
