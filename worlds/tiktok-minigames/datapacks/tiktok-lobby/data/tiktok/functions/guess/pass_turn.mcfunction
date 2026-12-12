clear @s minecraft:netherite_pickaxe
clear @s minecraft:netherite_axe
clear @s minecraft:netherite_shovel
tag @s remove tt_mover
execute if entity @s[team=red] run function tiktok:guess/to_green
execute if entity @s[team=green] run function tiktok:guess/to_red
