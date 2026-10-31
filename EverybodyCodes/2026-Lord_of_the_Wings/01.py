#!/usr/bin/env python3
"""Calculate the additional pine cones required for each defensive ring."""

import math


def read_puzzle_input() -> list:
    """Read the three comma-separated puzzle input sections."""
    with open("01.in", "r", encoding="utf-8") as file:
        return file.read().strip().split("\n\n")


def part_one(data: list) -> int:
    """Return the cones needed to complete each outpost's filled square.

    A filled square with side length s requires s² cones. Find the smallest
    integer s for which s² is at least the outpost's current cone count.
    """
    pinecones = [int(x) for x in data[0].split(",")]
    total = 0

    for pc in pinecones:
        root = math.isqrt(pc)
        if root * root < pc:
            root += 1
        total += root * root - pc

    return total


def part_two(data: list) -> int:
    """Return the cones needed to complete each outpost's square frame.

    A frame of side length s uses s² - (s - 2)² = 4(s - 1) cones.
    Valid frame counts are therefore multiples of four, starting at eight.
    """
    pinecones = [int(x) for x in data[1].split(",")]
    total = 0

    for pc in pinecones:
        next_frame = max(8, ((pc + 3) // 4) * 4)
        total += next_frame - pc

    return total


def part_three(data: list) -> int:
    """Return the cones needed for a filled odd square with an empty center.

    A valid formation has an odd side length s (at least 3) and uses s² - 1
    cones. Integer square-root arithmetic finds the smallest suitable side
    without relying on floating-point precision.
    """
    pinecones = [int(x) for x in data[2].split(",")]
    total = 0

    for pc in pinecones:
        target = pc + 1
        side = math.isqrt(target)

        # Round up to the smallest side whose square is at least pc + 1.
        if side * side < target:
            side += 1

        # The side must be odd, and the smallest valid side is 3.
        if side < 3:
            side = 3
        elif side % 2 == 0:
            side += 1

        required = side * side - 1
        total += required - pc

    return total


if __name__ == "__main__":
    data = read_puzzle_input()
    print("Part 1:", part_one(data))  # 1277
    print("Part 2:", part_two(data))  # 297
    print("Part 3:", part_three(data))  # 637995
