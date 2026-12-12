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
    if tag == TAG_STRING:
        return _str(value)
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
        "DataVersion": (TAG_INT, 4189),          # Minecraft 1.21.4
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
        "SpawnY": (TAG_INT, -63),                # one block above the bedrock floor
        "SpawnZ": (TAG_INT, 0),
        "SpawnAngle": (TAG_INT, 0),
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


# ---------- icon (64x64 pixel art, TikTok-style gradient + music note) ----------
def icon(path):
    S = 64
    img = Image.new("RGB", (S, S))
    px = img.load()
    pink, cyan = (255, 45, 122), (37, 244, 238)
    for y in range(S):
        for x in range(S):
            t = (x + y) / (2 * (S - 1))
            px[x, y] = tuple(int(pink[i] + (cyan[i] - pink[i]) * t) for i in range(3))

    # note mask: head + stem + flag
    mask = Image.new("L", (S, S), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((12, 38, 30, 52), fill=255)        # note head
    md.rectangle((26, 12, 32, 45), fill=255)      # stem
    md.polygon([(32, 12), (32, 22), (48, 30), (50, 36), (44, 32), (32, 26)], fill=255)  # flag
    md.rectangle((26, 12, 27, 13), fill=0)

    # black outline (dilate mask by 2px)
    outline = mask.filter(__import__("PIL.ImageFilter", fromlist=["MaxFilter"]).MaxFilter(5))
    img.paste((20, 10, 30), (0, 0), outline)
    # drop shadow offset
    shadow = Image.new("L", (S, S), 0)
    shadow.paste(mask, (2, 2))
    img.paste((60, 0, 40), (0, 0), shadow.point(lambda v: 90 if v else 0))
    img.paste((255, 255, 255), (0, 0), mask)

    # shine highlight on the head
    hl = ImageDraw.Draw(img)
    hl.rectangle((16, 41, 19, 43), fill=(255, 220, 240))

    # Minecraft-style sparkle blocks (pixel dots)
    for (x, y, c) in [(6, 6, (255, 230, 60)), (54, 52, (120, 255, 120)),
                      (56, 8, (255, 230, 60)), (5, 54, (120, 255, 120))]:
        hl.rectangle((x, y, x + 2, y + 2), fill=c)

    img = img.resize((S, S), Image.NEAREST)
    img.save(path, "PNG")


def main():
    os.makedirs(OUT, exist_ok=True)
    with gzip.open(os.path.join(OUT, "level.dat"), "wb") as f:
        f.write(level_dat())
    icon(os.path.join(OUT, "icon.png"))
    print("created", os.path.normpath(OUT))


if __name__ == "__main__":
    main()
