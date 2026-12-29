# runs every tick from the enchantment while the mace is in the main hand
execute if entity @s[type=minecraft:player] unless items entity @s weapon.mainhand *[minecraft:consumable] run item modify entity @s weapon.mainhand galeforce:clickable
