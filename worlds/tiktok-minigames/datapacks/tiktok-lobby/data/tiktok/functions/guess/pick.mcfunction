# compass right-clicked on a block
advancement revoke @s only tiktok:pick_click
execute if score #state tt_state matches 1 if entity @s[tag=tt_choosing,tag=!tt_picked] if score @s tt_hov matches 1.. run function tiktok:guess/pick_do
execute if score #state tt_state matches 1 if entity @s[tag=tt_choosing,tag=!tt_picked] unless score @s tt_hov matches 1.. run tellraw @s {"text":"Наведитесь на блок перед собой и нажмите ПКМ","color":"yellow"}
