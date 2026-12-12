execute if entity @a[tag=tt_mover,team=green] run function tiktok:guess/judge_r
execute unless entity @a[tag=tt_mover,team=green] run tellraw @a {"text":"Ломать свой блок может только ходящий соперник","color":"red"}
