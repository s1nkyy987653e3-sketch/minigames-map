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


# ---------- icon (64x64 pixel art: isometric glowing block in TikTok colours) ----------
def icon(path):
    import random
    from PIL import ImageFilter
    S = 64
    rnd = random.Random(7)
    img = Image.new("RGB", (S, S))
    px = img.load()
    top_bg, bot_bg = (20, 8, 40), (60, 10, 60)
    for y in range(S):
        for x in range(S):
            t = y / (S - 1)
            px[x, y] = tuple(int(top_bg[i] + (bot_bg[i] - top_bg[i]) * t) for i in range(3))

    # cube faces
    top = [(32, 10), (54, 21), (32, 32), (10, 21)]
    left = [(10, 21), (32, 32), (32, 56), (10, 45)]
    right = [(32, 32), (54, 21), (54, 45), (32, 56)]
    faces = [
        (top, (37, 244, 238), (150, 255, 250)),     # cyan top
        (left, (255, 45, 122), (255, 120, 170)),    # pink left
        (right, (150, 20, 110), (200, 50, 150)),    # magenta right
    ]
    d = ImageDraw.Draw(img)
    for poly, base, light in faces:
        d.polygon(poly, fill=base)
        # pixel texture: scattered lighter pixels
        mask = Image.new("L", (S, S), 0)
        ImageDraw.Draw(mask).polygon(poly, fill=255)
        for _ in range(60):
            x, y = rnd.randrange(S), rnd.randrange(S)
            if mask.getpixel((x, y)):
                img.putpixel((x, y), light if rnd.random() < 0.5 else tuple(max(0, c - 25) for c in base))

    # black outlines on edges
    d = ImageDraw.Draw(img)
    edges = [(10, 21), (32, 10), (54, 21), (54, 45), (32, 56), (10, 45), (10, 21)]
    d.line(edges, fill=(15, 5, 20), width=2)
    d.line([(32, 32), (32, 56)], fill=(15, 5, 20), width=2)
    d.line([(10, 21), (32, 32), (54, 21)], fill=(15, 5, 20), width=2)

    # white glint on top-left
    d.line([(20, 19), (28, 15)], fill=(255, 255, 255), width=1)

    # sparkles
    for (x, y) in [(6, 6), (56, 8), (8, 56), (57, 55)]:
        d.rectangle((x, y, x + 1, y + 1), fill=(255, 230, 60))
        d.point([(x - 1, y + 0), (x + 2, y + 1)], fill=(255, 230, 60))

    img.save(path, "PNG")


def main():
    os.makedirs(OUT, exist_ok=True)
    with gzip.open(os.path.join(OUT, "level.dat"), "wb") as f:
        f.write(level_dat())
    icon(os.path.join(OUT, "icon.png"))
    print("created", os.path.normpath(OUT))


if __name__ == "__main__":
    main()
