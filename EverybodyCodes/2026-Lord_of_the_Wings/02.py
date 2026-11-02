#!/usr/bin/env python


def read_puzzle_input() -> list[str]:
    """Read the three puzzle sections, separated by blank lines."""
    with open("02.in", encoding="utf-8") as file:
        return file.read().strip().split("\n\n")


def ordered_checksum(notes: str) -> int:
    """Sum the alloy identifiers ordered hardest to softest for each line.

    Each comparison creates an edge from the harder alloy to the softer
    alloy. A topological sort reconstructs the order without explicitly
    calculating missing comparisons.

    Raises:
        ValueError: If comparisons contradict each other or do not
            determine a unique ordering.
    """
    checksum = 0

    for line_number, line in enumerate(notes.splitlines(), start=1):
        if not line.strip():
            continue

        beats: dict[str, set[str]] = {}
        losses: dict[str, int] = {}

        for comparison in line.split():
            # Normalize either notation into harder -> softer.
            if ">" in comparison:
                harder, softer = comparison.split(">")
            else:
                softer, harder = comparison.split("<")

            for alloy in (harder, softer):
                if alloy not in losses:
                    beats[alloy] = set()
                    losses[alloy] = 0

            # Count repeated comparisons only once.
            if softer not in beats[harder]:
                beats[harder].add(softer)
                losses[softer] += 1

        # These alloys have no known harder alloy remaining.
        ready = [alloy for alloy, count in losses.items() if count == 0]
        order: list[str] = []

        while ready:
            # More than one choice means the order is not uniquely known.
            if len(ready) > 1:
                raise ValueError(
                    f"Line {line_number}: comparisons do not determine a unique order."
                )

            hardest = ready.pop()
            order.append(hardest)

            # Removing this alloy may reveal the next-hardest alloy.
            for softer in beats[hardest]:
                losses[softer] -= 1

                if losses[softer] == 0:
                    ready.append(softer)

        # A cycle prevents some alloys from ever becoming ready.
        if len(order) != len(losses):
            raise ValueError(
                f"Line {line_number}: comparisons contain a contradiction."
            )

        checksum += int("".join(order))

    return checksum


def part_one(data: list[str]) -> int:
    checksum = 0

    for line in data[0].splitlines():
        if not line.strip():
            continue

        wins: dict[str, int] = {}

        for comparison in line.split():
            # Normalize either notation into harder -> softer.
            if ">" in comparison:
                harder, softer = comparison.split(">")
            else:
                softer, harder = comparison.split("<")

            wins[harder] = wins.get(harder, 0) + 1
            wins.setdefault(softer, 0)

        order = sorted(
            wins,
            key=lambda alloy: wins[alloy],
            reverse=True,
        )
        checksum += int("".join(order))

    return checksum


def part_two(data: list[str]) -> int:
    return ordered_checksum(data[1])


def part_three(data: list[str]) -> int:
    return ordered_checksum(data[2])


if __name__ == "__main__":
    data = read_puzzle_input()

    print("Part 1:", part_one(data))  # 302604
    print("Part 2:", part_two(data))  # 60415334487
    print("Part 3:", part_three(data))  # 616325837283
