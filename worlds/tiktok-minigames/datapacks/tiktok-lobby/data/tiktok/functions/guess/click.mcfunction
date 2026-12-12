# right-click on the "Угадай блок" button
advancement revoke @s only tiktok:guess_click
execute if score #state tt_state matches 0 run function tiktok:guess/start
execute if score #state tt_state matches 1 run tellraw @s {"text":"Игра «Угадай блок» уже идёт","color":"yellow"}
