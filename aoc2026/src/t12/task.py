# Once you have your fully-expanded map, you need to find the fewest steps required to get from any position 
# in the leftmost column (the front door) to any position in the rightmost column (the receiving department).
# In the above example, this would take 19472200 steps.

# Start with a recursive deployment of room T, perform a total of eight recursive expansions, 
# and then deploy every room on your resulting map in mundane mode. Then, what is the fewest steps 
# required to get from any empty space in the leftmost column to any empty space in the rightmost column?


import sys
from collections import deque
from functools import reduce
from heapq import heappop, heappush
from pathlib import Path
from aoc.performance import timer_decorator

import numpy as np

curr_dir = Path(__file__).parent
t_f = curr_dir / 'test.txt'
in_f = curr_dir / 'in.txt'

DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))
# side ids used by bfs_edges: 0 left, 1 top, 2 right, 3 bottom
SIDES = ((0, -1), (-1, 0), (0, 1), (1, 0))
INF = sys.maxsize
MAX_DEPTH = 10  # mundane (1) + deployment of T (2) + 8 expansions

def can_move(pos: tuple[int,int], s: tuple[int,int]):
    y,x  = pos
    return y >= 0 and x >= 0 and y < s[0] and x < s[1]

def bfs(start: tuple[int,int], m: np.matrix) -> dict[tuple[int,int], int]:
    q = deque() 
    q.append((1, start))

    vis = set()
    res = dict()
    while q:
        l, (y, x) = q.popleft()

        if (y,x) in vis:
            continue

        if m[(y,x)] != '.':
            continue

        for dy,dx in DIRS:
            yy = y + dy
            xx = x + dx
            if can_move(pos=(yy,xx), s=m.shape):
                q.append((l+1, (yy,xx)))
        vis.add((y,x))
        res[(y,x)]=l
    return res
    


def bfs_edges(m: np.matrix) -> list[tuple[int,int]]:
    # 4 edges
    # left edge id 0, top edge id 1, ...
    open_edges = []
    n = m.shape[0]
    mid = n//2 # ensured

    l = (mid, 0)
    r = (mid,n-1)
    t = (0, mid)
    b = (n-1, mid)

    pts = bfs(start=l, m=m)
    if t in pts.keys():
        open_edges.append((0,1, pts[t]))
    if r in pts.keys():
        open_edges.append((0,2, pts[r]))
    if b in pts.keys():
        open_edges.append((0,3, pts[b]))

    pts = bfs(start=t, m=m)
    if r in pts.keys():
        open_edges.append((1,2, pts[r]))
    if b in pts.keys():
        open_edges.append((1,3, pts[b]))

    pts = bfs(start=b, m=m)
    if r in pts.keys():
        open_edges.append((3,2, pts[r]))

    return open_edges

def mundane_costs(m: np.matrix) -> list[list[int]]:
    costs = [[INF] * 4 for _ in range(4)]
    for a, b, length in bfs_edges(m=m):
        costs[a][b] = costs[b][a] = length
    return costs

def recursive_costs(shape: np.matrix, prev: dict[str, list[list[int]]]) -> list[list[int]]:
    n = shape.shape[0]
    mid = n // 2
    # subroom holding the outer door of each side, indexed by side id
    doors = ((mid, 0), (0, mid), (mid, n-1), (n-1, mid))
    grid = shape.tolist()
    costs = [[INF] * 4 for _ in range(4)]

    for start in range(4):
        pq = [(0, *doors[start], start)]
        best = {}
        while pq:
            d, y, x, i = heappop(pq)
            if d > best.get((y, x, i), INF):
                continue

            child = prev[grid[y][x]]
            for o in range(4):
                if child[i][o] == INF:
                    continue
                nd = d + child[i][o]
                yy, xx = y + SIDES[o][0], x + SIDES[o][1]
                if can_move(pos=(yy, xx), s=shape.shape):
                    key = (yy, xx, (o+2) % 4)  # leave right -> enter left
                    if nd < best.get(key, INF):
                        best[key] = nd
                        heappush(pq, (nd, *key))
                elif (y, x) == doors[o]:
                    costs[start][o] = min(costs[start][o], nd)

    return costs

def shortest_path_from_left_to_right(rooms: dict[str, tuple[np.matrix, np.matrix]]) -> int:
    # memo[shape][depth][in][out], depth 1 is mundane
    memo = {name: {1: mundane_costs(mundane)} for name, (_, mundane) in rooms.items()}

    for depth in range(2, MAX_DEPTH):
        prev = {name: memo[name][depth-1] for name in rooms}
        for name, (recursive, _) in rooms.items():
            memo[name][depth] = recursive_costs(shape=recursive, prev=prev)

    prev = {name: memo[name][MAX_DEPTH-1] for name in rooms}
    memo['T'][MAX_DEPTH] = recursive_costs(shape=rooms['T'][0], prev=prev)

    # costs count cells, steps are one less
    return memo['T'][MAX_DEPTH][0][2] - 1

@timer_decorator
def solve_1(p: Path):
    with open(p, 'r', encoding='utf8') as f:

        is_recursive = False
        room_name = ''
        recursive = []
        mundane = []

        rooms = {}
        for l in f:
            line = l.strip()
            if line.startswith('Room'):
                mundane = []
                recursive = []

                room_name = line.split('"')[1].strip()
                is_recursive = True
                continue
            elif line and is_recursive:
                recursive.append([l for l in line])
            elif line and not is_recursive:
                mundane.append([l for l in line])
            else:
                if recursive and is_recursive:
                    is_recursive = False
                elif mundane and room_name not in rooms:
                    recursive_matrix = np.asmatrix(np.array(recursive))
                    mundane_matrix = np.asmatrix(np.array(mundane))
                    rooms[room_name] = (recursive_matrix, mundane_matrix)

        recursive_matrix = np.asmatrix(np.array(recursive))
        mundane_matrix = np.asmatrix(np.array(mundane))
        rooms[room_name] = (recursive_matrix, mundane_matrix)
        return shortest_path_from_left_to_right(rooms=rooms)

if __name__ == '__main__':
    cases = [
        (solve_1, t_f, {}, 19472200),
        (solve_1, in_f, {}, 869421737046640),
    ]
    for solver, path, kwargs, expected in cases:
        got = solver(p=path, **kwargs)
        assert got == expected, f"{solver.__name__}({path.name}): got {got}, expected {expected}"
    print("All passed!")
