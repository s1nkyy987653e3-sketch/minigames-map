# round start: both teams are teleported to the sky arena (0, 130, 0)
scoreboard players set #state tt_state 1
tp @a[team=red] -6.5 130 -8.5 0 0
tp @a[team=green] 6.5 130 -8.5 0 0
tellraw @a {"text":"Игра «Угадай блок» началась! Красные загадывают блок, зелёные угадывают.","color":"gold","bold":true}
tellraw @a[team=red] {"text":"Загадайте один блок из 12 клеток на арене. Зелёные, угадывайте.","color":"red"}
