# compass right-clicked: re-aim at the click moment, then pick the block under the crosshair
advancement revoke @s only tiktok:pick_click
scoreboard players set @s tt_hit 0
scoreboard players set @s tt_hov 0
execute at @s anchored eyes positioned ^ ^ ^0.5 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^1.0 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^1.5 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^2.0 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^2.5 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^3.0 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^3.5 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^4.0 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^4.5 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^5.0 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^5.5 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^6.0 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^6.5 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^7.0 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^7.5 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^8.0 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^8.5 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^9.0 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^9.5 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^10.0 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^10.5 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^11.0 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^11.5 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute at @s anchored eyes positioned ^ ^ ^12.0 if block ~ ~ ~ #tiktok:guess_options unless score @s tt_hit matches 1 run function tiktok:guess/hit
execute if score #state tt_state matches 1 if entity @s[tag=tt_choosing,tag=!tt_picked] if score @s tt_hov matches 1.. run function tiktok:guess/pick_do
execute if score #state tt_state matches 1 if entity @s[tag=tt_choosing,tag=!tt_picked] unless score @s tt_hov matches 1.. run tellraw @s {"text":"Наведитесь на блок перед собой и нажмите ПКМ","color":"yellow"}
