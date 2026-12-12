# everyone has chosen: random first mover
scoreboard players set #state tt_state 2
execute store result score #f tt_vars run random value 0..1
execute if score #f tt_vars matches 0 run function tiktok:guess/first_red
execute if score #f tt_vars matches 1 run function tiktok:guess/first_green
tellraw @a {"text":"Все выбрали блоки. Ход определён случайно.","color":"gold"}
