#!/usr/bin/env python
from collections import Counter
from itertools import permutations

WAYPOINTS = ["r", "o", "y", "g", "b", "v"]
LAP = len(WAYPOINTS)
POS = {color: i for i, color in enumerate(WAYPOINTS)}


def read_puzzle_input() -> str:
    with open("02.in", "r") as file:
        return file.read().strip()


def step_cost(curr: int, target: int) -> int:
    """Forward steps around the ring; landing on yourself costs a full lap."""
    return ((target - curr) % LAP) or LAP


def path_cost(sequence, start: int = 0) -> int:
    """Total steps to visit each color in order, starting at index `start`."""
    total = 0
    curr = start
    for color in sequence:
        target = POS[color]
        total += step_cost(curr, target)
        curr = target
    return total


def part_one(data: str) -> int:
    return path_cost(data)


def part_two(data: str) -> int:
    counts = Counter(data)
    # Each repeat beyond a color's first appearance costs one full lap
    duplicate_steps = sum((n - 1) * LAP for n in counts.values())
    # Try every ordering of the unique colors (at most 720)
    best_order_steps = max(path_cost(perm) for perm in permutations(counts))
    return duplicate_steps + best_order_steps


if __name__ == "__main__":
    data = read_puzzle_input()
    print("Part 1:", part_one(data))  # 3457
    print("Part 2:", part_two(data))  # 5581
