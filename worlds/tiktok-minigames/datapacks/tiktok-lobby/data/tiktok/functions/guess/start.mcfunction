# needs at least one player in each team, otherwise the game does not start
execute store result score #red tt_vars if entity @a[team=red]
execute store result score #green tt_vars if entity @a[team=green]
execute if score #red tt_vars matches 1.. if score #green tt_vars matches 1.. run function tiktok:guess/round
execute unless score #red tt_vars matches 1.. run tellraw @a {"text":"Нужен хотя бы один игрок в красной команде","color":"red"}
execute unless score #green tt_vars matches 1.. run tellraw @a {"text":"Нужен хотя бы один игрок в зелёной команде","color":"green"}
