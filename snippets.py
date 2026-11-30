"""Bits to copy into a day's part-1.py or part-2.py.

Each block has its own imports and constants, so copy one whole block
(from its ==== line to the next) and it works on its own.
Nothing imports this file, so each day still stands on its own.

    uv run snippets.py   -> checks every block on a tiny example
"""

# Imports sit inside each block on purpose, so a block can be copied whole.
# ruff: noqa: E402

# ==================== Numbers ====================
import re


def ints(text):
    """Every whole number in the text, minus signs kept: "x=-3, y=12" -> [-3, 12]."""
    return [int(n) for n in re.findall(r"-?\d+", text)]


# ==================== Grids, with BFS ====================
# grid[x][y]: x is the row and y is the column, like your 2024 code.
from collections import deque

# up, right, down, left: clockwise, so turning right is (d + 1) % 4
DIRECTIONS = [(-1, 0), (0, 1), (1, 0), (0, -1)]
# the four above plus the four diagonals
DIRECTIONS_8 = DIRECTIONS + [(-1, -1), (-1, 1), (1, 1), (1, -1)]


def read_grid(text):
    return [list(line) for line in text.splitlines()]


def find(grid, ch):
    """Where the first ch is: find(grid, "S") -> (x, y)."""
    return next((x, y) for x, row in enumerate(grid) for y, cell in enumerate(row) if cell == ch)


def neighbours(grid, x, y, directions=DIRECTIONS):
    """The cells next to (x, y) that are on the map."""
    for dx, dy in directions:
        nx, ny = x + dx, y + dy
        if 0 <= nx < len(grid) and 0 <= ny < len(grid[0]):
            yield nx, ny


def show(grid, marks=(), mark="O"):
    """Print the grid with mark on every (x, y) in marks. Handy for checking a path."""
    marks = set(marks)
    for x, row in enumerate(grid):
        print("".join(mark if (x, y) in marks else cell for y, cell in enumerate(row)))
    print()


def bfs(grid, start, wall="#"):
    """Fewest steps from start to every cell it can reach: {(x, y): steps}.

    The queue hands out cells in the order they were found, so every cell
    one step away comes out before any cell two steps away.
    """
    steps = {start: 0}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for nx, ny in neighbours(grid, x, y):
            if (nx, ny) not in steps and grid[nx][ny] != wall:
                steps[(nx, ny)] = steps[(x, y)] + 1
                queue.append((nx, ny))
    return steps


# ==================== Cheapest path: Dijkstra ====================
from heapq import heappop, heappush


def dijkstra(start, moves, is_end):
    """Cheapest total cost from start to a state where is_end(state) is true.

    A state is anything that fits in a set: (x, y), or (x, y, facing) when turning costs extra.
    moves(state) gives (next_state, cost) pairs.
    It's BFS with a heap instead of a queue: the cheapest state so far always comes out first.
    """
    best = {start: 0}
    heap = [(0, start)]
    while heap:
        cost, state = heappop(heap)
        if is_end(state):
            return cost
        if cost > best[state]:
            continue  # an older, dearer copy of a state that's already done
        for nxt, step in moves(state):
            new_cost = cost + step
            if new_cost < best.get(nxt, float("inf")):
                best[nxt] = new_cost
                heappush(heap, (new_cost, nxt))
    return None


# ==================== Counting the ways: @cache ====================
# @cache remembers every answer, so each question is worked out only once.
# Example: the ways to climb n stairs, 1 or 2 at a time.
# Deep recursion? Add sys.setrecursionlimit(10_000).
from functools import cache


@cache
def ways(n):
    if n <= 1:
        return 1
    return ways(n - 1) + ways(n - 2)


# ==================== Ranges ====================


def merge(ranges):
    """Join ranges that overlap or touch. Both ends count.

    [(4, 8), (1, 5), (10, 12), (13, 14)] -> [(1, 8), (10, 14)]
    """
    merged = []
    for start, end in sorted(ranges):
        if merged and start <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


# ==================== Doing something a billion times ====================


def after(state, step, n):
    """Apply step to state n times, even when n is a billion.

    It remembers every state. Once one comes back, it's going round a loop,
    so it skips all the whole laps and does only what's left.
    The state must fit in a set: use tuples, not lists.
    """
    seen = {}
    for i in range(n):
        if state in seen:
            lap = i - seen[state]
            for _ in range((n - i) % lap):
                state = step(state)
            return state
        seen[state] = i
        state = step(state)
    return state


# ==================== Checks: uv run snippets.py ====================

if __name__ == "__main__":
    assert ints("x=-3, y=12 and 5") == [-3, 12, 5]

    maze = read_grid("S..#\n.#..\n.#.#\n...E")
    start, end = find(maze, "S"), find(maze, "E")
    assert (start, end) == ((0, 0), (3, 3))
    assert sorted(neighbours(maze, 0, 0)) == [(0, 1), (1, 0)]
    assert len(list(neighbours(maze, 1, 1, DIRECTIONS_8))) == 8
    steps = bfs(maze, start)
    assert steps[end] == 6
    assert (0, 3) not in steps  # a wall

    # Each number is what it costs to step onto that cell.
    costs = [[int(c) for c in row] for row in ["131", "192", "111"]]

    def moves(state):
        x, y = state
        for nx, ny in neighbours(costs, x, y):
            yield (nx, ny), costs[nx][ny]

    assert dijkstra((0, 0), moves, lambda s: s == (2, 2)) == 4  # down, down, right, right
    assert dijkstra((0, 0), moves, lambda s: s == (9, 9)) is None  # not on the map

    assert ways(10) == 89
    assert ways(300) > 10**60  # instant, thanks to @cache

    assert merge([(4, 8), (1, 5), (10, 12), (13, 14)]) == [(1, 8), (10, 14)]
    assert merge([]) == []

    def double_mod_7(s):
        return s * 2 % 7  # 1, 2, 4, 1, 2, 4, ...

    for n in range(30):
        slow = 1
        for _ in range(n):
            slow = double_mod_7(slow)
        assert after(1, double_mod_7, n) == slow
    assert after(1, double_mod_7, 10**9) == 2

    print("The shortest path through the little maze:")
    path, (x, y) = [], end
    while (x, y) != start:
        path.append((x, y))
        (x, y) = next(p for p in neighbours(maze, x, y) if steps.get(p) == steps[(x, y)] - 1)
    show(maze, path[1:])
    print("All snippets work.")
