#!/usr/bin/env python
import heapq
from collections import deque
from functools import cache
from math import prod

DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))  # U D L R as (row delta, col delta)
INF = 10**18  # int sentinel for "unreachable", keeps everything typed as int


def read_puzzle_input() -> list:
    with open("10.in", "r") as file:
        return file.read().splitlines()


def split_regions(data: list) -> list:
    """Split the input lines into regions (lists of grid rows) at blank lines."""
    regions, current = [], []
    for line in data:
        if line.strip():
            current.append(line)
        elif current:
            regions.append(current)
            current = []
    if current:
        regions.append(current)
    return regions


def bfs(grid: list, start: tuple) -> dict:
    """Shortest walking distance from `start` to every reachable tile.

    Breadth-first search on an unweighted grid: tiles come off the queue in
    order of distance, so the first time we reach a tile is the shortest way
    there. Returns {(row, col): steps}. Tiles that can't be reached are left
    out.
    """
    dist = {start: 0}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if (
                0 <= nr < len(grid)
                and 0 <= nc < len(grid[nr])
                and grid[nr][nc] != "#"
                and (nr, nc) not in dist
            ):
                dist[(nr, nc)] = dist[(r, c)] + 1
                queue.append((nr, nc))
    return dist


def min_assignment(cost: list) -> int:
    """Cheapest way to give each robot its own shelter.

    cost[i][j] is the distance from robot i to shelter j (INF if unreachable).

    Bitmask DP: go(i, used) is the cheapest way to place robots i, i+1, ...
    when the shelters whose bits are set in `used` are already taken. Robot i
    tries every free shelter and we keep the best result. @cache stores each
    (i, used) answer, so each one is worked out once. That is at most
    robots * 2**shelters states, which is tiny for the handful of robots per
    region. (For a few dozen shelters, swap in the Hungarian algorithm, e.g.
    scipy.optimize.linear_sum_assignment.)
    """

    @cache
    def go(i: int, used: int) -> int:
        if i == len(cost):
            return 0  # every robot placed
        best = INF
        for j, d in enumerate(cost[i]):
            if not used & (1 << j) and d < INF:
                best = min(best, d + go(i + 1, used | (1 << j)))
        return best

    return go(0, 0)


def solve_region(grid: list) -> int:
    """Part 1 for one region: BFS from each robot, then best pairing."""
    robots = [
        (r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "@"
    ]
    shelters = [
        (r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "S"
    ]
    cost = []
    for robot in robots:
        dist = bfs(grid, robot)
        cost.append([dist.get(s, INF) for s in shelters])
    return min_assignment(cost)


def broadcast_region(grid: list) -> int:
    """Part 2 for one region: fewest broadcast instructions (A* search).

    A state is a sorted tuple with every robot's position. It's sorted because
    the robots are identical: "robot A at x, robot B at y" and the reverse are
    the same situation, and sorting makes them one dictionary key. That keeps
    the search much smaller.

    Each state has up to four neighbours, one per direction. Every instruction
    costs 1, so plain BFS would work. A* gets to the same answer while
    looking at far fewer states, by going first to the states the estimate
    says are closest to the goal.
    """
    opens = {
        (r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch != "#"
    }
    shelters = {
        (r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "S"
    }
    robots = tuple(
        sorted(
            (r, c)
            for r, row in enumerate(grid)
            for c, ch in enumerate(row)
            if ch == "@"
        )
    )

    # Look-up table: nxt[tile][d] is where a robot on `tile` ends up after
    # instruction d, ignoring other robots. A crystal in the way means it stays
    # put. Working this out once saves redoing the grid checks for every state.
    nxt = {}
    for r, c in opens:
        nxt[(r, c)] = tuple(
            (r + dr, c + dc) if (r + dr, c + dc) in opens else (r, c) for dr, dc in DIRS
        )

    # A* estimate. h[tile] is the walking distance from `tile` to the nearest
    # shelter, from one BFS that starts at every shelter at once. One
    # instruction moves any robot at most one tile, so the farthest robot needs
    # at least that many more instructions. The estimate never overshoots
    # (it's "admissible"), so A* still returns the true minimum.
    h = {s: 0 for s in shelters}
    queue = deque(shelters)
    while queue:
        p = queue.popleft()
        for q in nxt[p]:
            if q not in h:
                h[q] = h[p] + 1
                queue.append(q)

    def step(state, d):
        """Apply broadcast instruction d to every robot at once.

        A robot moves if the tile ahead isn't a crystal and isn't occupied.
        We move the robots furthest along in direction d first. That way, in a
        line of robots, the leader moves out of the way before the robot
        behind it checks its tile, and the whole line moves forward together.
        Otherwise the back robots would stop for no reason.
        """
        dr, dc = DIRS[d]
        order = sorted(state, key=lambda p: -(p[0] * dr + p[1] * dc))
        occupied = set(state)
        for p in order:
            t = nxt[p][d]
            if t != p and t not in occupied:
                occupied.remove(p)
                occupied.add(t)
        return tuple(sorted(occupied))

    def heur(state):
        # INF if some robot can't reach any shelter: that state is a dead end.
        return max(h.get(p, INF) for p in state)

    # A*: the heap is ordered by f = g + h, where g is the number of
    # instructions so far and h is the estimate of how many are left.
    # best[state] is the fewest instructions found so far to reach state.
    best = {robots: 0}
    heap = [(heur(robots), 0, robots)]
    while heap:
        _, g, state = heapq.heappop(heap)
        if g > best.get(state, INF):
            continue  # old heap entry; a shorter route was found after it
        if all(p in shelters for p in state):
            # States come off in order of f and the estimate never overshoots,
            # so the first goal state off the heap is optimal. Robots never
            # share a tile, so "all on shelters" means "each in its own".
            return g
        for d in range(4):
            new = step(state, d)
            # Skip instructions that move nobody, and states we've
            # already reached at least as cheaply.
            if new != state and g + 1 < best.get(new, INF):
                best[new] = g + 1
                hv = heur(new)
                if hv < INF:  # skip dead-end states
                    heapq.heappush(heap, (g + 1 + hv, g + 1, new))
    return -1  # no sequence of instructions works


def part_one(data: list) -> int:
    return prod(solve_region(region) for region in split_regions(data))


def part_two(data: list) -> int:
    return prod(broadcast_region(region) for region in split_regions(data))


if __name__ == "__main__":
    data = read_puzzle_input()
    print("Part 1:", part_one(data))  # 49312972800
    print("Part 2:", part_two(data))  # 1345225728
