from collections import deque
from heapq import heapify, heappop, heappush
from pathlib import Path

import numpy as np

from aoc.performance import timer_decorator

curr_dir = Path(__file__).parent
t_f = curr_dir / 'test.txt'
t2_f = curr_dir / 'test_2.txt'
t3_f = curr_dir / 'test_3.txt'
in_f = curr_dir / 'in.txt'

allowed = ['|','-','F','7','L','J']

cost = [2,3,5,7,11,13]

cc = {c:p for c,p in zip(allowed, cost)}


MOVES: dict[str, tuple[tuple[int,int],tuple[int,int]]] = {'|': ((-1, 0), (1, 0)), '-': ((0, -1), (0, 1)), 'F': ((1, 0), (0, 1)),
         'L': ((-1, 0), (0, 1)), '7': ((1, 0), (0, -1)), 'J': ((-1, 0), (0, -1))}
DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def get_matrix_with_offset(matrix: np.matrix, val: str, offset: int) -> np.ndarray:
    rows, cols = offset, offset
    offset_matrix = np.full((2*rows+matrix.shape[0], 2*cols+matrix.shape[1]), fill_value=val, 
                            dtype=str)
    offset_matrix[rows:rows+matrix.shape[0], cols:cols+matrix.shape[1]] = matrix
    return offset_matrix

def bfs(loc: tuple[int, int], matrix: np.ndarray) -> int:
    q = deque()
    q.appendleft((0, loc))

    visited = set()

    while len(q) >= 0:
        curr: tuple[int, tuple[int, int]] = q.popleft()
        n, curr_loc = curr
        y,x = curr_loc
        if matrix[curr_loc] == 'S':
            return n
        if curr_loc in visited:
            continue
        if curr_loc in visited:
                    continue

        for dy, dx in DIRS:
            next_s = matrix[y+dy, x+dx]
            if next_s == '#' or next_s == '@':
                continue
            q.append((n+1, (y+dy, x+dx)))

        visited.add(curr_loc)
    return -1

def get_shortest_path(matrix: np.ndarray) -> int:
    robots = [(int(i[0]), int(i[1])) for i in zip(*np.where(matrix == '@'))]

    res = 0
    for r in robots:
        res += bfs(loc=r, matrix=matrix)
    return res

@timer_decorator
def solve_1(p: Path, start_adj: int = 0):
    with open(p, 'r', encoding='utf8') as f:
        lines = [[c for c in line.strip()] for line in f.readlines()]

        res = 1
        i = 0
        current = []
        while i < len(lines):
            if lines[i]:
                current.append(lines[i])
            elif (not lines[i]) or (i+1 == len(lines)):
                arr_2d = np.array(current)
                matrix = np.asmatrix(arr_2d)
                # matrix_with_offset = get_matrix_with_offset(matrix=matrix, val='#', offset=offset)
                res *= get_shortest_path(matrix=matrix)
                current = []
            i = i + 1
        if current:
            arr_2d = np.array(current)
            matrix = np.asmatrix(arr_2d)
            # matrix_with_offset = get_matrix_with_offset(matrix=matrix, val='#', offset=offset)
            res *= get_shortest_path(matrix=matrix)
            print(matrix)
    return res
    # return get_microseconds(matrix=matrix_with_offset, offset=offset)

# @timer_decorator
# def solve_2(p: Path, start_adj: int = 0):
#     offset = 1
#     with open(p, 'r', encoding='utf8') as f:
#         arr_2d = np.array([[c for c in line.strip()] for line in f.readlines()])
#         matrix = np.asmatrix(arr_2d)
#         matrix_with_offset = get_matrix_with_offset(matrix=matrix, val='#', offset=offset)
#     return get_full_board_microseconds(matrix=matrix_with_offset, offset=offset)

if __name__ == '__main__':
    cases = [
        (solve_1, t_f, {}, 48384),
        (solve_1, in_f, {}, 48932352000),
        # (solve_2, t_f, {}, 662985),
        # (solve_2, t2_f, {}, 50104),
        # (solve_2, t3_f, {}, 2663193),
        # (solve_2, in_f, {}, 8736912679),
    ]
    for solver, path, kwargs, expected in cases:
        got = solver(p=path, **kwargs)
        assert got == expected, f"{solver.__name__}({path.name}): got {got}, expected {expected}"
    print("All passed!")
