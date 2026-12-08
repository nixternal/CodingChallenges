#!/usr/bin/env python
from math import isqrt


def read_puzzle_input() -> list:
    with open("08.in", "r") as file:
        return file.read().splitlines()


def solve(seed: str, start: int, length: int) -> str:
    size = len(seed)

    def char_at(pos):
        while pos >= size:
            n = (isqrt(8 * (pos - size) + 1) - 1) // 2
            offset = pos - size - n * (n + 1) // 2
            pos = 2 * n - offset

        return seed[pos]

    return "".join(
        char_at(pos)
        for pos in range(start - 1, start + length - 1)
    )


def part_one(data: list) -> str:
    seed = data[0].split(":")[1].strip()
    start = int(data[1].split(":")[1])
    length = int(data[2].split(":")[1])
    return solve(seed, start, length)


def part_two(data: list) -> str:
    seed = data[0].split(":")[1].strip()
    start = int(data[1].split(":")[1]) + 100_000_000_000_000
    length = int(data[2].split(":")[1])
    return solve(seed, start, length)


if __name__ == "__main__":
    data = read_puzzle_input()
    print("Part 1:", part_one(data))  # vvbgdvckbqrdkvcq
    print("Part 2:", part_two(data))  # cqrkdgbvdgbvcqqb
