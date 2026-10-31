#!/usr/bin/env python
"""Stitch pattern puzzle (03) - isolated tiles on a stitched floor.

Input (03.in) has three blocks separated by blank lines, one per part. Each
block holds four key=value lines:

    width=30
    height=10
    horizontal-offsets=10011
    vertical-offsets=11011

Model
-----
The floor is a width x height grid of tiles. Horizontal grid lines run at
y = 0..height and vertical grid lines at x = 0..width. Each line gets its
offset digit from the matching offsets sequence, repeated cyclically.

    * Horizontal line y has a stitch under tile column x when
      x % 2 == h[y % len(h)].
    * Vertical line x has a stitch beside tile row y when
      y % 2 == v[x % len(v)].

A tile (x, y) is isolated when all four of its edges are stitches. Since
top/bottom are lines y and y+1, and left/right are lines x and x+1, that
works out to:

    h[y] == h[y+1] == x % 2      (cyclic indices)
    v[x] == v[x+1] == y % 2      (cyclic indices)

Colouring
---------
The regions can be 2-coloured. A tile's colour is the parity of the number of
stitches crossed on any path from tile (0, 0). We use the path "along row 0 to
column x, then down column x", which splits the colour into two parts:

    colour(x, y) = R(x) XOR C(y, x % 2)

    R(x)    = parity of vertical stitches crossed along row 0. Line i has a
              stitch at row 0 exactly when v[i] == 0.
    C(y, p) = parity of horizontal stitches crossed going down a column of
              parity p. Line j has a stitch there exactly when h[j] == p.

Speeding it up (Part 3)
-----------------------
The isolated-tile conditions and both parities depend on position only through
the offset sequences and x % 2 / y % 2, so everything is periodic. The y axis
is tallied into a small table (see y_table), then the x axis is walked for one
period and the result multiplied out. Cost is O(lcm(2, len)) per axis no matter
how large the floor is.
"""

from math import lcm


def read_puzzle_input() -> list:
    """Read 03.in and split it into one text block per puzzle part."""
    with open("03.in", "r") as file:
        return file.read().split("\n\n")


def parse_notes(block: str) -> dict:
    """Parse one block of key=value lines into a notes dict.

    Returns {"width": int, "height": int, "h": [int, ...], "v": [int, ...]}
    where "h" is horizontal-offsets and "v" is vertical-offsets, one int per
    digit. Lookup is by key name, so line order doesn't matter.
    """
    notes = {}
    for line in block.strip().splitlines():
        key, value = line.strip().split("=")
        notes[key] = value
    return {
        "width": int(notes["width"]),
        "height": int(notes["height"]),
        "h": [int(c) for c in notes["horizontal-offsets"]],
        "v": [int(c) for c in notes["vertical-offsets"]],
    }


def y_table(h: list, height: int) -> list:
    """Summarise the vertical (y) axis of the floor.

    Returns a table t where t[p][b][c] is the number of rows y (0..height-1)
    that satisfy all of:

        * h[y] == h[y+1] == p   - top and bottom edges are stitched for
                                  columns whose x % 2 == p
        * y % 2 == b            - the parity the left/right edges require
        * the column colour parity C(y, p) == c

    Callers combine this with the x axis: for a column x, p is x % 2 and b is
    v[x], so the table gives the number of isolated tiles in that column,
    split by the y-dependent part of the colour.
    """
    n_h = len(h)
    # Base period lcm(2, n_h) makes y % 2 and the offset index repeat. The
    # number of stitches per base period can be odd, which would flip the
    # colour parity every period, so use two base periods to be safe.
    period = 2 * lcm(2, n_h)

    def tally(n: int) -> list:
        """Count rows y in range(n), starting from colour parity 0 at y = 0."""
        t = [[[0, 0], [0, 0]], [[0, 0], [0, 0]]]
        # cp[p] = parity of horizontal stitches crossed so far going down a
        # column of parity p. Only lines with h == p cross such a column.
        cp = [0, 0]
        for y in range(n):
            if y > 0:
                # Crossing horizontal line y (the top edge of row y).
                cp[h[y % n_h]] ^= 1
            if h[y % n_h] == h[(y + 1) % n_h]:
                p = h[y % n_h]
                t[p][y % 2][cp[p]] += 1
        return t

    # Count whole periods once and multiply, then add the leftover rows.
    full, rem = divmod(height, period)
    t_full, t_rem = tally(period), tally(rem)
    return [
        [[full * t_full[p][b][c] + t_rem[p][b][c] for c in range(2)] for b in range(2)]
        for p in range(2)
    ]


def colour_split(notes: dict) -> list:
    """Count isolated tiles by colour.

    Returns [count_colour_0, count_colour_1]. Which colour is called 0 is
    arbitrary (it is the colour of tile (0, 0)), so only the sizes of the two
    groups matter, not which is which.
    """
    width, height = notes["width"], notes["height"]
    h, v = notes["h"], notes["v"]
    n_v = len(v)
    # Same two-base-periods reasoning as in y_table, applied to the x axis.
    period = 2 * lcm(2, n_v)
    table = y_table(h, height)

    def tally(n: int) -> list:
        """Colour totals for columns x in range(n), with R(0) = 0."""
        totals = [0, 0]
        r = 0  # R(x): parity of vertical stitches crossed along row 0
        for x in range(n):
            if x > 0 and v[x % n_v] == 0:
                # Vertical line x is stitched at row 0 only when v == 0.
                r ^= 1
            if v[x % n_v] == v[(x + 1) % n_v]:
                # Left and right edges agree: column x can hold isolated
                # tiles in rows where y % 2 == b, if the top/bottom edges
                # also match this column's parity p.
                b, p = v[x % n_v], x % 2
                for c in range(2):
                    # Final colour = R(x) XOR C, so flip the bucket by r.
                    totals[c ^ r] += table[p][b][c]
        return totals

    # Whole periods are identical, so tally one and multiply; add the
    # leftover columns separately.
    full, rem = divmod(width, period)
    t_full, t_rem = tally(period), tally(rem)
    return [full * t_full[c] + t_rem[c] for c in range(2)]


def part_one(data: list) -> int:
    """Total number of isolated tiles (both colours) for block 0."""
    return sum(colour_split(parse_notes(data[0])))


def part_two(data: list) -> int:
    """Size of the larger colour group of isolated tiles for block 1."""
    return max(colour_split(parse_notes(data[1])))


def part_three(data: list) -> int:
    """Same as part two, on the much larger floor in block 2."""
    return max(colour_split(parse_notes(data[2])))


if __name__ == "__main__":
    data = read_puzzle_input()
    print("Part 1:", part_one(data))  # 222
    print("Part 2:", part_two(data))  # 14990
    print("Part 3:", part_three(data))  # 484680239270695
