#!/usr/bin/env python3
"""Builds the TikTok Minigames lobby as Minecraft Java 1.20.4 Anvil region files.

Layout (block coordinates, Y=64 is the walking level of the lobby):
  * lobby: circle of radius 46 around (0, 0), smooth quartz plaza, water channels,
    cherry-blossom tree on a raised platform in the middle, lanterns, cherry trees;
  * reception desk "Разработчик: s1nkyy" at (5..11, 64..65, 40), signs on it;
  * spawn at (0, 64, 44);
  * barrier ring (radius 46..48, height 64..110) closes the lobby;
  * mountains (no floating islands) start at radius 48 and rise outward behind the barrier;
  * no portals.

Only numpy and the NBT writer from create_world.py are used.
"""
import math
import os
import random
import struct
import time
import zlib

import numpy as np

from create_world import (TAG_BYTE, TAG_COMPOUND, TAG_DOUBLE, TAG_FLOAT, TAG_INT, TAG_INT_ARRAY,
                          TAG_LIST, TAG_LONG, TAG_LONG_ARRAY, TAG_STRING, TAG_END, nbt_root)

DATA_VERSION = 3700                 # Minecraft 1.20.4
OFF = 112                           # block x/z -112..111  -> array index 0..223
W = 224
YOFF = 64                           # world y -64..319     -> array index 0..383
H = 384
CHUNKS = range(-7, 7)               # chunk x/z -7..6
LOBBY_R = 46                        # lobby radius (inside barrier)
WALL_R = 48                         # mountains start here
GROUND = 63                         # top solid block of the plaza (player stands on y=64)

# ---------- block palette ----------
names = ["minecraft:air"]
ids = {"minecraft:air": 0}


def bid(name):
    if name not in ids:
        ids[name] = len(names)
        names.append(name)
    return ids[name]


grid = np.zeros((W, H, W), dtype=np.uint16)
signs = {}                          # (x, y, z) -> (lines_front)


def put(x, y, z, name):
    grid[x + OFF, y + YOFF, z + OFF] = bid(name)


def is_air(x, y, z):
    return grid[x + OFF, y + YOFF, z + OFF] == 0


def sign(x, y, z, lines, standing=False):
    put(x, y, z, "minecraft:oak_sign[rotation=0]" if standing
        else "minecraft:oak_wall_sign[facing=south]")
    signs[(x, y, z)] = lines


def stripe(x, y, z, name):
    put(x, y, z, name)


# ---------- terrain ----------
def build_terrain():
    rng = np.random.default_rng(2026)
    xs = np.arange(-OFF, OFF)
    X, Z = np.meshgrid(xs, xs, indexing="ij")
    R = np.hypot(X, Z)

    # smooth mountain noise
    n = np.zeros(X.shape)
    for i in range(6):
        fx, fz = rng.uniform(0.025, 0.07, 2)
        px, pz = rng.uniform(0, 2 * np.pi, 2)
        n += np.sin(fx * X + px) * np.cos(fz * Z + pz) / (i + 1)
    n /= np.abs(n).max()

    ramp = np.clip((R - WALL_R) / 12.0, 0, 1)
    S = GROUND + ramp * (20 + 60 * (0.5 + 0.5 * n))
    S = np.where(R >= 95, np.maximum(S, 150), S)
    S = np.round(S).astype(int)

    stone, dirt, grass = bid("minecraft:stone"), bid("minecraft:dirt"), bid("minecraft:grass_block")
    snow, andesite = bid("minecraft:snow_block"), bid("minecraft:andesite")
    for i in range(W):
        for j in range(W):
            r = R[i, j]
            if r < WALL_R:
                grid[i, :GROUND + 64, j] = stone          # solid up to y=62
                continue
            s = S[i, j]
            grid[i, :s + 65, j] = stone
            if s >= 130:
                top = snow
            elif s >= 105:
                top = stone
            else:
                top = grass
                grid[i, s + 62:s + 64, j] = dirt
            grid[i, s + 64, j] = top
            if s < 105 and rng.random() < 0.05:
                grid[i, s + 62:s + 64, j] = andesite


def build_lobby():
    rng = random.Random(7)
    smooth_quartz = "minecraft:smooth_quartz"
    quartz_bricks = "minecraft:quartz_bricks"

    # plaza floor (y=63) and basin/pool
    for i in range(W):
        for j in range(W):
            x, z = i - OFF, j - OFF
            r = math.hypot(x, z)
            if r >= WALL_R:
                continue
            if r >= LOBBY_R:                       # wall base under the barrier
                stripe(x, GROUND, z, smooth_quartz)
                continue
            if 19.5 <= r < 21.5 or 39.5 <= r < 41.5:
                stripe(x, GROUND, z, quartz_bricks)
            else:
                stripe(x, GROUND, z, smooth_quartz)
            in_path = abs(x) <= 2 and z > 0
            if 14 <= r < 34 and not in_path:
                put(x, GROUND - 1, z, "minecraft:quartz_block")
                put(x, GROUND, z, "minecraft:water")

    # raised tree platform (y=64) with a rim
    for x in range(-9, 10):
        for z in range(-9, 10):
            r = math.hypot(x, z)
            if r <= 8:
                put(x, 64, z, "minecraft:polished_deepslate" if r > 7 else smooth_quartz)

    # steps from the path up to the platform
    for x in (-1, 0, 1):
        put(x, 64, 9, "minecraft:quartz_stairs[facing=north]")

    # ---- cherry tree ----
    trunk_r = lambda y: 4 if y == 65 else 3 if y <= 72 else 2 if y <= 80 else 1
    for y in range(65, 87):
        rr = trunk_r(y)
        for dx in range(-rr, rr + 1):
            for dz in range(-rr, rr + 1):
                if dx * dx + dz * dz <= rr * rr + 0.5:
                    put(dx, y, dz, "minecraft:cherry_log[axis=y]")

    branch_ends = []
    for _ in range(7):
        ang = rng.uniform(0, 2 * math.pi)
        dy = rng.uniform(0.25, 0.6)
        hs = math.sqrt(1 - dy * dy)
        dx, dz = hs * math.cos(ang), hs * math.sin(ang)
        length = rng.uniform(9, 13)
        axis = "x" if abs(dx) >= abs(dz) else "z"
        x = y = z = 0
        for i in range(int(length)):
            x, y, z = round(i * dx), round(82 + i * dy), round(i * dz)
            put(x, y, z, f"minecraft:cherry_log[axis={axis}]")
        branch_ends.append((x, y, z, rng.uniform(4.5, 6.0)))

    leaves = []
    canopy = [(0, 88, 0, 7.0)] + branch_ends
    for cx, cy, cz, rad in canopy:
        ir = math.ceil(rad)
        for dx in range(-ir, ir + 1):
            for dy in range(-ir, ir + 1):
                for dz in range(-ir, ir + 1):
                    if dx * dx + dy * dy + dz * dz <= rad * rad and rng.random() < 0.9:
                        x, y, z = cx + dx, cy + dy, cz + dz
                        if is_air(x, y, z):
                            put(x, y, z, "minecraft:cherry_leaves[persistent=true]")
                            leaves.append((x, y, z))

    # hanging lanterns under the canopy
    cands = [(x, y, z) for (x, y, z) in leaves
             if math.hypot(x, z) <= 12 and is_air(x, y - 1, z) and is_air(x, y - 2, z)]
    rng.shuffle(cands)
    for x, y, z in cands[:14]:
        put(x, y - 1, z, "minecraft:chain[axis=y]")
        put(x, y - 2, z, "minecraft:lantern[hanging=true]")

    # ---- reception desk: "Разработчик: s1nkyy" ----
    for x in range(5, 12):
        put(x, 64, 40, "minecraft:polished_deepslate")
        put(x, 65, 40, smooth_quartz)
    sign(8, 65, 41, ['{"text":"★ ЛОББИ ★","color":"gold","bold":true}',
                     '{"text":"Разработчик:","color":"white"}',
                     '{"text":"s1nkyy","color":"aqua","bold":true}',
                     '{"text":"TikTok Minigames","color":"light_purple"}'])
    sign(8, 66, 40, ['{"text":"Добро пожаловать!","color":"yellow"}',
                     '{"text":"Разработчик:"}',
                     '{"text":"s1nkyy","color":"aqua","bold":true}',
                     '""'], standing=True)

    # ---- lanterns on pillars around the plaza ----
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        x, z = round(38 * math.cos(a)), round(38 * math.sin(a))
        put(x, 64, z, "minecraft:quartz_pillar[axis=y]")
        put(x, 65, z, "minecraft:quartz_pillar[axis=y]")
        put(x, 66, z, "minecraft:lantern[hanging=false]")

    # ---- small cherry trees near the rim ----
    for deg in (5, 50, 140, 185, 230, 275, 320):
        a = math.radians(deg)
        x, z = round(42 * math.cos(a)), round(42 * math.sin(a))
        for y in range(64, 68):
            put(x, y, z, "minecraft:cherry_log[axis=y]")
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                for dz in range(-2, 3):
                    if dx * dx + dy * dy + dz * dz <= 6 and rng.random() < 0.85:
                        if is_air(x + dx, 68 + dy, z + dz):
                            put(x + dx, 68 + dy, z + dz, "minecraft:cherry_leaves[persistent=true]")

    # ---- barrier ring: nobody can walk into the mountains ----
    for i in range(W):
        for j in range(W):
            x, z = i - OFF, j - OFF
            r = math.hypot(x, z)
            if LOBBY_R <= r < WALL_R:
                grid[i, 128:175, j] = bid("minecraft:barrier")   # y 64..110


# 3x5 pixel font for the floating title (Latin only)
LETTERS = {
    "A": ["010", "101", "111", "101", "101"], "B": ["110", "101", "110", "101", "110"],
    "C": ["011", "100", "100", "100", "011"], "D": ["110", "101", "101", "101", "110"],
    "E": ["111", "100", "111", "100", "111"], "G": ["111", "100", "101", "101", "111"],
    "I": ["111", "010", "010", "010", "111"], "K": ["101", "101", "110", "101", "101"],
    "L": ["100", "100", "100", "100", "111"], "M": ["101", "111", "111", "101", "101"],
    "N": ["101", "111", "111", "111", "101"], "O": ["111", "101", "101", "101", "111"],
    "P": ["110", "101", "110", "100", "100"], "R": ["110", "101", "110", "101", "101"],
    "S": ["111", "100", "111", "001", "111"], "T": ["111", "010", "010", "010", "010"],
    "V": ["101", "101", "101", "101", "010"], "W": ["101", "101", "111", "111", "101"],
    "Y": ["101", "101", "010", "010", "010"], "1": ["010", "110", "010", "010", "111"],
    ":": ["000", "010", "000", "010", "000"], " ": ["000", "000", "000", "000", "000"],
}


def floating_text(text, top_y, z, block):
    """Writes text as a vertical plane at z, readable from the spawn when turned north (+X is right)."""
    width = len(text) * 4 - 1
    x0 = -(width // 2)
    for ci, ch in enumerate(text):
        for ry, row in enumerate(LETTERS[ch]):
            for rx, bit in enumerate(row):
                if bit == "1":
                    put(x0 + ci * 4 + rx, top_y - ry, z, block)


# ---------- minigame menu: 5x3 black panel with icon frames (buttons) ----------
PANEL_X = (-2, 2)              # 5 blocks wide
PANEL_Y = (64, 66)             # 3 blocks high
PANEL_Z = 21                   # black blocks; frames hang on the north face (z=20)
# 15 cells, row by row (top row first). Each: (tooltip name, item id)
CELLS = [
    [("БОМБЕРМЕН", "minecraft:tnt"), ("РАНДОМ ШЕСТ", "minecraft:firework_rocket"),
     ("ПАНДОМ", "minecraft:honey_bottle"), ("ПРЯТКИ-ГОЛОВ", "minecraft:player_head"),
     ("УГАДАЙ БЛОК", "minecraft:bookshelf")],
    [("ЛЕТАТЕЛЬНАЯ ДЕЛЬТА", "minecraft:leather_boots"), ("ВЗРЫВНОЙ ЗЕЛЬЕ", "minecraft:potion"),
     ("ГОРЯЩАЯ ЛАВА", "minecraft:fire_charge"), ("МИНЕЙ КАРА", "minecraft:chest"),
     ("ДОЖДЬ НА КОЛУ", "minecraft:bundle")],
    [("ОПАСНЫЕ ВОДЫ", "minecraft:heart_of_the_sea"), ("<", "minecraft:arrow"),
     ("СБРОС", "minecraft:red_dye"), (">", "minecraft:arrow"), ("+4", "minecraft:redstone")],
]


def build_team_pads():
    """Coloured pads left (red) and right (green/lime) of the centre, around (0, 64, 17)."""
    for x in range(-4, -1):
        for z in range(16, 19):
            put(x, GROUND, z, "minecraft:red_concrete")
    for x in range(2, 5):
        for z in range(16, 19):
            put(x, GROUND, z, "minecraft:lime_concrete")


# ---------- Guess the Block arena: sky platform above the lobby ----------
# red stands at (-11.5, 130, 0.5) on the west side, green at (11.5, 130, 0.5) on the east side,
# a quartz wall at x=0 separates them. Each side has 12 identical blocks in front of the player.
ARENA_Y = 129
RED_SPOT = (-11.5, 130, 0.5)
GREEN_SPOT = (11.5, 130, 0.5)
RED_PODIUM = (-11, 130, 3)     # right side of red player (facing east)
GREEN_PODIUM = (11, 130, -3)   # right side of green player (facing west)
ARENA_SETS = [
    ["glass", "oak_planks", "cobblestone", "diamond_block", "gold_block", "emerald_block",
     "obsidian", "bookshelf", "glowstone", "sea_lantern", "melon", "pumpkin"],
    ["iron_block", "lapis_block", "redstone_block", "coal_block", "sandstone", "bricks",
     "prismarine", "netherrack", "copper_block", "moss_block", "hay_block", "slime_block"],
    ["ice", "packed_ice", "snow_block", "dirt", "sand", "gravel",
     "clay", "mycelium", "podzol", "sponge", "honeycomb_block", "amethyst_block"],
    ["nether_bricks", "soul_sand", "magma_block", "crying_obsidian", "end_stone", "purpur_block",
     "shroomlight", "basalt", "blackstone", "deepslate", "tuff", "chiseled_stone_bricks"],
]
# 4 columns x 3 rows of option tiles on the red side (x<0); green mirrors them (x>0)
OPTION_X_RED = [-9, -7, -5, -3]
OPTION_X_GREEN = [9, 7, 5, 3]
OPTION_Z = [-4, 0, 4]


def build_guess_arena():
    # clear the old arena and lay a floor
    for x in range(-13, 14):
        for z in range(-9, 10):
            put(x, ARENA_Y, z, "minecraft:smooth_quartz")
            for y in range(ARENA_Y + 1, ARENA_Y + 6):
                put(x, y, z, "minecraft:air")
    # wall between the players
    for z in range(-8, 9):
        for y in range(130, 133):
            put(0, y, z, "minecraft:quartz_block")
    # podiums for the chosen block (one block high, the chosen block sits on top)
    put(RED_PODIUM[0], ARENA_Y + 1, RED_PODIUM[2], "minecraft:polished_deepslate")
    put(GREEN_PODIUM[0], ARENA_Y + 1, GREEN_PODIUM[2], "minecraft:polished_deepslate")


def build_black_wall_and_title():
    for x in range(PANEL_X[0], PANEL_X[1] + 1):
        for y in range(PANEL_Y[0], PANEL_Y[1] + 1):
            put(x, y, PANEL_Z, "minecraft:black_concrete")


def panel_entities(rng):
    """Item frames (buttons) on the north face of the black panel, plus the header."""
    out = {}

    def add(x, z, ent):
        out.setdefault((math.floor(x / 16), math.floor(z / 16)), []).append(ent)

    def stand(text, x, y, z, color="white"):
        uuid = [rng.randrange(-2**31, 2**31) for _ in range(4)]
        add(x, z, {
            "id": (TAG_STRING, "minecraft:armor_stand"),
            "UUID": (TAG_INT_ARRAY, uuid),
            "Pos": (TAG_LIST, (TAG_DOUBLE, [x, y, z])),
            "Motion": (TAG_LIST, (TAG_DOUBLE, [0.0, 0.0, 0.0])),
            "Rotation": (TAG_LIST, (TAG_FLOAT, [0.0, 0.0])),
            "OnGround": (TAG_BYTE, 0), "Invisible": (TAG_BYTE, 1), "Marker": (TAG_BYTE, 1),
            "NoGravity": (TAG_BYTE, 1), "Invulnerable": (TAG_BYTE, 1), "Silent": (TAG_BYTE, 1),
            "CustomName": (TAG_STRING, '{"text":"%s","color":"%s","bold":true}' % (text, color)),
            "CustomNameVisible": (TAG_BYTE, 1),
        })

    def frame(bx, by, name, item):
        uuid = [rng.randrange(-2**31, 2**31) for _ in range(4)]
        x, y, z = bx + 0.5, by + 0.5, PANEL_Z - 0.5 + 0.03
        add(bx, PANEL_Z - 1, {
            "id": (TAG_STRING, "minecraft:item_frame"),
            "UUID": (TAG_INT_ARRAY, uuid),
            "Pos": (TAG_LIST, (TAG_DOUBLE, [x, y, z])),
            "Facing": (TAG_BYTE, 2),
            "TileX": (TAG_INT, bx), "TileY": (TAG_INT, by), "TileZ": (TAG_INT, PANEL_Z - 1),
            "Item": (TAG_COMPOUND, {
                "id": (TAG_STRING, item), "Count": (TAG_BYTE, 1),
                "tag": (TAG_COMPOUND, {"display": (TAG_COMPOUND, {
                    "Name": (TAG_STRING, '{"text":"%s","bold":true}' % name)})}),
            }),
            "ItemRotation": (TAG_BYTE, 0),
            "ItemDropChance": (TAG_FLOAT, 0.0),
            "Invisible": (TAG_BYTE, 1),
            "Fixed": (TAG_BYTE, 1),
        })

    # invisible interaction box in front of the "УГАДАЙ БЛОК" frame (row 0, column 4)
    uuid = [rng.randrange(-2**31, 2**31) for _ in range(4)]
    add(2, PANEL_Z - 1, {
        "id": (TAG_STRING, "minecraft:interaction"),
        "UUID": (TAG_INT_ARRAY, uuid),
        "Pos": (TAG_LIST, (TAG_DOUBLE, [2.5, 66.0, 19.6])),
        "width": (TAG_FLOAT, 1.0),
        "height": (TAG_FLOAT, 1.0),
        "response": (TAG_BYTE, 0),
        "Tags": (TAG_LIST, (TAG_STRING, ["tt_guess"])),
    })

    for r, row in enumerate(CELLS):
        by = PANEL_Y[1] - r                       # top row = y 66
        for c, (name, item) in enumerate(row):
            frame(PANEL_X[0] + c, by, name, item)
    stand("ВЫБОР МИНИ-ИГР", 0.5, 67.6, PANEL_Z - 1.4, "white")
    return out


# ---------- chunk / region writing ----------
BIOME_LOBBY = "minecraft:cherry_grove"
BIOME_MOUNTAIN = "minecraft:stony_peaks"


def parse_state(name):
    if "[" not in name:
        return name, None
    base, props = name[:-1].split("[", 1)
    return base, dict(p.split("=", 1) for p in props.split(","))


def pack(values, bits):
    per = 64 // bits
    pad = (-len(values)) % per
    vals = np.concatenate([values.astype(np.uint64), np.zeros(pad, dtype=np.uint64)])
    vals = vals.reshape(-1, per)
    shifts = (np.arange(per) * bits).astype(np.uint64)
    out = np.bitwise_or.reduce(vals << shifts, axis=1)
    return out.view(np.int64)


def section_nbt(cx, cz, sy):
    x0, z0 = cx * 16 + OFF, cz * 16 + OFF
    y0 = (sy * 16) + YOFF
    sub = grid[x0:x0 + 16, y0:y0 + 16, z0:z0 + 16]
    flat = sub.transpose(1, 2, 0).ravel()          # index = y*256 + z*16 + x
    uniq, inv = np.unique(flat, return_inverse=True)
    palette = []
    for u in uniq:
        base, props = parse_state(names[u])
        entry = {"Name": (TAG_STRING, base)}
        if props:
            entry["Properties"] = (TAG_COMPOUND, {k: (TAG_STRING, v) for k, v in props.items()})
        palette.append(entry)
    bs = {"palette": (TAG_LIST, (TAG_COMPOUND, palette))}
    if len(uniq) > 1:
        bits = max(4, (len(uniq) - 1).bit_length())
        bs["data"] = (TAG_LONG_ARRAY, pack(inv.ravel(), bits))

    # biomes: 4x4x4 cells, index = y*16 + z*4 + x
    cell = np.zeros((4, 4), dtype=object)
    for ci in range(4):
        for cj in range(4):
            wx = cx * 16 + ci * 4 + 2
            wz = cz * 16 + cj * 4 + 2
            cell[ci, cj] = BIOME_LOBBY if math.hypot(wx, wz) < WALL_R else BIOME_MOUNTAIN
    b3 = np.empty((4, 4, 4), dtype=object)     # (y, z, x)
    for yy in range(4):
        b3[yy] = cell.T                        # [z, x]
    bflat = b3.ravel()
    buniq = list(dict.fromkeys(bflat.tolist()))
    bidx = np.array([buniq.index(b) for b in bflat])
    biomes = {"palette": (TAG_LIST, (TAG_STRING, buniq))}
    if len(buniq) > 1:
        bbits = max(1, (len(buniq) - 1).bit_length())
        biomes["data"] = (TAG_LONG_ARRAY, pack(bidx, bbits))

    return {"Y": (TAG_BYTE, sy), "block_states": (TAG_COMPOUND, bs),
            "biomes": (TAG_COMPOUND, biomes)}


def sign_nbt(x, y, z, lines):
    def text(msgs):
        return (TAG_COMPOUND, {"messages": (TAG_LIST, (TAG_STRING, msgs)),
                               "color": (TAG_STRING, "black"),
                               "has_glowing_text": (TAG_BYTE, 0)})
    msgs = (lines + ['""'] * 4)[:4]
    return {"id": (TAG_STRING, "minecraft:sign"), "x": (TAG_INT, x), "y": (TAG_INT, y),
            "z": (TAG_INT, z), "is_waxed": (TAG_BYTE, 0),
            "front_text": text(msgs), "back_text": text(['""'] * 4)}


def heightmaps_nbt(cx, cz):
    """Real heightmaps (9 bits per column, value = top block y + 1 - min_y).
    Without them 1.20.4 finds no ground and puts the player at 0 0 0 inside stone."""
    x0, z0 = cx * 16 + OFF, cz * 16 + OFF
    sub = grid[x0:x0 + 16, :, z0:z0 + 16]                # (x, y, z)
    water = np.array([n.split("[")[0] == "minecraft:water" for n in names])
    leaves = np.array([n.split("[")[0] in ("minecraft:cherry_leaves",) for n in names])
    air = np.array([n == "minecraft:air" for n in names])

    def top(m):                                            # m: (x, y, z) booleans
        rev = m[:, ::-1, :]
        has = m.any(axis=1)
        last = (H - 1) - rev.argmax(axis=1)                # index of highest matching block
        return np.where(has, last + 1, 0)                  # (x, z)

    surface = top(~air[sub])
    ocean = top(~(air | water)[sub])
    no_leaves = top(~(air | leaves)[sub])

    def enc(arr):                                          # to flat z*16+x, packed 9 bits
        return pack(arr.T.ravel(), 9)
    return {
        "MOTION_BLOCKING": (TAG_LONG_ARRAY, enc(surface)),
        "MOTION_BLOCKING_NO_LEAVES": (TAG_LONG_ARRAY, enc(no_leaves)),
        "OCEAN_FLOOR": (TAG_LONG_ARRAY, enc(ocean)),
        "WORLD_SURFACE": (TAG_LONG_ARRAY, enc(surface)),
    }


def chunk_nbt(cx, cz):
    secs = [section_nbt(cx, cz, sy) for sy in range(-4, 20)]
    bes = []
    for (x, y, z), lines in signs.items():
        if x // 16 == cx and z // 16 == cz:
            bes.append(sign_nbt(x, y, z, lines))
    return {
        "DataVersion": (TAG_INT, DATA_VERSION),
        "xPos": (TAG_INT, cx), "zPos": (TAG_INT, cz), "yPos": (TAG_INT, -4),
        "Status": (TAG_STRING, "minecraft:full"),
        "LastUpdate": (TAG_LONG, 0), "InhabitedTime": (TAG_LONG, 0),
        "isLightOn": (TAG_BYTE, 0),
        "sections": (TAG_LIST, (TAG_COMPOUND, secs)),
        "block_entities": (TAG_LIST, (TAG_COMPOUND, bes)),
        "Heightmaps": (TAG_COMPOUND, heightmaps_nbt(cx, cz)),
        "block_ticks": (TAG_LIST, (TAG_END, [])),
        "fluid_ticks": (TAG_LIST, (TAG_END, [])),
        "PostProcessing": (TAG_LIST, (TAG_END, [])),
        "structures": (TAG_COMPOUND, {"starts": (TAG_COMPOUND, {}),
                                      "References": (TAG_COMPOUND, {})}),
    }


def write_region(path, rx, rz):
    locs = bytearray(4096)
    tss = bytearray(4096)
    body = b""
    offset = 2                       # first two sectors are the header
    now = int(time.time())
    for lz in range(32):
        for lx in range(32):
            cx, cz = rx * 32 + lx, rz * 32 + lz
            if cx not in CHUNKS or cz not in CHUNKS:
                continue
            data = zlib.compress(nbt_root("", chunk_nbt(cx, cz)), 6)
            payload = struct.pack(">IB", len(data) + 1, 2) + data   # 2 = zlib
            nsec = (len(payload) + 4095) // 4096
            payload += b"\0" * (nsec * 4096 - len(payload))
            idx = 4 * (lx + lz * 32)
            locs[idx:idx + 4] = struct.pack(">I", (offset << 8) | nsec)
            tss[idx:idx + 4] = struct.pack(">I", now)
            body += payload
            offset += nsec
    with open(path, "wb") as f:
        f.write(bytes(locs) + bytes(tss) + body)


# ---------- floating title: invisible marker armor stands with custom names ----------
TITLE_LINES = [
    ("TIKTOK MINIGAMES", "gold", 65.8),
    ("DEVELOPER: S1NKYY", "aqua", 65.4),
    ("LOBBY", "red", 65.0),
]


def title_entities(rng):
    """Invisible, no-gravity, marker armor stands behind the spawn (x=0.5, z=6.5)."""
    out = []
    for text, color, y in TITLE_LINES:
        uuid = [rng.randrange(-2**31, 2**31) for _ in range(4)]
        out.append({
            "id": (TAG_STRING, "minecraft:armor_stand"),
            "UUID": (TAG_INT_ARRAY, uuid),
            "Pos": (TAG_LIST, (TAG_DOUBLE, [0.5, y, 6.5])),
            "Motion": (TAG_LIST, (TAG_DOUBLE, [0.0, 0.0, 0.0])),
            "Rotation": (TAG_LIST, (TAG_FLOAT, [0.0, 0.0])),
            "OnGround": (TAG_BYTE, 0),
            "Invisible": (TAG_BYTE, 1),
            "Marker": (TAG_BYTE, 1),
            "NoGravity": (TAG_BYTE, 1),
            "Invulnerable": (TAG_BYTE, 1),
            "Silent": (TAG_BYTE, 1),
            "CustomName": (TAG_STRING, '{"text":"%s","color":"%s","bold":true}' % (text, color)),
            "CustomNameVisible": (TAG_BYTE, 1),
        })
    return out


def write_entity_region(path, rx, rz, entities_by_chunk):
    """Writes entities/r.x.z.mca; only chunks listed in entities_by_chunk get data."""
    locs = bytearray(4096)
    tss = bytearray(4096)
    body = b""
    offset = 2
    now = int(time.time())
    for (cx, cz), ents in sorted(entities_by_chunk.items()):
        if cx >> 5 != rx or cz >> 5 != rz:
            continue
        root = {"DataVersion": (TAG_INT, DATA_VERSION),
                "Position": (TAG_INT_ARRAY, [cx, cz]),
                "Entities": (TAG_LIST, (TAG_COMPOUND, ents))}
        data = zlib.compress(nbt_root("", root), 6)
        payload = struct.pack(">IB", len(data) + 1, 2) + data
        nsec = (len(payload) + 4095) // 4096
        payload += b"\0" * (nsec * 4096 - len(payload))
        lx, lz = cx & 31, cz & 31
        idx = 4 * (lx + lz * 32)
        locs[idx:idx + 4] = struct.pack(">I", (offset << 8) | nsec)
        tss[idx:idx + 4] = struct.pack(">I", now)
        body += payload
        offset += nsec
    with open(path, "wb") as f:
        f.write(bytes(locs) + bytes(tss) + body)


def pass_entities(rng):
    """Turn-passing sign next to each side: an armor stand holding a netherite axe + a click box."""
    out = []
    for x, y, z, tag in ((-10.5, 131.0, 6.5, "red"), (10.5, 131.0, -6.5, "green")):
        uuid = [rng.randrange(-2**31, 2**31) for _ in range(4)]
        out.append((x, z, {
            "id": (TAG_STRING, "minecraft:armor_stand"),
            "UUID": (TAG_INT_ARRAY, uuid),
            "Pos": (TAG_LIST, (TAG_DOUBLE, [x, y, z])),
            "Motion": (TAG_LIST, (TAG_DOUBLE, [0.0, 0.0, 0.0])),
            "Rotation": (TAG_LIST, (TAG_FLOAT, [0.0, 0.0])),
            "OnGround": (TAG_BYTE, 0), "Small": (TAG_BYTE, 1), "Marker": (TAG_BYTE, 1),
            "NoGravity": (TAG_BYTE, 1), "Invulnerable": (TAG_BYTE, 1), "Silent": (TAG_BYTE, 1),
            "ShowArms": (TAG_BYTE, 1),
            "HandItems": (TAG_LIST, (TAG_COMPOUND, [
                {"id": (TAG_STRING, "minecraft:netherite_axe"), "Count": (TAG_BYTE, 1)}, {}])),
            "CustomName": (TAG_STRING, '{"text":"Передать ход","color":"yellow","bold":true}'),
            "CustomNameVisible": (TAG_BYTE, 1),
        }))
        uuid2 = [rng.randrange(-2**31, 2**31) for _ in range(4)]
        out.append((x, z, {
            "id": (TAG_STRING, "minecraft:interaction"),
            "UUID": (TAG_INT_ARRAY, uuid2),
            "Pos": (TAG_LIST, (TAG_DOUBLE, [x, y - 0.5, z])),
            "width": (TAG_FLOAT, 1.0),
            "height": (TAG_FLOAT, 2.0),
            "response": (TAG_BYTE, 0),
            "Tags": (TAG_LIST, (TAG_STRING, ["tt_pass"])),
        }))
    return out


def build_regions(out_dir):
    build_terrain()
    build_lobby()
    build_team_pads()
    build_guess_arena()
    build_black_wall_and_title()
    os.makedirs(out_dir, exist_ok=True)
    for old in os.listdir(out_dir):
        if old.endswith(".mca"):
            os.remove(os.path.join(out_dir, old))
    for rx in (-1, 0):
        for rz in (-1, 0):
            write_region(os.path.join(out_dir, f"r.{rx}.{rz}.mca"), rx, rz)

    # entities (title armor stands) go to the sibling entities/ folder
    ent_dir = os.path.join(os.path.dirname(os.path.abspath(out_dir)), "entities")
    os.makedirs(ent_dir, exist_ok=True)
    for old in os.listdir(ent_dir):
        if old.endswith(".mca"):
            os.remove(os.path.join(ent_dir, old))
    ents = {}
    for (cx, cz), lst in panel_entities(random.Random(12)).items():
        ents.setdefault((cx, cz), []).extend(lst)
    for ent in title_entities(random.Random(11)):
        ents.setdefault((0, 0), []).append(ent)
    for x, z, ent in pass_entities(random.Random(13)):
        ents.setdefault((math.floor(x / 16), math.floor(z / 16)), []).append(ent)
    for rx in (-1, 0):
        for rz in (-1, 0):
            if any(cx >> 5 == rx and cz >> 5 == rz for (cx, cz) in ents):
                write_entity_region(os.path.join(ent_dir, f"r.{rx}.{rz}.mca"), rx, rz, ents)
    print("regions written to", os.path.normpath(out_dir), "| palette size", len(names))


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    build_regions(os.path.join(here, "..", "worlds", "tiktok-minigames", "region"))
