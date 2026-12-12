# right-click on the "Угадай блок" button
advancement revoke @s only tiktok:guess_click
execute if score #state tt_state matches 0 run function tiktok:guess/start
