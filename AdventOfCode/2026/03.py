#!/usr/bin/env python


def read_puzzle_input() -> list:
    with open("03.in", "r") as file:
        return file.read().splitlines()


def parse_rows(data: list) -> tuple:
    # Each row becomes an int bitmask: bit c is set when column c holds a tree.
    lines = [line for line in data if line]
    width = max(len(line) for line in lines)
    rows = [sum(1 << c for c, ch in enumerate(line) if ch == "#") for line in lines]
    return rows, width


def part_one(data: list) -> int:
    rows, width = parse_rows(data)
    height = len(rows)
    total = 0
    for r1 in range(height):
        a = rows[r1]
        if not a:
            continue
        for side in range(1, min(height - r1, width)):
            # top-left at bit c, top-right at c+side, bottom row likewise
            b = rows[r1 + side]
            total += (a & (a >> side) & b & (b >> side)).bit_count()
    return total


def part_two(data: list) -> int:
    # Every square has exactly one side (dr, dc) with dr > 0 and dc >= 0.
    # Corners, taking p1 = (r1, c):
    #   p1 = (r1,           c)
    #   p2 = (r1 + dr,      c + dc)
    #   p3 = (r1 + dr - dc, c + dc + dr)
    #   p4 = (r1 - dc,      c + dr)
    # For fixed (r1, dr, dc), shifting the row bitmasks lines up all four
    # corners for every column c at once, and bit_count() adds them up.
    rows, width = parse_rows(data)
    height = len(rows)
    total = 0
    for r1 in range(height):
        a = rows[r1]
        if not a:
            continue
        for dc in range(min(r1 + 1, width)):
            d = rows[r1 - dc]
            if not d:
                continue
            for dr in range(1, min(height - r1, width - dc)):
                ad = a & (d >> dr)
                if not ad:
                    continue
                total += (ad & (rows[r1 + dr] >> dc) & (rows[r1 + dr - dc] >> (dc + dr))).bit_count()
    return total


if __name__ == "__main__":
    data = read_puzzle_input()
    print("Part 1:", part_one(data))  # 380
    print("Part 2:", part_two(data))  # 1980
