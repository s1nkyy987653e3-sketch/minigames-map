scoreboard objectives add tt_state dummy
scoreboard objectives add tt_vars dummy
scoreboard objectives add tt_hit dummy
scoreboard objectives add tt_hov dummy
scoreboard objectives add tt_tile dummy
scoreboard players set #state tt_state 0
team add red
team modify red color red
team modify red displayName {"text":"Красные","color":"red"}
team modify red friendlyFire false
team add green
team modify green color green
team modify green displayName {"text":"Зелёные","color":"green"}
team modify green friendlyFire false
tellraw @a {"text":"[TikTok Minigames] Лобби загружено","color":"gray"}
