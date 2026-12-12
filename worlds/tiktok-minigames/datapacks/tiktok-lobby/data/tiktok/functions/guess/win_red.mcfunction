scoreboard players set #state tt_state 0
title @a title {"text":"Красные победили!","color":"red","bold":true}
tellraw @a {"text":"Красные победили! Чтобы сыграть ещё раз, нажмите ПКМ на кнопку «Угадай блок».","color":"red"}
clear @a minecraft:netherite_pickaxe
clear @a minecraft:netherite_axe
clear @a minecraft:netherite_shovel
tag @a remove tt_mover
tag @a remove tt_choosing
tag @a remove tt_picked
tp @a[team=red] 0.5 64 10.5 0 0
tp @a[team=green] 0.5 64 10.5 0 0
