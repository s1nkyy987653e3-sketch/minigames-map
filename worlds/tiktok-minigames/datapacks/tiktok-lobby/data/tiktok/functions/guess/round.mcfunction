# round start: red picks a block, green guesses (hatches not built yet)
scoreboard players set #state tt_state 1
tellraw @a {"text":"Игра «Угадай блок» началась! Красные загадывают блок, зелёные угадывают.","color":"gold","bold":true}
tellraw @a[team=red] {"text":"Выберите один блок из списка и не показывайте его зелёным:","color":"red"}
tellraw @a[team=red] {"text":"стекло · дуб (доски) · булыжник · алмазный блок · золотой блок · изумрудный блок · обсидиан · книжная полка · светокамень · морской фонарь · арбуз · тыква","color":"white"}
