tag @a[team=green] add tt_mover
give @a[team=green] minecraft:netherite_pickaxe 1
give @a[team=green] minecraft:netherite_axe 1
give @a[team=green] minecraft:netherite_shovel 1
tellraw @a {"text":"Первым ходит зелёный.","color":"gold"}
tellraw @a[tag=tt_mover] {"text":"Задайте вопрос в войсе, затем ломайте блоки противника. Закончив, нажмите ПКМ на табличку с топором.","color":"yellow"}
