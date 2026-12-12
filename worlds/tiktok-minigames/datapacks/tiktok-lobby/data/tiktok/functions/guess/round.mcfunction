# round start: teleport both teams to their sides, pick a random block set
scoreboard players set #state tt_state 1
execute store result score #set tt_vars run random value 0..3
execute if score #set tt_vars matches 0 run function tiktok:guess/set0
execute if score #set tt_vars matches 1 run function tiktok:guess/set1
execute if score #set tt_vars matches 2 run function tiktok:guess/set2
execute if score #set tt_vars matches 3 run function tiktok:guess/set3
tp @a[team=red] -11.5 130 0.5 90 0
tp @a[team=green] 11.5 130 0.5 -90 0
tellraw @a {"text":"Игра «Угадай блок» началась!","color":"gold","bold":true}
tellraw @a {"text":"Каждый выберите один блок из 12 перед собой. Наведитесь на блок и нажмите ПКМ, блок будет выбран.","color":"yellow"}
