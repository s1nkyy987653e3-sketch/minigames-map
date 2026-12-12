# sign with the axe: only the mover can pass the turn
advancement revoke @s only tiktok:pass_click
execute if score #state tt_state matches 2 if entity @s[tag=tt_mover] run function tiktok:guess/pass_turn
