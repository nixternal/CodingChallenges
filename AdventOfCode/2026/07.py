#!/usr/bin/env python3
import re
from fractions import Fraction

AT_RE = re.compile(r"^(\w+) is at (-?\d+),(-?\d+)$")
OFFSET_RE = re.compile(r"^(\w+) is ([+-]?\d+),([+-]?\d+) from (\w+)$")
BETWEEN_RE = re.compile(r"^(\w+) is between (\w+) and (\w+)$")


def read_puzzle_input() -> list:
    with open("07.in", "r") as file:
        return file.read().splitlines()


def parse_equations(data: list) -> list:
    equations = []
    for line in data:
        if m := AT_RE.match(line):
            name, x, y = m.groups()
            coeffs, rhs = {name: 1}, (int(x), int(y))
        elif m := OFFSET_RE.match(line):
            name, dx, dy, ref = m.groups()
            coeffs, rhs = {name: 1, ref: -1}, (int(dx), int(dy))
        elif m := BETWEEN_RE.match(line):
            name, a, b = m.groups()
            coeffs, rhs = {name: 2, a: -1, b: -1}, (0, 0)
        equations.append(({k: Fraction(v) for k, v in coeffs.items()}, rhs))
    return equations


def subtract(
    coeffs: dict, rhs: tuple, factor: Fraction, p_coeffs: dict, p_rhs: tuple
) -> tuple:
    """coeffs/rhs minus factor * (p_coeffs/p_rhs), dropping zero terms."""
    for k, v in p_coeffs.items():
        coeffs[k] = coeffs.get(k, 0) - factor * v
        if not coeffs[k]:
            del coeffs[k]
    return coeffs, (rhs[0] - factor * p_rhs[0], rhs[1] - factor * p_rhs[1])


def eliminate(equations: list) -> dict:
    """Gauss-Jordan elimination. Returns {pivot_name: (coeffs, rhs)} in reduced form."""
    pivots = {}
    for coeffs, rhs in equations:
        # knock out every variable that already has a pivot
        while hits := [k for k in coeffs if k in pivots]:
            coeffs, rhs = subtract(coeffs, rhs, coeffs[hits[0]], *pivots[hits[0]])

        if not coeffs:
            continue  # redundant equation

        # new pivot: scale so its coefficient is 1
        var = next(iter(coeffs))
        f = coeffs[var]
        coeffs = {k: v / f for k, v in coeffs.items()}
        rhs = (rhs[0] / f, rhs[1] / f)

        # remove var from earlier pivot rows to keep the system fully reduced
        for p, (p_coeffs, p_rhs) in pivots.items():
            if var in p_coeffs:
                pivots[p] = subtract(p_coeffs, p_rhs, p_coeffs[var], coeffs, rhs)
        pivots[var] = (coeffs, rhs)
    return pivots


def locate(name: str, data: list) -> str:
    _, rhs = eliminate(parse_equations(data))[name]
    return ",".join(str(int(n)) for n in rhs)


def part_one(data: list) -> str:
    return locate("SHOVEL", data)


def part_two(data: list) -> str:
    return locate("X", data)


if __name__ == "__main__":
    data = read_puzzle_input()
    print("Part 1:", part_one(data))  # 16570,19483
    print("Part 2:", part_two(data))  # 19764,17662
