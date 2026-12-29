execute as @a unless score @s gf.hello matches 1 run function galeforce:welcome
execute as @a[scores={gf.hold=1..}] run function galeforce:hold
execute as @a[scores={gf.air=1..}] run function galeforce:air
scoreboard players remove @a[scores={gf.cd=1..}] gf.cd 1
# enchantment was removed (grindstone): make it a normal mace again
execute as @a if items entity @s weapon.mainhand minecraft:mace[minecraft:consumable={consume_seconds:72001f,animation:"none",has_consume_particles:false}] unless items entity @s weapon.mainhand minecraft:mace[minecraft:enchantments~[{enchantments:["galeforce:updraft", "galeforce:downburst"]}]] run item modify entity @s weapon.mainhand galeforce:unclickable
