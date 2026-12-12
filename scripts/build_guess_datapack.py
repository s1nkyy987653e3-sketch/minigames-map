#!/usr/bin/env python3
"""Writes the Guess the Block functions that place one of 4 block sets on both sides."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_lobby import ARENA_SETS, OPTION_X_RED, OPTION_X_GREEN, OPTION_Z, ARENA_Y  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "worlds", "tiktok-minigames",
                    "datapacks", "tiktok-lobby", "data", "tiktok", "functions", "guess")


def main():
    os.makedirs(ROOT, exist_ok=True)
    for i, blocks in enumerate(ARENA_SETS):
        lines = [f"# block set {i}: same 12 blocks in front of both players"]
        k = 0
        for z in OPTION_Z:
            for xr, xg in zip(OPTION_X_RED, OPTION_X_GREEN):
                b = "minecraft:" + blocks[k]
                k += 1
                lines.append(f"setblock {xr} {ARENA_Y + 1} {z} {b}")
                lines.append(f"setblock {xg} {ARENA_Y + 1} {z} {b}")
        with open(os.path.join(ROOT, f"set{i}.mcfunction"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    print("written", os.path.normpath(ROOT))


if __name__ == "__main__":
    main()
