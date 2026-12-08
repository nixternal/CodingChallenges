#!/usr/bin/env python
from math import isqrt


def read_puzzle_input() -> list:
    with open("08.in", "r") as file:
        return file.read().splitlines()


def solve(seed: str, start: int, length: int) -> str:
    """Return `length` chars of the password, starting at 1-indexed `start`.

    The password is built by repeatedly appending reversed slices:
    step k appends password[k:2k+1][::-1], which is k+1 chars. With a seed
    of 2+ chars that slice is never cut short, so the chunk added at step k
    always starts at size + T(k), where T(k) = k(k+1)/2.

    Because the password is far too long to build, each position is traced
    back to the earlier character it was copied from, until it lands inside
    the seed. Position p, at offset j in chunk k, copies password[2k - j].
    Each jump shrinks p from about k^2/2 to at most 2k, roughly a square
    root, so only a few jumps are needed even for positions near 10^14.

    Assumes len(seed) >= 2. A 1-char seed breaks the chunk-size formula.
    """
    size = len(seed)

    def char_at(pos):  # pos is 0-indexed
        while pos >= size:
            # Find chunk n: the largest n with T(n) <= pos - size
            # (the inverse triangular number).
            n = (isqrt(8 * (pos - size) + 1) - 1) // 2
            # Offset of pos inside chunk n (0..n).
            offset = pos - size - n * (n + 1) // 2
            # Chunk n is password[n:2n+1] reversed, so offset j maps to 2n - j.
            pos = 2 * n - offset
        return seed[pos]

    # Convert the 1-indexed start to 0-indexed positions.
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
