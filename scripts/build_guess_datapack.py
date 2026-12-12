#!/usr/bin/env python3
"""Generates the whole 'Guess the Block' minigame as a datapack (1.20.4).

Rules implemented:
  * Round start: teams go to their sides; each side gets the same 12 blocks (random set).
  * Choosing: break one of your own 12 blocks -> it is restored at once and becomes your choice.
    The chat says "<nick> выбрал блок" (no block name). The block appears on your podium.
    Duplicates are allowed.
  * Start: random first mover. Mover gets netherite pickaxe, axe, shovel.
  * Mover breaks blocks in the OPPONENT's field.
      - breaking the opponent's secret block -> mover loses;
      - breaking all 11 non-secret blocks -> only the secret is left -> mover wins.
  * Turn passes when the mover right-clicks the sign (armor stand with an axe).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_lobby import ARENA_SETS, OPTION_X_RED, OPTION_X_GREEN, OPTION_Z, ARENA_Y  # noqa: E402

PACK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "worlds", "tiktok-minigames",
                    "datapacks", "tiktok-lobby")
FN = os.path.join(PACK, "data", "tiktok", "functions")
GUESS = os.path.join(FN, "guess")
TAGS = os.path.join(PACK, "data", "tiktok", "tags", "blocks")
ADV = os.path.join(PACK, "data", "tiktok", "advancements")

OPT_Y = ARENA_Y + 1            # option blocks sit on the floor level +1 (y=130)
PODIUM_RED = (-11, ARENA_Y + 2, 3)     # block on top of the red podium (y=131)
PODIUM_GREEN = (11, ARENA_Y + 2, -3)
LOBBY_SPAWN = "0.5 64 10.5"

ALL = []
for s in ARENA_SETS:
    for b in s:
        if b not in ALL:
            ALL.append(b)
IDX = {b: i + 1 for i, b in enumerate(ALL)}


def write(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def tile_pos(side, k):
    r, c = divmod(k, 4)
    x = (OPTION_X_RED if side == "r" else OPTION_X_GREEN)[c]
    return x, OPT_Y, OPTION_Z[r]


def gen_sets():
    for i, blocks in enumerate(ARENA_SETS):
        lines = [f"# block set {i}: same 12 blocks in front of both players"]
        for k, name in enumerate(blocks):
            b = "minecraft:" + name
            for side in ("r", "g"):
                x, y, z = tile_pos(side, k)
                lines.append(f"setblock {x} {y} {z} {b}")
                lines.append(f"scoreboard players set {side}{k} tt_tile {IDX[name]}")
        write(os.path.join(GUESS, f"set{i}.mcfunction"), lines)


def gen_choose_tick():
    """Break-to-choose: when a chooser breaks a block of their own 12, it is restored at once
    and that block becomes their secret choice (shown on their podium)."""
    lines = ["# runs every tick while choosing: a broken option block is the team's choice"]
    for side, team in (("r", "red"), ("g", "green")):
        for k in range(12):
            x, y, z = tile_pos(side, k)
            lines.append(
                f"execute if score #state tt_state matches 1 if entity @a[team={team},tag=tt_choosing,tag=!tt_picked] "
                f"unless block {x} {y} {z} #tiktok:guess_options run function tiktok:guess/chosen_{side}{k}")
    write(os.path.join(GUESS, "choose_tick.mcfunction"), lines)
    for side, team in (("r", "red"), ("g", "green")):
        for k in range(12):
            x, y, z = tile_pos(side, k)
            fl = ["# the chooser broke this block: restore it at once and take it as the secret choice"]
            for i, blocks in enumerate(ARENA_SETS):
                fl.append(f"execute if score #set tt_vars matches {i} run setblock {x} {y} {z} minecraft:{blocks[k]}")
            fl.append(f"execute as @a[team={team},tag=tt_choosing,tag=!tt_picked,limit=1] run scoreboard players operation @s tt_hov = {side}{k} tt_tile")
            fl.append(f"execute as @a[team={team},tag=tt_choosing,tag=!tt_picked,limit=1] run function tiktok:guess/pick_do")
            write(os.path.join(GUESS, f"chosen_{side}{k}.mcfunction"), fl)


def gen_pick_do():
    lines = [
        "# executed as the player who broke an option block",
        "tag @s add tt_picked",
        
        'tellraw @a [{"selector":"@s"},{"text":" выбрал блок"}]',
        "execute if entity @s[team=red] run scoreboard players operation secret_r tt_vars = @s tt_hov",
        "execute if entity @s[team=green] run scoreboard players operation secret_g tt_vars = @s tt_hov",
    ]
    for name in ALL:
        n = IDX[name]
        rx, ry, rz = PODIUM_RED
        gx, gy, gz = PODIUM_GREEN
        lines.append(f"execute if score @s tt_hov matches {n} if entity @s[team=red] run setblock {rx} {ry} {rz} minecraft:{name}")
        lines.append(f"execute if score @s tt_hov matches {n} if entity @s[team=green] run setblock {gx} {gy} {gz} minecraft:{name}")
    lines.append("execute unless entity @a[tag=tt_choosing,tag=!tt_picked] run function tiktok:guess/begin_play")
    write(os.path.join(GUESS, "pick_do.mcfunction"), lines)


def gen_play_tick():
    lines = ["# runs every tick during play: detects broken option blocks"]
    for side in ("r", "g"):
        for k in range(12):
            x, y, z = tile_pos(side, k)
            lines.append(
                f"execute if score {side}{k} tt_tile matches 1.. unless block {x} {y} {z} #tiktok:guess_options "
                f"run function tiktok:guess/broke_{side}{k}")
    write(os.path.join(GUESS, "play_tick.mcfunction"), lines)
    for side in ("r", "g"):
        for k in range(12):
            write(os.path.join(GUESS, f"broke_{side}{k}.mcfunction"), [
                f"scoreboard players operation #T tt_vars = {side}{k} tt_tile",
                f"scoreboard players set {side}{k} tt_tile 0",
                f"function tiktok:guess/after_{side}",
            ])


def gen_static():
    W = lambda name, lines: write(os.path.join(GUESS, name + ".mcfunction"), lines)  # noqa: E731
    write(os.path.join(FN, "load.mcfunction"), [
        "scoreboard objectives add tt_state dummy",
        "scoreboard objectives add tt_vars dummy",
        "scoreboard objectives add tt_hit dummy",
        "scoreboard objectives add tt_hov dummy",
        "scoreboard objectives add tt_tile dummy",
        "scoreboard players set #state tt_state 0",
        "team add red",
        'team modify red color red',
        'team modify red displayName {"text":"Красные","color":"red"}',
        "team modify red friendlyFire false",
        "team add green",
        "team modify green color green",
        'team modify green displayName {"text":"Зелёные","color":"green"}',
        "team modify green friendlyFire false",
        'tellraw @a {"text":"[TikTok Minigames] Лобби загружено","color":"gray"}',
    ])
    write(os.path.join(FN, "tick.mcfunction"), [
        "# join pads (only in the lobby, state 0)",
        "execute if score #state tt_state matches 0 as @a at @s if block ~ ~-1 ~ minecraft:red_concrete unless entity @s[team=red] run function tiktok:join_red",
        "execute if score #state tt_state matches 0 as @a at @s if block ~ ~-1 ~ minecraft:lime_concrete unless entity @s[team=green] run function tiktok:join_green",
        "execute if score #state tt_state matches 1 run function tiktok:guess/choose_tick",
        "execute if score #state tt_state matches 2 run function tiktok:guess/play_tick",
    ])
    write(os.path.join(FN, "join_red.mcfunction"), [
        "team join red @s",
        'tellraw @a [{"selector":"@s"},{"text":" зашёл за команду "},{"text":"красный","color":"red"}]',
    ])
    write(os.path.join(FN, "join_green.mcfunction"), [
        "team join green @s",
        'tellraw @a [{"selector":"@s"},{"text":" зашёл за команду "},{"text":"зелёный","color":"green"}]',
    ])
    W("click", [
        "# right-click on the 'Угадай блок' button",
        "advancement revoke @s only tiktok:guess_click",
        "execute if score #state tt_state matches 0 run function tiktok:guess/start",
    ])
    W("start", [
        "# needs at least one player in each team",
        "execute store result score #red tt_vars if entity @a[team=red]",
        "execute store result score #green tt_vars if entity @a[team=green]",
        "execute if score #red tt_vars matches 1.. if score #green tt_vars matches 1.. run function tiktok:guess/round",
        'execute unless score #red tt_vars matches 1.. run tellraw @a {"text":"Нужен хотя бы один игрок в красной команде","color":"red"}',
        'execute unless score #green tt_vars matches 1.. run tellraw @a {"text":"Нужен хотя бы один игрок в зелёной команде","color":"green"}',
    ])
    W("round", [
        "# both teams go to their sides; a random block set is placed for both",
        "scoreboard players set #state tt_state 1",
        "scoreboard players set broken_r tt_vars 0",
        "scoreboard players set broken_g tt_vars 0",
        "scoreboard players set secret_r tt_vars 0",
        "scoreboard players set secret_g tt_vars 0",
        "tag @a remove tt_choosing",
        "tag @a remove tt_picked",
        "tag @a remove tt_mover",
        "tag @a[team=red] add tt_choosing",
        "tag @a[team=green] add tt_choosing",
        "execute store result score #set tt_vars run random value 0..3",
        "execute if score #set tt_vars matches 0 run function tiktok:guess/set0",
        "execute if score #set tt_vars matches 1 run function tiktok:guess/set1",
        "execute if score #set tt_vars matches 2 run function tiktok:guess/set2",
        "execute if score #set tt_vars matches 3 run function tiktok:guess/set3",
        "tp @a[team=red] -11.5 130 0.5 90 0",
        "tp @a[team=green] 11.5 130 0.5 -90 0",
        'tellraw @a {"text":"Игра «Угадай блок» началась!","color":"gold","bold":true}',
        'tellraw @a {"text":"Каждый выберите один блок из 12 перед собой: сломайте его. Блок выбирается и сразу возвращается на место.","color":"yellow"}',
    ])
    W("begin_play", [
        "# everyone has chosen: random first mover",
        "scoreboard players set #state tt_state 2",
        "execute store result score #f tt_vars run random value 0..1",
        "execute if score #f tt_vars matches 0 run function tiktok:guess/first_red",
        "execute if score #f tt_vars matches 1 run function tiktok:guess/first_green",
        'tellraw @a {"text":"Все выбрали блоки. Ход определён случайно.","color":"gold"}',
    ])
    for team, name in (("red", "first_red"), ("green", "first_green")):
        W(name, [
            f"tag @a[team={team}] add tt_mover",
            f"give @a[team={team}] minecraft:netherite_pickaxe 1",
            f"give @a[team={team}] minecraft:netherite_axe 1",
            f"give @a[team={team}] minecraft:netherite_shovel 1",
            f'tellraw @a {{"text":"Первым ходит {"красный" if team == "red" else "зелёный"}.","color":"gold"}}',
            'tellraw @a[tag=tt_mover] {"text":"Задайте вопрос в войсе, затем ломайте блоки противника. Закончив, нажмите ПКМ на табличку с топором.","color":"yellow"}',
        ])
    for side, mover_team, field_owner in (("r", "green", "red"), ("g", "red", "green")):
        W(f"after_{side}", [
            f"execute if entity @a[tag=tt_mover,team={mover_team}] run function tiktok:guess/judge_{side}",
            f'execute unless entity @a[tag=tt_mover,team={mover_team}] run tellraw @a {{"text":"Ломать свой блок может только ходящий соперник","color":"red"}}',
        ])
        win_mover = "win_green" if side == "r" else "win_red"
        win_owner = "win_red" if side == "r" else "win_green"
        W(f"judge_{side}", [
            f"execute if score #T tt_vars = secret_{side} tt_vars run function tiktok:guess/{win_owner}",
            f"execute unless score #T tt_vars = secret_{side} tt_vars run function tiktok:guess/count_{side}",
        ])
        W(f"count_{side}", [
            f"scoreboard players add broken_{side} tt_vars 1",
            'tellraw @a {"text":"Блок сломан","color":"gray"}',
            f"execute if score broken_{side} tt_vars matches 11 run function tiktok:guess/{win_mover}",
        ])
    for name, text, color in (("win_red", "Красные победили!", "red"), ("win_green", "Зелёные победили!", "green")):
        W(name, [
            "scoreboard players set #state tt_state 0",
            f'title @a title {{"text":"{text}","color":"{color}","bold":true}}',
            f'tellraw @a {{"text":"{text} Чтобы сыграть ещё раз, нажмите ПКМ на кнопку «Угадай блок».","color":"{color}"}}',
            "clear @a minecraft:netherite_pickaxe",
            "clear @a minecraft:netherite_axe",
            "clear @a minecraft:netherite_shovel",
            "tag @a remove tt_mover",
            "tag @a remove tt_choosing",
            "tag @a remove tt_picked",
            f"tp @a[team=red] {LOBBY_SPAWN} 0 0",
            f"tp @a[team=green] {LOBBY_SPAWN} 0 0",
        ])
    W("pass", [
        "# sign with the axe: only the mover can pass the turn",
        "advancement revoke @s only tiktok:pass_click",
        "execute if score #state tt_state matches 2 if entity @s[tag=tt_mover] run function tiktok:guess/pass_turn",
    ])
    W("pass_turn", [
        "clear @s minecraft:netherite_pickaxe",
        "clear @s minecraft:netherite_axe",
        "clear @s minecraft:netherite_shovel",
        "tag @s remove tt_mover",
        "execute if entity @s[team=red] run function tiktok:guess/to_green",
        "execute if entity @s[team=green] run function tiktok:guess/to_red",
    ])
    W("to_green", [
        "tag @a remove tt_mover",
        "tag @a[team=green] add tt_mover",
        "give @a[team=green] minecraft:netherite_pickaxe 1",
        "give @a[team=green] minecraft:netherite_axe 1",
        "give @a[team=green] minecraft:netherite_shovel 1",
        'tellraw @a {"text":"Ход переходит зелёным.","color":"gold"}',
    ])
    W("to_red", [
        "tag @a remove tt_mover",
        "tag @a[team=red] add tt_mover",
        "give @a[team=red] minecraft:netherite_pickaxe 1",
        "give @a[team=red] minecraft:netherite_axe 1",
        "give @a[team=red] minecraft:netherite_shovel 1",
        'tellraw @a {"text":"Ход переходит красным.","color":"gold"}',
    ])


def gen_tags_and_advancements():
    write(os.path.join(TAGS, "guess_options.json"), [
        "{", '  "values": [' + ", ".join(f'"minecraft:{b}"' for b in ALL) + "]", "}",
    ])
    adv = {
        "pass_click": ("minecraft:player_interacted_with_entity",
                       {"entity": {"type": "minecraft:interaction", "nbt": "{Tags:[\"tt_pass\"]}"}},
                       "tiktok:guess/pass"),
    }
    import json
    for name, (trigger, cond, fn) in adv.items():
        write(os.path.join(ADV, name + ".json"), [json.dumps({
            "criteria": {"c": {"trigger": trigger, "conditions": cond}},
            "rewards": {"function": fn},
        }, ensure_ascii=False, indent=2)])


def main():
    gen_sets()
    gen_choose_tick()
    gen_pick_do()
    gen_play_tick()
    gen_static()
    gen_tags_and_advancements()
    print("generated", len(ALL), "block types; datapack at", os.path.normpath(PACK))


if __name__ == "__main__":
    main()
