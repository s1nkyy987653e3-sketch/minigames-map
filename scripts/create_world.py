#!/usr/bin/env python3
"""Creates an empty Minecraft Java Edition world: 'TikTok Minigames'.

Output: worlds/tiktok-minigames/{level.dat, icon.png}
Copy the folder into .minecraft/saves/ to play it.
Only the Python standard library + Pillow (for the icon) are used.
"""
import gzip
import io
import os
import struct
import time
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "worlds", "tiktok-minigames")
WORLD_NAME = "TikTok Minigames"

# ---------- minimal NBT writer ----------
TAG_END, TAG_BYTE, TAG_INT, TAG_LONG, TAG_STRING, TAG_LIST, TAG_COMPOUND = 0, 1, 3, 4, 8, 9, 10
TAG_FLOAT, TAG_DOUBLE, TAG_INT_ARRAY, TAG_LONG_ARRAY = 5, 6, 11, 12


def _str(s):
    b = s.encode("utf-8")
    return struct.pack(">H", len(b)) + b


def _payload(tag, value):
    if tag == TAG_BYTE:
        return struct.pack(">b", value)
    if tag == TAG_INT:
        return struct.pack(">i", value)
    if tag == TAG_LONG:
        return struct.pack(">q", value)
    if tag == TAG_FLOAT:
        return struct.pack(">f", value)
    if tag == TAG_DOUBLE:
        return struct.pack(">d", value)
    if tag == TAG_STRING:
        return _str(value)
    if tag == TAG_INT_ARRAY:  # value: list of ints
        return struct.pack(">i", len(value)) + b"".join(struct.pack(">i", v) for v in value)
    if tag == TAG_LONG_ARRAY:  # value: numpy int64 array
        return struct.pack(">i", len(value)) + value.astype(">i8").tobytes()
    if tag == TAG_LIST:
        elem_tag, items = value
        out = struct.pack(">bi", elem_tag, len(items))
        for it in items:
            out += _payload(elem_tag, it)
        return out
    if tag == TAG_COMPOUND:
        out = b""
        for name, (t, v) in value.items():
            out += struct.pack(">b", t) + _str(name) + _payload(t, v)
        return out + struct.pack(">b", TAG_END)
    raise ValueError(tag)


def nbt_root(name, compound):
    return struct.pack(">b", TAG_COMPOUND) + _str(name) + _payload(TAG_COMPOUND, compound)


# ---------- level.dat ----------
def level_dat():
    now_ms = int(time.time() * 1000)
    data = {
        "DataVersion": (TAG_INT, 3700),          # Minecraft 1.20.4
        "version": (TAG_INT, 19133),
        "LevelName": (TAG_STRING, WORLD_NAME),
        "GameType": (TAG_INT, 1),                # creative
        "Difficulty": (TAG_BYTE, 0),             # peaceful
        "DifficultyLocked": (TAG_BYTE, 0),
        "hardcore": (TAG_BYTE, 0),
        "allowCommands": (TAG_BYTE, 1),
        "initialized": (TAG_BYTE, 1),
        "raining": (TAG_BYTE, 0),
        "thundering": (TAG_BYTE, 0),
        "Time": (TAG_LONG, 0),
        "DayTime": (TAG_LONG, 6000),
        "LastPlayed": (TAG_LONG, now_ms),
        "SpawnX": (TAG_INT, 0),
        "SpawnY": (TAG_INT, 64),                 # on the lobby floor
        "SpawnZ": (TAG_INT, 10),                 # player looks toward the mountains (+Z)
        "SpawnAngle": (TAG_FLOAT, 0.0),          # yaw 0 = facing south (+Z), back to the tree
        # datapack shipped in datapacks/tiktok-lobby (team pads, chat messages, Guess the Block)
        "DataPacks": (TAG_COMPOUND, {
            "Enabled": (TAG_LIST, (TAG_STRING, ["vanilla", "file/tiktok-lobby"])),
            "Disabled": (TAG_LIST, (TAG_STRING, [])),
        }),
        # singleplayer restores the player from this compound (empty -> joins at 0 0 0)
        "Player": (TAG_COMPOUND, {
            "Pos": (TAG_LIST, (TAG_DOUBLE, [0.5, 64.0, 10.5])),
            "Motion": (TAG_LIST, (TAG_DOUBLE, [0.0, 0.0, 0.0])),
            "Rotation": (TAG_LIST, (TAG_FLOAT, [0.0, 0.0])),
            "OnGround": (TAG_BYTE, 1),
            "Dimension": (TAG_STRING, "minecraft:overworld"),
            "Health": (TAG_FLOAT, 20.0),
            "foodLevel": (TAG_INT, 20),
            "playerGameType": (TAG_INT, 1),
            "SpawnX": (TAG_INT, 0), "SpawnY": (TAG_INT, 64), "SpawnZ": (TAG_INT, 10),
            "SpawnForced": (TAG_BYTE, 1),
        }),
        # newer Minecraft versions read the spawn from this compound instead of SpawnX/Y/Z
        "spawn": (TAG_COMPOUND, {
            "pos": (TAG_INT_ARRAY, [0, 64, 10]),
            "yaw": (TAG_FLOAT, 0.0),
            "pitch": (TAG_FLOAT, 0.0),
            "dimension": (TAG_STRING, "minecraft:overworld"),
        }),
        "WorldBorder": (TAG_COMPOUND, {          # matches the barrier ring + mountains
            "CenterX": (TAG_DOUBLE, 0.0),
            "CenterZ": (TAG_DOUBLE, 0.0),
            "Size": (TAG_DOUBLE, 220.0),
            "SafeZone": (TAG_DOUBLE, 5.0),
            "DamagePerBlock": (TAG_DOUBLE, 0.2),
            "WarningBlocks": (TAG_INT, 5),
            "WarningTime": (TAG_INT, 15),
        }),
        "WorldGenSettings": (TAG_COMPOUND, {
            "bonus_chest": (TAG_BYTE, 0),
            "seed": (TAG_LONG, 1337),
            "generate_features": (TAG_BYTE, 0),
            "dimensions": (TAG_COMPOUND, {
                "minecraft:overworld": (TAG_COMPOUND, {
                    "type": (TAG_STRING, "minecraft:overworld"),
                    "generator": (TAG_COMPOUND, {
                        "type": (TAG_STRING, "minecraft:flat"),
                        "settings": (TAG_COMPOUND, {
                            "biome": (TAG_STRING, "minecraft:the_void"),
                            "features": (TAG_BYTE, 0),
                            "lakes": (TAG_BYTE, 0),
                            "structure_overrides": (TAG_STRING, ""),
                            # a single bedrock floor at y=-64, nothing else
                            "layers": (TAG_LIST, (TAG_COMPOUND, [
                                {"block": (TAG_STRING, "minecraft:bedrock"),
                                 "height": (TAG_INT, 1)},
                            ])),
                        }),
                    }),
                }),
            }),
        }),
    }
    return nbt_root("", {"Data": (TAG_COMPOUND, data)})


# ---------- icon (64x64 pixel-art logo: "TIKTOK / MINI / GAMES") ----------
FONT = {  # 3x5 pixel font, each row is 3 bits
    "T": ["111", "010", "010", "010", "010"],
    "I": ["111", "010", "010", "010", "111"],
    "K": ["101", "101", "110", "101", "101"],
    "O": ["111", "101", "101", "101", "111"],
    "M": ["101", "111", "111", "101", "101"],
    "N": ["101", "111", "111", "111", "101"],
    "G": ["111", "100", "101", "101", "111"],
    "A": ["010", "101", "111", "101", "101"],
    "E": ["111", "100", "111", "100", "111"],
    "S": ["111", "100", "111", "001", "111"],
}
LETTER_COLORS = [(255, 45, 122), (37, 244, 238), (255, 230, 60), (255, 255, 255),
                 (120, 255, 120), (37, 244, 238)]


def icon(path):
    S, SC = 64, 2                     # 64px canvas, each font pixel = 2px
    img = Image.new("RGB", (S, S))
    px = img.load()
    a, b = (255, 45, 122), (37, 244, 238)
    for y in range(S):
        for x in range(S):
            t = (x + y) / (2 * (S - 1))
            px[x, y] = tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

    lines = ["TIKTOK", "MINI", "GAMES"]
    glyph_w, glyph_h, gap = 3 * SC + SC, 5 * SC, 3   # letter advance = 3 cols + 1 space
    line_h = glyph_h + gap * 2
    top = (S - (len(lines) * line_h - gap * 2)) // 2
    cells = []                                       # (x, y, color)
    idx = 0
    for li, text in enumerate(lines):
        width = len(text) * glyph_w - SC
        x0 = (S - width) // 2
        y0 = top + li * line_h
        for ci, ch in enumerate(text):
            color = LETTER_COLORS[idx % len(LETTER_COLORS)]
            idx += 1
            for ry, row in enumerate(FONT[ch]):
                for rx, bit in enumerate(row):
                    if bit == "1":
                        cells.append((x0 + ci * glyph_w + rx * SC, y0 + ry * SC, color))

    d = ImageDraw.Draw(img)
    # dark outline: draw each cell's black border first
    for (x, y, _) in cells:
        d.rectangle((x - 1, y - 1, x + SC, y + SC), fill=(20, 5, 30))
    for (x, y, c) in cells:
        d.rectangle((x, y, x + SC - 1, y + SC - 1), fill=c)

    img.save(path, "PNG")


def main():
    os.makedirs(OUT, exist_ok=True)
    with gzip.open(os.path.join(OUT, "level.dat"), "wb") as f:
        f.write(level_dat())
    icon(os.path.join(OUT, "icon.png"))
    from build_lobby import build_regions
    build_regions(os.path.join(OUT, "region"))
    print("created", os.path.normpath(OUT))


if __name__ == "__main__":
    main()
