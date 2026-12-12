# the chooser broke this block: restore it at once and take it as the secret choice
execute if score #set tt_vars matches 0 run setblock -3 130 -4 minecraft:diamond_block
execute if score #set tt_vars matches 1 run setblock -3 130 -4 minecraft:coal_block
execute if score #set tt_vars matches 2 run setblock -3 130 -4 minecraft:dirt
execute if score #set tt_vars matches 3 run setblock -3 130 -4 minecraft:crying_obsidian
execute as @a[team=red,tag=tt_choosing,tag=!tt_picked,limit=1] run scoreboard players operation @s tt_hov = r3 tt_tile
execute as @a[team=red,tag=tt_choosing,tag=!tt_picked,limit=1] run function tiktok:guess/pick_do
