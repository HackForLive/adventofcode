"""Part 2 as an integer linear program (built step by step).

Model: one 0/1 variable per edge between two neighbouring non-# tiles (1 = the edge is used).
  * degree rule   every tile has exactly 2 used edges  (= exactly one of | - F 7 L J)
  * fixed shapes  a given shape fixes the edges around its tile (bounds)
  * single loop   solve, find the separate loops, force each to connect to the rest, solve again
"""
from collections import defaultdict, deque
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

curr_dir = Path(__file__).parent
t_f = curr_dir / 'test.txt'
t2_f = curr_dir / 'test_2.txt'
t3_f = curr_dir / 'test_3.txt'
in_f = curr_dir / 'in.txt'

cost = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}   # base cost per shape

# the two directions (dy, dx) a shape opens to
MOVES = {'|': ((-1, 0), (1, 0)), '-': ((0, -1), (0, 1)), 'F': ((1, 0), (0, 1)),
         'L': ((-1, 0), (0, 1)), '7': ((1, 0), (0, -1)), 'J': ((-1, 0), (0, -1))}
DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))   # up, down, left, right
SHAPE_OF = {frozenset(v): k for k, v in MOVES.items()}   # the two openings -> the shape


def read_board(p: Path, offset: int) -> np.ndarray:
    """The puzzle grid framed by '#', so every tile has four neighbours (offset 1)."""
    with open(p, 'r', encoding='utf8') as f:
        rows = [list(line.strip()) for line in f.readlines()]
    board = np.full((len(rows) + 2*offset, len(rows[0]) + 2*offset), '#', dtype=str)
    board[offset:-offset, offset:-offset] = np.array(rows)
    return board


def build_edges(board: np.ndarray):
    """Tiles get a number; every pair of neighbouring tiles is an edge (= one ILP variable).

    Returns tiles {pos: number}, edges [(pos, pos)] and edge_id {(pos, pos): index} for both directions.
    """
    ys, xs = np.where(board != '#')               # every tile that is not a wall
    tiles = {(int(y), int(x)): i for i, (y, x) in enumerate(zip(ys, xs))}
    edges: list = []
    edge_id: dict = {}
    for (y, x) in tiles:
        for dy, dx in ((0, 1), (1, 0)):          # right and down, so each pair appears once
            q = (y + dy, x + dx)
            if q in tiles:
                edge_id[(y, x), q] = edge_id[q, (y, x)] = len(edges)
                edges.append(((y, x), q))
    return tiles, edges, edge_id


def fixed_bounds(board: np.ndarray, tiles: dict, edges: list, edge_id: dict):
    """Lower and upper bound of every edge variable: (0, 1) = free, (1, 1) = chosen, (0, 0) = forbidden.

    A tile whose shape is already given (not '.') fixes the edges around it.
    """
    lb = np.zeros(len(edges))                     # start with every edge free: (0, 1)
    ub = np.ones(len(edges))

    for (y, x) in tiles:
        shape: str = board[(y, x)]
        if shape != '.':                          # only given tiles fix anything
            # look at all four directions of this tile:
            # ┌──────────────┬───────────────────────┬────────────────────────────┐
            # │ Edge exists? │ Shape opens that way? │       What it means        │
            # ├──────────────┼───────────────────────┼────────────────────────────┤
            # │ yes          │ yes                   │ this edge must be used     │
            # ├──────────────┼───────────────────────┼────────────────────────────┤
            # │ yes          │ no                    │ this edge must not be used │
            # ├──────────────┼───────────────────────┼────────────────────────────┤
            # │ no (wall)    │ yes                   │ the board is invalid       │
            # ├──────────────┼───────────────────────┼────────────────────────────┤
            # │ no (wall)    │ no                    │ nothing to do              │
            # └──────────────┴───────────────────────┴────────────────────────────┘

            for dy, dx in DIRS:
                opens = (dy, dx) in MOVES[shape]                       # does the shape open this way?
                edge = edge_id.get(((y, x), (y + dy, x + dx)))         # edge number, None next to a wall
                if edge is None:
                    # wall in this direction: an opening here would be an invalid board
                    # NOTE: this resets ALL bounds instead of reporting the error
                    if opens:
                        lb = np.zeros(len(edges))
                        ub = np.ones(len(edges))
                elif opens:
                    lb[edge] = 1                  # (1, 1): the edge must be used
                    ub[edge] = 1
                else:
                    lb[edge] = 0                  # (0, 0): the edge must not be used
                    ub[edge] = 0
    return lb, ub


def degree_constraint(tiles: dict, edges: list) -> LinearConstraint:
    """Every tile has exactly two chosen edges  <=>  it is exactly one of | - F 7 L J.

    The constraint is  A @ x == 2  where x[e] is edge e (0 or 1) and A[t, e] = 1 when tile t
    is an end of edge e. So row t of A @ x adds up the chosen edges at tile t.
    """
    #             edge 0   edge 1   edge 2   ...      <- columns = e
    # tile 0        1        0        0
    # tile 1        1        1        0
    # tile 2        0        1        1
    # ...
    rows, cols = [], []                           # one list item per 1 in the matrix
    for e, (a, b) in enumerate(edges):
        # edge e touches tile a and tile b -> a 1 in column e for each of the two tile rows
        rows.append(tiles[a])
        rows.append(tiles[b])
        cols.append(e)
        cols.append(e)

    A = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(tiles), len(edges)))
    return LinearConstraint(A.tocsr(), 2, 2)


def solve_edges(lb: np.ndarray, ub: np.ndarray, constraints: list) -> np.ndarray:
    """Let the solver pick a 0/1 value for every edge. Returns a bool array: True = edge chosen."""
    # c = 0: there is nothing to minimise, any assignment that meets the rules will do
    res = milp(c=np.zeros(len(lb)), constraints=constraints, integrality=np.ones(len(lb)),
               bounds=Bounds(lb, ub))                  # integrality = 1: every variable is a whole number
    if res.x is None:
        raise ValueError(f'no solution: {res.message}')
    return res.x > 0.5


def label_loops(chosen: np.ndarray, tiles: dict, edges: list) -> np.ndarray:
    """Give every tile the number of the loop it lies on (0, 1, 2, ...).

    chosen[e] says whether edge e is used; every tile has exactly two chosen edges,
    so the chosen edges form closed loops. Tiles on the same loop get the same label.
    Returns an int array of length len(tiles), indexed by the tile number tiles[pos].
    """

    # edge list -> "who is connected to whom", using tile numbers (2 neighbours per tile)
    neighbours = defaultdict(list)
    for e, (a, b) in enumerate(edges):
        if chosen[e]:
            neighbours[tiles[a]].append(tiles[b])
            neighbours[tiles[b]].append(tiles[a])

    # find the connected loops among the chosen edges (breadth-first search from each new tile)
    labels = np.full(len(tiles), -1)     # -1 = not labelled yet
    count = 0                            # the next label to hand out

    for start in range(len(tiles)):
        if labels[start] != -1:
            continue                     # already part of a loop we found

        # start is a tile on a NEW loop: label everything reachable from it with `count`
        q = deque(neighbours[start])
        vis = set()                      # tiles whose neighbours were already queued
        while q:
            curr = q.popleft()
            labels[curr] = count

            if curr in vis:
                continue

            for n in neighbours[curr]:
                q.append(n)

            vis.add(curr)

        count += 1                       # the next new loop gets the next number

    return labels


def edge_ends(tiles: dict, edges: list) -> tuple[np.ndarray, np.ndarray]:
    """The tile numbers at the two ends of every edge: edge e joins tile ends_a[e] and ends_b[e]."""
    ends_a = np.array([tiles[a] for a, _ in edges])
    ends_b = np.array([tiles[b] for _, b in edges])
    return ends_a, ends_b


def loop_cut(labels: np.ndarray, loop: int, ends_a: np.ndarray, ends_b: np.ndarray) -> LinearConstraint:
    """Rule for one loop: at least 2 chosen edges must leave it (have exactly one end on the loop).

    A separate loop has none, a loop that is part of one big circuit has 2 or more.
    Returns the constraint  2 <= sum of x[e] over the edges leaving the loop.
    """
    m = len(ends_a)

    first_on  = labels[ends_a] == loop       # per edge: is the first end on the loop?
    second_on = labels[ends_b] == loop       # per edge: is the second end on the loop?
    leaving   = first_on != second_on        # per edge: exactly one end on the loop?   (True/False array)

    # loop k (chosen edges, solid)
    # ┌────────┐
    # │ t1 ── t2 ┈┈┈┈┈ t3      dashed t2┈t3 = a leaving edge, NOT chosen
    # │ │      │               (t3 is on another loop)
    # │ t4 ── t5 ┈┈┈┈┈ t6
    # └────────┘

    cols = np.nonzero(leaving)[0]            # the edge numbers where leaving is True
    # a single matrix row: a 1 in each of those columns
    row = coo_matrix((np.ones(len(cols)), (np.zeros(len(cols), dtype=int), cols)), shape=(1, m))

    return LinearConstraint(row.tocsr(), 2, np.inf)


def solve_single_loop(lb: np.ndarray, ub: np.ndarray, tiles: dict, edges: list) -> np.ndarray:
    """Chosen edges that form exactly one loop through every tile."""
    ends_a, ends_b = edge_ends(tiles, edges)             # fixed for the whole run
    constraints = [degree_constraint(tiles, edges)]      # rules so far: 2 used edges per tile

    # cutting planes: solve, look at the loops, forbid each separate loop, solve again
    while True:
        chosen = solve_edges(lb, ub, constraints)
        labels = label_loops(chosen, tiles, edges)
        n_loops = labels.max() + 1
        if n_loops == 1:                                 # one loop through every tile: done
            return chosen                                # (check before adding rules: a loop covering all tiles has no leaving edges)
        for k in range(n_loops):                         # rules only ever pile up, old ones stay valid
            constraints.append(loop_cut(labels=labels, loop=k, ends_a=ends_a, ends_b=ends_b))


def total_cost(chosen: np.ndarray, tiles: dict, edge_id: dict, offset: int = 1) -> int:
    """Sum of cost[shape] * (1 + row + 1000 * column) over all tiles (row, column counted from the grid)."""
    total = 0
    for (y, x) in tiles:
        # the directions of this tile's two chosen edges (an edge into a wall does not exist -> skipped)
        openings = frozenset((dy, dx) for dy, dx in DIRS
                             if chosen[edge_id.get(((y, x), (y + dy, x + dx)), -1)]
                             and ((y, x), (y + dy, x + dx)) in edge_id)
        # two openings = one shape; position counted from the grid, without the '#' frame
        total += cost[SHAPE_OF[openings]] * (1 + (y - offset) + (x - offset) * 1000)
    return total


if __name__ == '__main__':
    expected = {'test.txt': 662985, 'test_2.txt': 50104, 'test_3.txt': 2663193, 'in.txt': 8736912679}
    for path in (t_f, t2_f, t3_f, in_f):
        # checks for each step, to compare with the expected numbers while building the model
        board = read_board(path, offset=1)
        tiles, edges, edge_id = build_edges(board)
        lb, ub = fixed_bounds(board, tiles, edges, edge_id)
        print(f'{path.name}: {len(tiles)} tiles, {len(edges)} edge variables, '
              f'{int(lb.sum())} chosen, {int((ub == 0).sum())} forbidden')
        A = degree_constraint(tiles, edges).A
        print(f'   degree matrix {A.shape}, {A.nnz} ones (should be 2 per edge = {2 * len(edges)}), '
              f'column sums all 2: {bool((A.sum(axis=0) == 2).all())}')
        chosen = solve_edges(lb, ub, [degree_constraint(tiles, edges)])
        labels = label_loops(chosen, tiles, edges)
        print(f'   solved: {int(chosen.sum())} edges chosen, {labels.max() + 1} separate loops')
        ends_a, ends_b = edge_ends(tiles, edges)
        cut = loop_cut(labels, 0, ends_a, ends_b)
        print(f'   rule for loop 0 has {cut.A.nnz} edges leaving it (a separate loop has {int(chosen[(labels[ends_a] == 0) != (labels[ends_b] == 0)].sum())} chosen)')
        final = solve_single_loop(lb, ub, tiles, edges)
        n_loops = label_loops(final, tiles, edges).max() + 1
        got = total_cost(final, tiles, edge_id)
        print(f'   single loop: {n_loops} loops, cost {got}, expected {expected[path.name]}, '
              f'{"OK" if got == expected[path.name] else "not yet"}')
