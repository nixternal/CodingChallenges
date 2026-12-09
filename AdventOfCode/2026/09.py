#!/usr/bin/env python
import sys

sys.setrecursionlimit(100_000)

# direction offsets and their opposites
DIRS = {"N": (-1, 0), "S": (1, 0), "W": (0, -1), "E": (0, 1)}
OPPS = {"N": "S", "S": "N", "W": "E", "E": "W"}

# which directions each trace connects to
SHAPES = {
    "|": {"N", "S"},
    "-": {"W", "E"},
    "F": {"S", "E"},
    "7": {"S", "W"},
    "L": {"N", "E"},
    "J": {"N", "W"},
}

COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def read_puzzle_input() -> list:
    with open("09.in", "r") as file:
        return file.read().splitlines()


def deduce(data: list) -> dict:
    """Return {(r, c): set_of_possible_shapes} for every trace tile."""
    rows, cols = len(data), len(data[0])
    candidates = {}
    for r, line in enumerate(data):
        for c, ch in enumerate(line):
            if ch == ".":
                candidates[(r, c)] = set(SHAPES)
            elif ch in SHAPES:
                candidates[(r, c)] = {ch}

    def neighbor_can(pos, d, want):
        """
        Can the tile in direction 'd' of 'pos' connect back (want=True) or not
        connect back (want=False)?
        """
        nr, nc = pos[0] + DIRS[d][0], pos[1] + DIRS[d][1]
        if not (0 <= nr < rows and 0 <= nc < cols) or (nr, nc) not in candidates:
            return not want  # edge of board or obstruction never connects
        back = OPPS[d]
        return any((back in SHAPES[s]) == want for s in candidates[(nr, nc)])

    # arc-consistency: keep pruning until nothing changes
    changed = True
    while changed:
        changed = False
        for pos, options in candidates.items():
            if len(options) == 1 and data[pos[0]][pos[1]] != ".":
                # fixed tiles still constrain neighbors, but never shrink
                continue
            keep = {
                s
                for s in options
                if all(neighbor_can(pos, d, d in SHAPES[s]) for d in DIRS)
            }
            if keep != options:
                candidates[pos] = keep
                changed = True

    return candidates


def solve_loop(data: list) -> dict | None:
    """
    Find a shape for every trace tile so that all of them form one closed loop.
    Returns {(r, c): shape}, or None if there is no such loop.

    Works on the edges between neighbouring trace tiles: each edge is on
    (traces connect), off, or undecided. Every tile needs exactly two edges on,
    an edge may not close a loop until that loop takes in every tile, and the
    tiles must stay joinable into one piece. Logic first; guess when stuck.
    """
    rows, cols = len(data), len(data[0])
    cells = [(r, c) for r in range(rows) for c in range(cols) if data[r][c] != "#"]
    index = {cell: i for i, cell in enumerate(cells)}
    total = len(cells)  # a loop through n tiles has n edges

    # number every edge; ends[j] = (tile a, tile b); links[i] = [(edge, other tile)]
    ends = []
    edge_id = {}
    links = [[] for _ in cells]
    for i, (r, c) in enumerate(cells):
        for dr, dc in ((0, 1), (1, 0)):
            k = index.get((r + dr, c + dc))
            if k is not None:
                edge_id[(i, k)] = edge_id[(k, i)] = len(ends)
                links[i].append((len(ends), k))
                links[k].append((len(ends), i))
                ends.append((i, k))

    # a loop crosses every straight line between two rows (or two columns)
    # an even number of times; cut_of[j] = which line edge j crosses
    n_cuts = (rows - 1) + (cols - 1)
    cut_of = []
    cut_edges = [[] for _ in range(n_cuts)]
    for j, (a, b) in enumerate(ends):
        (ra, ca), (rb, cb) = cells[a], cells[b]
        cut = min(ra, rb) if ra != rb else rows - 1 + min(ca, cb)
        cut_of.append(cut)
        cut_edges[cut].append(j)

    UNKNOWN, OFF, ON = 0, 1, 2

    # state: [edge states, {path end: other end}, edges on, edges decided,
    #         edges on per cut, edges undecided per cut]
    def set_edge(state, j, val, queue):
        e = state[0]
        if e[j] != UNKNOWN:
            return e[j] == val
        e[j] = val
        state[3] += 1
        a, b = ends[j]
        queue.append(a)
        queue.append(b)

        cut = cut_of[j]
        state[5][cut] -= 1
        if val == ON:
            state[4][cut] += 1
        left = state[5][cut]
        if left == 0 and state[4][cut] % 2:
            return False
        if left == 1:  # the last undecided edge across this line fixes the parity
            last = next(k for k in cut_edges[cut] if e[k] == UNKNOWN)
            if not set_edge(state, last, ON if state[4][cut] % 2 else OFF, queue):
                return False

        if val == OFF:
            return True

        state[2] += 1
        end = state[1]
        ea, eb = end.get(a, a), end.get(b, b)
        if ea == b:  # this edge closes a loop
            return state[2] == total
        # a and b stop being path ends; the joined path ends at ea and eb
        end.pop(a, None)
        end.pop(b, None)
        end[ea] = eb
        end[eb] = ea
        # joining the two ends now would close a loop that's too small
        closing = edge_id.get((ea, eb))
        if closing is not None and state[2] != total - 1 and e[closing] == UNKNOWN:
            return set_edge(state, closing, OFF, queue)
        return True

    def propagate(state, queue):
        e = state[0]
        while queue:
            i = queue.pop()
            on = 0
            undecided = []
            for j, _ in links[i]:
                if e[j] == UNKNOWN:
                    undecided.append(j)
                elif e[j] == ON:
                    on += 1
            if on > 2 or on + len(undecided) < 2:
                return False
            if not undecided:
                continue
            if on == 2:
                fill = OFF
            elif on + len(undecided) == 2:
                fill = ON
            else:
                continue
            for j in undecided:
                if not set_edge(state, j, fill, queue):
                    return False
        return True

    def connected(state):
        """Can every tile still reach every other tile over edges not ruled out?"""
        e = state[0]
        seen = [False] * total
        seen[0] = True
        stack = [0]
        count = 1
        while stack:
            for j, k in links[stack.pop()]:
                if e[j] != OFF and not seen[k]:
                    seen[k] = True
                    count += 1
                    stack.append(k)
        return count == total

    def pick(state):
        """Undecided edges of the tile that is closest to being forced."""
        e = state[0]
        best, best_score = None, 99
        for i in range(total):
            on = 0
            undecided = []
            for j, _ in links[i]:
                if e[j] == UNKNOWN:
                    undecided.append(j)
                elif e[j] == ON:
                    on += 1
            if undecided:
                score = len(undecided) if on == 1 else 3 * len(undecided)
                if score < best_score:
                    best, best_score = undecided, score
                    if score == 2:
                        break
        return best

    def search(state):
        if state[3] == len(ends):
            return state if state[2] == total else None
        undecided = pick(state)
        if undecided is None:  # can't happen while edges remain undecided
            return None
        j = undecided[0]
        for val in (ON, OFF):
            new = [
                state[0][:],
                dict(state[1]),
                state[2],
                state[3],
                state[4][:],
                state[5][:],
            ]
            queue = []
            if (
                set_edge(new, j, val, queue)
                and propagate(new, queue)
                and connected(new)
            ):
                found = search(new)
                if found:
                    return found
        return None

    # starting state from the intact traces
    state = [[UNKNOWN] * len(ends), {}, 0, 0, [0] * n_cuts, [len(c) for c in cut_edges]]

    queue = list(range(total))
    for i, (r, c) in enumerate(cells):
        ch = data[r][c]
        if ch not in SHAPES:
            continue
        for d, (dr, dc) in DIRS.items():
            k = index.get((r + dr, c + dc))
            if k is None:
                if d in SHAPES[ch]:
                    return None  # trace runs into the edge or an obstruction
                continue
            if not set_edge(
                state, edge_id[(i, k)], ON if d in SHAPES[ch] else OFF, queue
            ):
                return None
    if not (propagate(state, queue) and connected(state)):
        return None
    solved = search(state)
    if solved is None:
        return None

    # turn the switched-on edges back into tile shapes
    shapes = {}
    for i, (r, c) in enumerate(cells):
        dirs = set()
        for d, (dr, dc) in DIRS.items():
            k = index.get((r + dr, c + dc))
            if k is not None and solved[0][edge_id[(i, k)]] == ON:
                dirs.add(d)
        shapes[(r, c)] = next(s for s, ds in SHAPES.items() if ds == dirs)
    return shapes


def part_one(data: list) -> int:
    total = 0
    for (r, c), options in deduce(data).items():
        if len(options) == 1:
            shape = next(iter(options))
            total += COST[shape] * (1 + r + 1000 * c)
    return total


def part_two(data: list) -> int:
    shapes = solve_loop(data)
    if shapes is None:  # shhhh pyright!
        raise ValueError("no single loop fits this board")
    return sum(COST[s] * (1 + r + 1000 * c) for (r, c), s in shapes.items())


if __name__ == "__main__":
    data = read_puzzle_input()
    print("Part 1:", part_one(data))  # 7925609561
    print("Part 2:", part_two(data))  # 8668446421
