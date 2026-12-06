#!/usr/bin/env python
"""Day 6: untangling the airfield lighting grid.

The puzzle input describes an N x N grid of lights as an unordered list of
wires ("7-8", "5-7,6,2", ...). Only the connections are given, not where
each light sits.

Part 1: find the ID of the light exactly in the middle of the grid.
Part 2: lay the grid out on real coordinates, rotated/flipped so that lights
        1, 2 and 3 land on fixed anchor points, then report where light 2026
        ends up.

The key fact both parts rely on is how many wires each light has:
    corner lights  -> 2 wires
    edge lights    -> 3 wires
    interior lights-> 4 wires
"""
from collections import deque


def read_puzzle_input() -> list:
    """Read 06.in and return its lines."""
    with open("06.in", "r") as file:
        return file.read().splitlines()


def parse(data: list) -> dict:
    """Build an adjacency map {light_id: set of connected light_ids}.

    Each line is "ID-ID,ID,...". Wires are undirected, so every connection is
    added in both directions. A light may only appear on the right-hand side
    of other lines, which is why setdefault is used for both ends.
    IDs stay as strings; they are only converted to int for the final answer.
    """
    adj = {}
    for line in data:
        if not line.strip():
            continue  # tolerate blank lines (e.g. a trailing newline)
        node, rest = line.strip().split("-")
        for other in rest.split(","):
            adj.setdefault(node, set()).add(other)
            adj.setdefault(other, set()).add(node)
    return adj


def unfold(adj: dict) -> dict:
    """Recover the grid layout: return {light_id: (row, col)}.

    The layout comes out in an arbitrary one of the 8 possible orientations
    (rotations and mirror images); place() fixes the orientation afterwards.

    Algorithm:
      1. Pick a corner (any light with exactly 2 wires). Its two neighbors
         define the directions of row 0 and column 0.
      2. Walk along each of those two edges to fill in row 0 and column 0.
      3. Fill the rest row by row: the light at (r, c) is the only light
         wired to both (r-1, c) and (r, c-1), other than (r-1, c-1). Those
         four lights form one square of wire.
    Runs in O(N^2), i.e. linear in the number of lights.
    """
    n = round(len(adj) ** 0.5)  # side length of the grid
    # min() just makes the choice deterministic; any corner would work.
    corner = min(k for k, v in adj.items() if len(v) == 2)
    a, b = sorted(adj[corner])  # first light along each of the two edges

    def walk_edge(start, first):
        """Return the n lights along one edge, starting at the corner.

        From each edge light, the next one is the only neighbor that hasn't
        been visited yet and is also on the edge (< 4 wires). An edge light's
        other neighbors are the one we came from (already seen) and one
        interior light (4 wires), so both get filtered out.
        """
        line, seen = [start, first], {start, first}
        while len(line) < n:
            nxt = [x for x in adj[line[-1]] if x not in seen and len(adj[x]) < 4]
            # Exactly one way forward in a clean grid; anything else means a
            # malformed input. The message shows where it got stuck.
            assert len(nxt) == 1, (line[-1], nxt)
            line.append(nxt[0])
            seen.add(nxt[0])
        return line

    # Seed the top row and the left column ((0, 0) is set by both, same value).
    grid = {(0, c): x for c, x in enumerate(walk_edge(corner, a))}
    grid.update({(r, 0): x for r, x in enumerate(walk_edge(corner, b))})

    # Fill the rest one square at a time. Lights above and to the left of
    # (r, c) are both wired to two lights: the diagonal (r-1, c-1), which
    # is already placed, and (r, c), the one we're looking for.
    for r in range(1, n):
        for c in range(1, n):
            common = adj[grid[r - 1, c]] & adj[grid[r, c - 1]]
            common.discard(grid[r - 1, c - 1])
            assert len(common) == 1, (r, c, common)
            grid[r, c] = common.pop()

    # Every light should have been placed exactly once.
    assert len(set(grid.values())) == len(adj)
    # Invert {(row, col): id} to {id: (row, col)} for lookups by ID.
    return {x: rc for rc, x in grid.items()}


def xform(rc: tuple, swap: bool, s1: int, s2: int) -> tuple:
    """Apply one of the 8 rotations/flips to a (row, col) position.

    swap exchanges the two axes (a mirror along the diagonal); s1 and s2
    (each +1 or -1) mirror each axis. 2 x 2 x 2 = 8 combinations, which is
    every way to rotate or flip a square: 4 rotations x (flipped or not).
    """
    r, c = (rc[1], rc[0]) if swap else rc
    return s1 * r, s2 * c


def place(data: list, anchors: dict, target: str) -> str:
    """Return the "x,y" position of `target` once the grid is oriented.

    anchors maps light IDs to the coordinates they must occupy.

    For each of the 8 orientations: transform the first anchor light, work
    out the shift (ox, oy) that moves it onto its required spot, then check
    that the same transform + shift puts every other anchor on its spot too.
    The first orientation that fits all anchors is applied to `target`.
    Three anchors that don't lie on one line are enough to rule out all
    but one orientation.
    """
    pos = unfold(parse(data))
    ids = list(anchors)
    for swap in (False, True):
        for s1 in (1, -1):
            for s2 in (1, -1):
                # Shift needed to put the first anchor where it belongs.
                x0, y0 = xform(pos[ids[0]], swap, s1, s2)
                ox, oy = anchors[ids[0]][0] - x0, anchors[ids[0]][1] - y0
                # Check every anchor with this orientation + shift.
                fits = True
                for i in ids:
                    x, y = xform(pos[i], swap, s1, s2)
                    if (x + ox, y + oy) != anchors[i]:
                        fits = False
                        break
                if fits:
                    x, y = xform(pos[target], swap, s1, s2)
                    return f"{x + ox},{y + oy}"
    raise ValueError("no rotation/flip fits the anchor coordinates")


def part_one(data: list) -> int:
    """Return the ID of the light exactly in the middle of the grid.

    Breadth-first search starting from every edge light at once
    (multi-source BFS). The search moves inward one ring per step, so
    dist[x] ends up as the number of steps from light x to the nearest edge.
    The center is the one light farthest from every edge, at n // 2 steps.
    This needs no layout at all, only the wire counts.
    """
    adj = parse(data)
    n = round(len(adj) ** 0.5)
    # Only an odd-sized square grid has a single middle light.
    assert n * n == len(adj) and n % 2 == 1, f"{len(adj)} lights: no single middle"

    # Start: every edge light (< 4 wires) at distance 0, all queued together.
    dist = {k: 0 for k, v in adj.items() if len(v) < 4}
    queue = deque(dist)
    while queue:
        cur = queue.popleft()
        for nxt in adj[cur]:
            if nxt not in dist:  # first visit is the shortest distance
                dist[nxt] = dist[cur] + 1
                queue.append(nxt)

    # The deepest light should be unique and exactly n // 2 rings in.
    best = max(dist.values())
    centers = [k for k, d in dist.items() if d == best]
    assert len(centers) == 1 and best == n // 2, (centers, best, n)
    return int(centers[0])


def part_two(data: list) -> str:
    """Return the "x,y" position of light 2026 once the grid is oriented."""
    anchors = {"1": (47, 30), "2": (29, 59), "3": (56, 35)}
    return place(data, anchors, "2026")


if __name__ == "__main__":
    data = read_puzzle_input()
    print("Part 1:", part_one(data))  # 1676
    print("Part 2:", part_two(data))  # 38,52
