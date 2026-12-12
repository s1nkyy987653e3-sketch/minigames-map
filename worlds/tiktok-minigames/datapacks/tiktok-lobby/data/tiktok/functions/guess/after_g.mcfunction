execute if entity @a[tag=tt_mover,team=red] run function tiktok:guess/judge_g
execute unless entity @a[tag=tt_mover,team=red] run tellraw @a {"text":"Ломать свой блок может только ходящий соперник","color":"red"}
