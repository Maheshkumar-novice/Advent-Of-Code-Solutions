"""Bits to copy into a day's part-1.py or part-2.py.

Each block has its own imports and constants, so copy one whole block
(from its ==== line to the next) and it works on its own.
Each block starts with how it works, in plain words, and when to use it.
Nothing imports this file, so each day still stands on its own.

    uv run snippets.py   -> checks every block on a tiny example
"""

# Imports sit inside each block on purpose, so a block can be copied whole.
# ruff: noqa: E402

# ==================== Numbers ====================
# How it works:
#   A regular expression is a tiny pattern language for finding bits of text.
#   The pattern -?\d+ means "maybe a minus sign (-?), then one or more digits (\d+)".
#   re.findall picks out every piece of the text that fits the pattern, left to right,
#   so "p=0,4 v=3,-3" gives "0", "4", "3", "-3", and int() turns each into a number.
#   The letters, commas and = signs around them are simply skipped.
# Use it when: numbers are mixed into words, like "p=0,4 v=3,-3" or "Game 12: 3 red".
# Careful: in a range written "10-20" it reads 10 and -20. Use r"\d+" there instead.
import re


def ints(text):
    """Every whole number in the text, minus signs kept: "x=-3, y=12" -> [-3, 12]."""
    return [int(n) for n in re.findall(r"-?\d+", text)]


# ==================== Grids, with BFS ====================
# How it works:
#   The map becomes a list of rows, and each row a list of characters, so grid[x][y]
#   is the character on row x, column y. Row 0 is the top line, column 0 the left edge.
#   (x is the row and y the column, like your 2024 code.)
#
#   Moving one step means adding a direction to where you are. Up is (-1, 0) because
#   the row number drops by one and the column stays the same.
#   The four directions are listed clockwise: up, right, down, left. So if you're facing
#   DIRECTIONS[d], turning right is DIRECTIONS[(d + 1) % 4] and turning left is
#   DIRECTIONS[(d - 1) % 4]. The % 4 wraps round, like a clock: one past "left" is "up".
#
#   neighbours tries each direction from (x, y) and keeps only the cells still on the
#   map: the row between 0 and the last row, the column between 0 and the last column.
#   Pass DIRECTIONS_8 to include the diagonals too.
#
#   show prints the map, with O on the cells you give it. Printing the path you found
#   is the quickest way to see whether your code does what you think.
# Use it when: the input is a picture made of characters (a map, a maze, a board).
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
    """Print the grid with mark on every (x, y) in marks."""
    marks = set(marks)
    for x, row in enumerate(grid):
        print("".join(mark if (x, y) in marks else cell for y, cell in enumerate(row)))
    print()


# BFS ("breadth-first search"): the fewest steps from one cell to every other cell.
# How it works:
#   Picture dropping a stone in a pond. The ripple reaches every cell 1 step away,
#   then every cell 2 steps away, and so on. The first time the ripple touches a cell,
#   that's the shortest way there, so a cell never needs looking at twice.
#
#   The queue is a line at a counter: newly found cells join at the back, and the next
#   cell to look at comes from the front. That keeps all the "1 step" cells ahead of
#   all the "2 step" cells. A deque is Python's fast queue.
#
#   steps does two jobs: it remembers each cell's distance, and if a cell is already
#   in it, we've been there, so we don't add it again.
#
#   Tiny run on   S.   S is 0. Its two open neighbours get 1.
#                 .E   E is next to both of them, so it gets 2.
# Use it when: "fewest steps" or "shortest path", and every step costs the same.
#   (If steps cost different amounts, use Dijkstra below.)


def bfs(grid, start, wall="#"):
    """Fewest steps from start to every cell it can reach: {(x, y): steps}."""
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
# How it works:
#   BFS is right when every step costs 1. When steps cost different amounts (a turn
#   costs 1000, or each cell costs its digit), the fewest steps may not be the cheapest.
#   Dijkstra fixes that with one rule: always carry on from the cheapest place found
#   so far. Picture water spreading out from the start: it reaches places in order of
#   cost, so the first time it reaches the end, that's the cheapest cost.
#
#   A heap is a pile that always hands you its smallest item first. heappush puts
#   (cost, state) in, and heappop takes out the one with the smallest cost.
#
#   best remembers the cheapest cost known for each state. The same state can be in
#   the pile twice, because a cheaper way to it turned up after it went in. When the
#   older, dearer copy comes out later, we skip it.
#
#   A "state" is everything that matters for what happens next. If turning costs
#   extra, the way you're facing matters, so the state is (x, y, facing), not (x, y).
#   You write moves(state) to list where you can go next and what each move costs.
#
#   Tiny run, each digit is the cost to step onto it:   1 3 1
#   Going right first costs 3 + 1 + 2 + 1 = 7.          1 9 2
#   Going down first costs 1 + 1 + 1 + 1 = 4, the       1 1 1
#   cheapest, and that's what comes out first.
# Use it when: "lowest score", "least cost", "minimum heat loss" and steps cost different amounts.
from heapq import heappop, heappush


def dijkstra(start, moves, is_end):
    """Cheapest total cost from start to a state where is_end(state) is true.

    moves(state) gives (next_state, cost) pairs. Returns None if the end can't be reached.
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
# How it works:
#   "How many ways" questions can often be split: the ways from here = the ways after
#   each possible next move, added up. A function that calls itself on a smaller
#   version of the question is called recursion. It stops at a case it knows the answer
#   to: with 0 or 1 stairs left, there's just one way.
#
#   Example: climbing n stairs, 1 or 2 at a time.
#   ways(5) = ways(4) + ways(3), and ways(4) = ways(3) + ways(2). So ways(3) gets asked
#   twice, and the smaller ones many more times. Without help, every extra stair doubles
#   the work, and ways(50) would take hours.
#
#   @cache is a notebook. The first time ways(3) is worked out, the answer is written
#   down; every later ask just reads it. Each n is now worked out once, so ways(300) is
#   instant. The inputs must fit in a set: numbers, strings or tuples, not lists.
#
#   Very deep recursion (thousands of calls inside each other) hits Python's limit.
#   Add import sys and sys.setrecursionlimit(10_000) if you see RecursionError.
# Use it when: "how many ways / arrangements / paths", or anything that grows too big
#   to try one by one but keeps asking the same smaller question.
from functools import cache


@cache
def ways(n):
    if n <= 1:
        return 1
    return ways(n - 1) + ways(n - 2)


# ==================== Ranges ====================
# How it works:
#   Sort the ranges by where they start, then walk through them once, keeping a list
#   of joined ranges. For each range:
#   - it starts inside the last joined range, or right after it: stretch that one's
#     end to whichever end is further. "Right after" is the + 1: 1-3 and 4-6 have no
#     gap between them, so they join into 1-6.
#   - otherwise there's a gap, so it starts a new joined range.
#   Sorting is what makes one walk enough: after sorting, a range can only join the
#   one just before it.
#
#   Tiny run on (4,8) (1,5) (10,12) (13,14):
#   sorted: (1,5) (4,8) (10,12) (13,14)
#   (1,5) starts the list. (4,8) starts inside it, so stretch to (1,8).
#   (10,12) has a gap after 8, so it's new. (13,14) starts right after 12: (10,14).
#
#   To count every number covered: sum(end - start + 1 for start, end in merged).
#   That works even when the ranges are billions long, where listing numbers can't.
# Use it when: ranges overlap, or are too big to list number by number.
#   If your ranges leave out the end (like Python's range), drop the + 1.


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
# How it works:
#   Some puzzles say "do this a billion times". Doing it for real would take years,
#   but something that changes by fixed rules usually ends up repeating itself.
#
#   seen is a notebook of every state so far and the step it showed up at.
#   When a state shows up again (say first at step 3, again at step 10), we're in a
#   loop 7 steps long: from here it repeats every 7 steps forever. A whole lap changes
#   nothing, so skip all of them. (n - i) % lap is what's left after taking out every
#   full lap, and only those few steps are done for real.
#   It's like a clock: 1,000 hours from now looks the same as 1000 % 12 = 4 hours from now.
#
#   Tiny run: double the number and keep the remainder after dividing by 7:
#   1 -> 2 -> 4 -> 1 -> ...  1 comes back at step 3, so a lap is 3 steps.
#   A billion % 3 = 1 step left over, and one step from 1 gives 2.
#
#   Two rules: step must depend only on the state (no hidden counters), and the state
#   must fit in a set, so turn a grid into a tuple of strings, not a list of lists.
# Use it when: "after 1,000,000,000 cycles", or any huge number of rounds.


def after(state, step, n):
    """Apply step to state n times, even when n is a billion."""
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
    assert ints("p=0,4 v=3,-3") == [0, 4, 3, -3]
    assert ints("10-20") == [10, -20]  # the "Careful" case

    maze = read_grid("S..#\n.#..\n.#.#\n...E")
    start, end = find(maze, "S"), find(maze, "E")
    assert (start, end) == ((0, 0), (3, 3))
    assert sorted(neighbours(maze, 0, 0)) == [(0, 1), (1, 0)]
    assert len(list(neighbours(maze, 1, 1, DIRECTIONS_8))) == 8
    assert DIRECTIONS[(0 + 1) % 4] == (0, 1) and DIRECTIONS[(0 - 1) % 4] == (0, -1)  # up: right, left
    steps = bfs(maze, start)
    assert steps[end] == 6
    assert (0, 3) not in steps  # a wall
    tiny = read_grid("S.\n.E")
    assert bfs(tiny, (0, 0)) == {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 2}  # the tiny run

    # Each number is what it costs to step onto that cell.
    costs = [[int(c) for c in row] for row in ["131", "192", "111"]]

    def moves(state):
        x, y = state
        for nx, ny in neighbours(costs, x, y):
            yield (nx, ny), costs[nx][ny]

    assert dijkstra((0, 0), moves, lambda s: s == (2, 2)) == 4  # down, down, right, right
    assert dijkstra((0, 0), moves, lambda s: s == (9, 9)) is None  # not on the map

    assert ways(5) == ways(4) + ways(3) == 8
    assert ways(10) == 89
    assert ways(300) > 10**60  # instant, thanks to @cache

    assert merge([(4, 8), (1, 5), (10, 12), (13, 14)]) == [(1, 8), (10, 14)]
    assert merge([(1, 3), (4, 6)]) == [(1, 6)]
    assert merge([]) == []
    assert sum(end - start + 1 for start, end in merge([(4, 8), (1, 5), (10, 12), (13, 14)])) == 13

    def double_mod_7(s):
        return s * 2 % 7  # 1, 2, 4, 1, 2, 4, ...

    for n in range(30):
        slow = 1
        for _ in range(n):
            slow = double_mod_7(slow)
        assert after(1, double_mod_7, n) == slow
    assert after(1, double_mod_7, 10**9) == 2
    assert 1000 % 12 == 4  # the clock

    print("The shortest path through the little maze:")
    path, (x, y) = [], end
    while (x, y) != start:
        path.append((x, y))
        (x, y) = next(p for p in neighbours(maze, x, y) if steps.get(p) == steps[(x, y)] - 1)
    show(maze, path[1:])
    print("All snippets work.")
