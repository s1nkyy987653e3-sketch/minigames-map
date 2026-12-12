# the chooser broke this block: restore it at once and take it as the secret choice
execute if score #set tt_vars matches 0 run setblock 3 130 0 minecraft:bookshelf
execute if score #set tt_vars matches 1 run setblock 3 130 0 minecraft:netherrack
execute if score #set tt_vars matches 2 run setblock 3 130 0 minecraft:mycelium
execute if score #set tt_vars matches 3 run setblock 3 130 0 minecraft:basalt
execute as @a[team=green,tag=tt_choosing,tag=!tt_picked,limit=1] run scoreboard players operation @s tt_hov = g7 tt_tile
execute as @a[team=green,tag=tt_choosing,tag=!tt_picked,limit=1] run function tiktok:guess/pick_do
