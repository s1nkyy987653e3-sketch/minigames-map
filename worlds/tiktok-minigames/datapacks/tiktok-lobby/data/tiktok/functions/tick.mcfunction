# stand on a pad to join its team (checked every tick)
execute as @a at @s if block ~ ~-1 ~ minecraft:red_concrete unless entity @s[team=red] run function tiktok:join_red
execute as @a at @s if block ~ ~-1 ~ minecraft:lime_concrete unless entity @s[team=green] run function tiktok:join_green
