scoreboard players add broken_r tt_vars 1
tellraw @a {"text":"Блок сломан","color":"gray"}
execute if score broken_r tt_vars matches 11 run function tiktok:guess/win_green
