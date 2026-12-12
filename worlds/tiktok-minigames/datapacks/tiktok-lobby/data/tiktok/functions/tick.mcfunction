# join pads (only in the lobby, state 0)
execute if score #state tt_state matches 0 as @a at @s if block ~ ~-1 ~ minecraft:red_concrete unless entity @s[team=red] run function tiktok:join_red
execute if score #state tt_state matches 0 as @a at @s if block ~ ~-1 ~ minecraft:lime_concrete unless entity @s[team=green] run function tiktok:join_green
execute if score #state tt_state matches 1 run function tiktok:guess/choose_tick
execute if score #state tt_state matches 2 run function tiktok:guess/play_tick
