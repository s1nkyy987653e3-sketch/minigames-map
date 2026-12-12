# both teams go to their sides; a random block set is placed for both
scoreboard players set #state tt_state 1
scoreboard players set broken_r tt_vars 0
scoreboard players set broken_g tt_vars 0
scoreboard players set secret_r tt_vars 0
scoreboard players set secret_g tt_vars 0
tag @a remove tt_choosing
tag @a remove tt_picked
tag @a remove tt_mover
tag @a[team=red] add tt_choosing
tag @a[team=green] add tt_choosing
execute store result score #set tt_vars run random value 0..3
execute if score #set tt_vars matches 0 run function tiktok:guess/set0
execute if score #set tt_vars matches 1 run function tiktok:guess/set1
execute if score #set tt_vars matches 2 run function tiktok:guess/set2
execute if score #set tt_vars matches 3 run function tiktok:guess/set3
tp @a[team=red] -11.5 130 0.5 90 0
tp @a[team=green] 11.5 130 0.5 -90 0
give @a[tag=tt_choosing] minecraft:compass 1
tellraw @a {"text":"Игра «Угадай блок» началась!","color":"gold","bold":true}
tellraw @a {"text":"Каждый выберите один блок из 12 перед собой: возьмите компас, наведитесь на блок и нажмите ПКМ.","color":"yellow"}
