# executed as the chooser at a point on the aim ray that hit an option block
scoreboard players set @s tt_hit 1
execute align xyz positioned ~0.0 ~0.0 ~0.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~0.5 ~0.0 ~0.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~1.0 ~0.0 ~0.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~0.0 ~0.0 ~1.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~0.5 ~0.0 ~1.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~1.0 ~0.0 ~1.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~0.0 ~1.0 ~0.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~0.5 ~1.0 ~0.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~1.0 ~1.0 ~0.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~0.0 ~1.0 ~1.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~0.5 ~1.0 ~1.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~1.0 ~1.0 ~1.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~0.0 ~0.0 ~0.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~0.0 ~0.5 ~0.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~0.0 ~1.0 ~0.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~0.0 ~0.0 ~1.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~0.0 ~0.5 ~1.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~0.0 ~1.0 ~1.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~1.0 ~0.0 ~0.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~1.0 ~0.5 ~0.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~1.0 ~1.0 ~0.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~1.0 ~0.0 ~1.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~1.0 ~0.5 ~1.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~1.0 ~1.0 ~1.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~0.0 ~0.0 ~0.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~0.0 ~0.0 ~0.5 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~0.0 ~0.0 ~1.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~0.0 ~1.0 ~0.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~0.0 ~1.0 ~0.5 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~0.0 ~1.0 ~1.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~1.0 ~0.0 ~0.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~1.0 ~0.0 ~0.5 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~1.0 ~0.0 ~1.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~1.0 ~1.0 ~0.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~1.0 ~1.0 ~0.5 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute align xyz positioned ~1.0 ~1.0 ~1.0 run particle minecraft:dust 1 1 1 1 ~ ~ ~ 0 0 0 0 1 force @s
execute if block ~ ~ ~ minecraft:glass run scoreboard players set @s tt_hov 1
execute if block ~ ~ ~ minecraft:oak_planks run scoreboard players set @s tt_hov 2
execute if block ~ ~ ~ minecraft:cobblestone run scoreboard players set @s tt_hov 3
execute if block ~ ~ ~ minecraft:diamond_block run scoreboard players set @s tt_hov 4
execute if block ~ ~ ~ minecraft:gold_block run scoreboard players set @s tt_hov 5
execute if block ~ ~ ~ minecraft:emerald_block run scoreboard players set @s tt_hov 6
execute if block ~ ~ ~ minecraft:obsidian run scoreboard players set @s tt_hov 7
execute if block ~ ~ ~ minecraft:bookshelf run scoreboard players set @s tt_hov 8
execute if block ~ ~ ~ minecraft:glowstone run scoreboard players set @s tt_hov 9
execute if block ~ ~ ~ minecraft:sea_lantern run scoreboard players set @s tt_hov 10
execute if block ~ ~ ~ minecraft:melon run scoreboard players set @s tt_hov 11
execute if block ~ ~ ~ minecraft:pumpkin run scoreboard players set @s tt_hov 12
execute if block ~ ~ ~ minecraft:iron_block run scoreboard players set @s tt_hov 13
execute if block ~ ~ ~ minecraft:lapis_block run scoreboard players set @s tt_hov 14
execute if block ~ ~ ~ minecraft:redstone_block run scoreboard players set @s tt_hov 15
execute if block ~ ~ ~ minecraft:coal_block run scoreboard players set @s tt_hov 16
execute if block ~ ~ ~ minecraft:sandstone run scoreboard players set @s tt_hov 17
execute if block ~ ~ ~ minecraft:bricks run scoreboard players set @s tt_hov 18
execute if block ~ ~ ~ minecraft:prismarine run scoreboard players set @s tt_hov 19
execute if block ~ ~ ~ minecraft:netherrack run scoreboard players set @s tt_hov 20
execute if block ~ ~ ~ minecraft:quartz_block run scoreboard players set @s tt_hov 21
execute if block ~ ~ ~ minecraft:moss_block run scoreboard players set @s tt_hov 22
execute if block ~ ~ ~ minecraft:hay_block run scoreboard players set @s tt_hov 23
execute if block ~ ~ ~ minecraft:slime_block run scoreboard players set @s tt_hov 24
execute if block ~ ~ ~ minecraft:ice run scoreboard players set @s tt_hov 25
execute if block ~ ~ ~ minecraft:packed_ice run scoreboard players set @s tt_hov 26
execute if block ~ ~ ~ minecraft:snow_block run scoreboard players set @s tt_hov 27
execute if block ~ ~ ~ minecraft:dirt run scoreboard players set @s tt_hov 28
execute if block ~ ~ ~ minecraft:sand run scoreboard players set @s tt_hov 29
execute if block ~ ~ ~ minecraft:gravel run scoreboard players set @s tt_hov 30
execute if block ~ ~ ~ minecraft:clay run scoreboard players set @s tt_hov 31
execute if block ~ ~ ~ minecraft:mycelium run scoreboard players set @s tt_hov 32
execute if block ~ ~ ~ minecraft:podzol run scoreboard players set @s tt_hov 33
execute if block ~ ~ ~ minecraft:sponge run scoreboard players set @s tt_hov 34
execute if block ~ ~ ~ minecraft:honeycomb_block run scoreboard players set @s tt_hov 35
execute if block ~ ~ ~ minecraft:amethyst_block run scoreboard players set @s tt_hov 36
execute if block ~ ~ ~ minecraft:nether_bricks run scoreboard players set @s tt_hov 37
execute if block ~ ~ ~ minecraft:soul_sand run scoreboard players set @s tt_hov 38
execute if block ~ ~ ~ minecraft:magma_block run scoreboard players set @s tt_hov 39
execute if block ~ ~ ~ minecraft:crying_obsidian run scoreboard players set @s tt_hov 40
execute if block ~ ~ ~ minecraft:end_stone run scoreboard players set @s tt_hov 41
execute if block ~ ~ ~ minecraft:purpur_block run scoreboard players set @s tt_hov 42
execute if block ~ ~ ~ minecraft:shroomlight run scoreboard players set @s tt_hov 43
execute if block ~ ~ ~ minecraft:basalt run scoreboard players set @s tt_hov 44
execute if block ~ ~ ~ minecraft:blackstone run scoreboard players set @s tt_hov 45
execute if block ~ ~ ~ minecraft:deepslate run scoreboard players set @s tt_hov 46
execute if block ~ ~ ~ minecraft:tuff run scoreboard players set @s tt_hov 47
execute if block ~ ~ ~ minecraft:chiseled_stone_bricks run scoreboard players set @s tt_hov 48
