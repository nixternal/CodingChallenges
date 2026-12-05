#!/usr/bin/env python
"""BFS FTW"""
import re


def read_puzzle_input() -> list:
    """Return the buttons in 05.in, without their brackets.

    "[1->9] [*6] [oct]"  ->  ["1->9", "*6", "oct"]

    The regex grabs whatever sits between each "[" and "]", so the buttons
    can be on one line or spread over several.
    """
    with open("05.in", "r") as file:
        return re.findall(r"\[([^\]]+)\]", file.read())


def press(value, button):
    """Return the value shown after pressing one button on `value`.

    This is one edge of the graph: (value, button) -> next value.
    Several buttons work on the decimal digits, so the value is also kept
    as a string `s`. Converting back with int() drops leading zeros, which
    matches the screen: "09" from [1->0] on 19 shows as 9.
    No display limit is applied here; search() handles that.
    """
    s = str(value)
    if button == "oct":
        return int(oct(value)[2:])  # oct(123) == "0o173"; drop the "0o" prefix
    if button == "bksp":
        return int(s[:-1] or 0)  # "26" -> "2"; "2" -> "" -> 0
    if button[0] == "*":
        return value * int(button[1:])
    if button[0] == "/":
        return value // int(button[1:])  # // rounds down
    if "->" in button:
        a, b = button.split("->")  # "1->9" -> "1", "9"
        return int(s.replace(a, b))
    # A plain number button: append its digits. On a 0 screen "0" + "7" is
    # "07", and int() turns that into 7, so the 0 is replaced as the rules say.
    return int(s + button)


def search(buttons, presses=None, limit=None):
    """BFS: return the set of every value reachable from 0.

    presses - stop after this many presses (rounds); None means keep going
              until a round finds nothing new
    limit   - the largest value the screen can show; a press that would go
              past it does nothing; None means no limit

    Part 1 is search(buttons, presses=3).
    Part 2 is search(buttons, limit=9999).
    """
    seen = {0}      # every value found so far; the screen starts at 0
    frontier = {0}  # values found in the latest round, still to be expanded

    # Stop when a round finds nothing new, or when the press budget runs out.
    # With presses=None, `presses != 0` is always true, so only the first
    # condition can stop the loop.
    while frontier and presses != 0:
        # One round: press every button on every frontier value.
        # A set keeps one copy of a value reached in several ways.
        new = {press(v, b) for v in frontier for b in buttons}

        # Screen limit: a press past the limit does nothing, so the screen
        # keeps value v. But v is already in `seen`, so instead of putting
        # it back we can just drop the too-big result.
        if limit is not None:
            new = {n for n in new if n <= limit}

        # Keep only values never found before. Old values were expanded in
        # an earlier round, so expanding them again could find nothing new.
        # This is also what stops the loop: buttons that leave a value
        # unchanged ([bksp] on 0, [*9] on 0) can't put it back in.
        frontier = new - seen
        seen |= frontier

        # Count down the press budget, unless there isn't one.
        if presses is not None:
            presses -= 1

    return seen


def part_one(data: list) -> int:
    """Sum of distinct values reachable in at most three presses, no screen limit."""
    return sum(search(data, presses=3))


def part_two(data: list) -> int:
    """Sum of distinct values reachable in any number of presses, four-digit screen."""
    return sum(search(data, limit=9999))


if __name__ == "__main__":
    data = read_puzzle_input()
    print("Part 1:", part_one(data))  # 21037
    print("Part 2:", part_two(data))  # 40146633
