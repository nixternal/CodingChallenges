#!/usr/bin/env python
import math
from collections import Counter


def read_puzzle_input() -> list:
    """Return list of integers from the input file"""
    with open("01.in", "r") as file:
        return list(map(int, file.read().splitlines()))


def part_one(data: list) -> int:
    """Return the product of the 3 most common ID's"""
    return math.prod([x for x, _ in Counter(data).most_common(3)])


def part_two(data: list) -> int:
    """Return the product of the 3 least common ID's"""
    return math.prod([x for x, _ in Counter(data).most_common()[-3:]])


if __name__ == "__main__":
    data = read_puzzle_input()
    print("Part 1:", part_one(data))  # 59343240
    print("Part 2:", part_two(data))  # 305154080
