# the chooser broke this block: restore it at once and take it as the secret choice
execute if score #set tt_vars matches 0 run setblock 5 130 0 minecraft:obsidian
execute if score #set tt_vars matches 1 run setblock 5 130 0 minecraft:prismarine
execute if score #set tt_vars matches 2 run setblock 5 130 0 minecraft:clay
execute if score #set tt_vars matches 3 run setblock 5 130 0 minecraft:shroomlight
execute as @a[team=green,tag=tt_choosing,tag=!tt_picked,limit=1] run scoreboard players operation @s tt_hov = g6 tt_tile
execute as @a[team=green,tag=tt_choosing,tag=!tt_picked,limit=1] run function tiktok:guess/pick_do
