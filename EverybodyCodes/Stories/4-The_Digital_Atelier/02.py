#!/usr/bin/env python
"""Beacon illumination puzzle (02.py).

The input file "02.in" holds three blocks separated by blank lines. Each
block is a list of "KEY = VALUE" lines:

    START = [x,y]    starting coordinate
    A = [x,y]        beacon positions (A, B and C)
    B = [x,y]
    C = [x,y]
    MOVES = ABCA...  sequence of beacons to move toward (parts 1 and 2 only)

A "move" toward a beacon goes from the current point to the midpoint between
it and that beacon, using floor division on each axis. Every point visited is
"illuminated". A "firefly" is a cell that is orthogonally adjacent to at
least one illuminated cell but is not illuminated itself.

    Part 1: count illuminated points after following block 1's MOVES.
    Part 2: count fireflies after following block 2's MOVES.
    Part 3: count fireflies after flood-filling every point reachable from
            block 3's START by any sequence of moves toward A, B or C.
"""

# Offsets to the four orthogonal neighbors of a cell: left, right, up, down.
DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def read_puzzle_input() -> list:
    """Read "02.in" and return its blocks as a list of raw strings.

    Blocks are separated by a blank line, so index 0/1/2 correspond to
    parts 1/2/3.
    """
    with open("02.in", "r") as file:
        return file.read().split("\n\n")


def parse_point(text: str) -> tuple:
    """Convert a string like "[3,-7]" into an (x, y) tuple of ints."""
    return tuple(map(int, text.strip("[]").split(",")))


def parse_block(block: str) -> tuple:
    """Parse one input block.

    Args:
        block: Text made of "KEY = VALUE" lines.

    Returns:
        A (start, beacons, moves) tuple where:
            start   is the (x, y) starting point,
            beacons is a dict mapping "A", "B" and "C" to (x, y) points,
            moves   is the MOVES string, or "" if the block has none.
    """
    notes = {}

    # Split each line on the first "=" only, so values may contain "=".
    for line in block.splitlines():
        key, value = line.split("=", 1)
        notes[key.strip()] = value.strip()

    start = parse_point(notes["START"])
    beacons = {name: parse_point(notes[name]) for name in "ABC"}
    return start, beacons, notes.get("MOVES", "")


def count_fireflies(illuminated: set) -> int:
    """Count cells next to an illuminated cell that are not illuminated.

    Collects every orthogonal neighbor of every illuminated point, then
    removes the illuminated points themselves. A set is used so a cell
    touching several illuminated cells is only counted once.

    Args:
        illuminated: Set of (x, y) points that are lit.
    """
    neighbors = {(x + dx, y + dy) for x, y in illuminated for dx, dy in DIRECTIONS}
    return len(neighbors - illuminated)


def get_illuminated(block: str) -> set:
    """Follow a block's MOVES and return every point visited, as a set.

    The starting point counts as illuminated. Each move jumps to the
    floor-divided midpoint between the current point and the chosen beacon.
    """
    (x, y), beacons, moves = parse_block(block)
    illuminated = {(x, y)}

    for move in moves:
        bx, by = beacons[move]
        x = (x + bx) // 2
        y = (y + by) // 2
        illuminated.add((x, y))

    return illuminated


def part_one(data: list) -> int:
    """Return the number of distinct illuminated points in block 1."""
    return len(get_illuminated(data[0]))


def part_two(data: list) -> int:
    """Return the number of fireflies around block 2's illuminated points."""
    return count_fireflies(get_illuminated(data[1]))


def part_three(data: list) -> int:
    """Return the firefly count for the full reachable region of block 3.

    Instead of following a fixed MOVES string, this explores every point
    reachable from START by moving toward any beacon, using an iterative
    depth-first flood fill. The `illuminated` set doubles as the visited set,
    so each point is processed once and the search terminates when no new
    points appear.
    """
    start, beacons, _ = parse_block(data[2])
    beacons = tuple(beacons.values())  # only the positions matter here

    illuminated = {start}
    pending = [start]  # stack of points whose moves haven't been explored

    while pending:
        x, y = pending.pop()

        for bx, by in beacons:
            position = ((x + bx) // 2, (y + by) // 2)

            # Only queue points we haven't seen before.
            if position not in illuminated:
                illuminated.add(position)
                pending.append(position)

    return count_fireflies(illuminated)


if __name__ == "__main__":
    data = read_puzzle_input()
    print("Part 1:", part_one(data))  # 69
    print("Part 2:", part_two(data))  # 1701
    print("Part 3:", part_three(data))  # 15843
