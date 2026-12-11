#!/usr/bin/env python
import re

# Groups: 1 = X for "acc + X", 2 = X for "X - acc", 3 = "<" or ">", 4 = Y
INSTR_RE = re.compile(
    r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$"
)


def read_puzzle_input() -> list:
    with open("11.in", "r") as file:
        return file.read().splitlines()


def parse(line: str) -> dict:
    """Turn one program line into an instruction dict.

    Keys:
        kind: "add" for acc = acc + X, "sub" for acc = X - acc
        x:    the X value
        op:   "<", ">", or None if the line has no condition
        y:    the Y value, or None if the line has no condition

    Raises ValueError if the line doesn't match the expected format.
    """
    m = INSTR_RE.match(line)
    if m is None:
        raise ValueError(f"Can't parse: {line!r}")
    add, sub, op, y = m.groups()
    return {
        "kind": "add" if add else "sub",
        "x": int(add or sub),
        "op": op,  # None, "<", or ">"
        "y": int(y) if y else None,
    }


def cond_ok(v: int, ins: dict) -> bool:
    """
    Return True if instruction ins would run when acc == v.

    An instruction with no condition always runs.
    """
    if ins["op"] is None:
        return True
    return v < ins["y"] if ins["op"] == "<" else v > ins["y"]


def pass_range(ins: dict):
    """
    Return the values of acc that make ins run, as (lo, hi).

    Either end can be None, meaning no limit on that side. Returns None
    if ins has no condition, because then every value passes.
    Example: "if acc < 10" gives (None, 9).
    """
    if ins["op"] is None:
        return None
    return (None, ins["y"] - 1) if ins["op"] == "<" else (ins["y"] + 1, None)


def fail_range(ins: dict):
    """
    Return the values of acc that make ins NOT run, as (lo, hi).

    Either end can be None, meaning no limit on that side.
    Example: "if acc < 10" gives (10, None).
    Only call this when ins has a condition.
    """
    return (ins["y"], None) if ins["op"] == "<" else (None, ins["y"])


def clip(lo: int, hi: int, r):
    """
    Trim the range (lo, hi) to fit inside the limits in r.

    r is a (lo, hi) pair from pass_range or fail_range, or None for no
    limits. Returns the trimmed (lo, hi), or None if nothing is left.
    """
    if r is None:
        return (lo, hi)
    rlo, rhi = r
    if rlo is not None:
        lo = max(lo, rlo)
    if rhi is not None:
        hi = min(hi, rhi)
    return (lo, hi) if lo <= hi else None


def merge(ranges: list) -> list:
    """
    Sort the ranges and join any that overlap or touch.

    For example, (1, 5) and (6, 9) become (1, 9). Keeping the list short
    keeps Part 2 fast. Note: this sorts the list passed in.
    """
    ranges.sort()
    out = []
    for lo, hi in ranges:
        if out and lo <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def part_one(data: list) -> int:
    acc = 2026
    for ins in map(parse, data):
        if cond_ok(acc, ins):
            acc = acc + ins["x"] if ins["kind"] == "add" else ins["x"] - acc
    return acc


def part_two(data: list) -> int:
    targets = [(2026, 2026)]
    for ins in map(parse, reversed(data)):
        prev = []
        for lo, hi in targets:
            # Case 1: the line didn't fire, so keep the part that fails the condition
            if ins["op"] is not None:
                r = clip(lo, hi, fail_range(ins))
                if r:
                    prev.append(r)
            # Case 2: the line fired, so undo it, then keep the part that passes
            if ins["kind"] == "add":
                plo, phi = lo - ins["x"], hi - ins["x"]
            else:  # X - acc flips the range, so the ends swap
                plo, phi = ins["x"] - hi, ins["x"] - lo
            r = clip(plo, phi, pass_range(ins))
            if r:
                prev.append(r)
        targets = merge(prev)
    return sum(hi - lo + 1 for lo, hi in targets)


if __name__ == "__main__":
    data = read_puzzle_input()
    print("Part 1:", part_one(data))  # 13651832
    print("Part 2:", part_two(data))  # 142616960451768
