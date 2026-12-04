#!/usr/bin/env python3


def read_puzzle_input(path: str = "04.in") -> list[str]:
    """Return the puzzle input as a list of lines."""
    with open(path, "r") as file:
        return file.read().splitlines()


def fits_period(code: str, p: int) -> bool:
    """True if every known color agrees within each residue class mod p."""
    seen = {}  # residue -> the color fixed for that instruction slot
    for i, c in enumerate(code):
        if c == "?":
            continue
        if seen.setdefault(i % p, c) != c:
            return False
    return True


def min_instructions(code: str) -> int:
    """Fewest printer instructions that reproduce code (0 for an empty one)."""
    for p in range(1, len(code) + 1):
        if fits_period(code, p):
            return p
    return 0


def part_one(data: list[str]) -> int:
    return sum(min_instructions(line.strip()) for line in data)


def part_two(data: list[str]) -> int:
    return min_instructions("".join(line.strip() for line in data))


if __name__ == "__main__":
    data = read_puzzle_input()
    print("Part 1:", part_one(data))  # 7918
    print("Part 2:", part_two(data))  # 1738
