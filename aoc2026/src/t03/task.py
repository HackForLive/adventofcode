from collections import Counter
import numpy as np
from itertools import pairwise, takewhile
from pathlib import Path

from aoc.performance import timer_decorator

curr_dir = Path(__file__).parent
t_f = curr_dir / 'test.txt'
t_f2 = curr_dir / 'test_2.txt'
in_f = curr_dir / 'in.txt'


def squares(matrix: np.matrix) -> int:
    """
    just a [y, x] point + fix length
    """
    res = 0
    for y, x in np.ndindex(matrix.shape):
        if matrix[y, x] != '#':
            continue
        n = 1
        # for each length
        while (n + y < matrix.shape[0]) and (n + x < matrix.shape[1]):
            if (matrix[y, x+n] == '#') and (matrix[y+n, x] == '#') and (matrix[y+n, x+n] == '#'):
                res +=1
            n += 1 
    return res


def rotated_squares(matrix: np.matrix) -> int:
    """
    Every square (any rotation) = corner P + edge vector v=(a, b) with a > 0, b >= 0,
    and w = v rotated by 90deg = (-b, a). Corners: P, P+v, P+v+w, P+w.
    Of the 4 rotations of an edge vector exactly one lies in (a > 0, b >= 0),
    so each square is counted exactly once. b == 0 -> axis-aligned squares.
    """
    h, w = matrix.shape
    grid = np.asarray(matrix) == '#'

    def hit(y: int, x: int) -> bool:
        return 0 <= y < h and 0 <= x < w and grid[y, x]

    res = 0
    # skip '.' and visit only '#'
    for y, x in zip(*np.nonzero(grid)):
        y, x = int(y), int(x)
        # edge vector (dx, dy) = (a, b)
        for a in range(1, w):
            for b in range(0, h):
                if (hit(y + b, x + a)                  # P + v
                        and hit(y + b + a, x + a - b)  # P + v + w
                        and hit(y + a, x - b)):        # P + w
                    res += 1
    return res

@timer_decorator
def solve_1(p: Path):
    with open(p, encoding='utf-8', mode='r') as f:
        arr_2d = np.array([[c for c in line.strip()] for line in f.readlines()])
        matrix = np.asmatrix(arr_2d)
        return squares(matrix=matrix)

@timer_decorator
def solve_2(p: Path):
    with open(p, encoding='utf-8', mode='r') as f:
        arr_2d = np.array([[c for c in line.strip()] for line in f.readlines()])
        matrix = np.asmatrix(arr_2d)
        return rotated_squares(matrix=matrix)

if __name__ == '__main__':
    cases = [
        (solve_1, t_f, 30),
        (solve_1, in_f, 309),
        (solve_2, t_f2, 196),
        (solve_2, in_f, 1321),
    ]
    for solver, path, expected in cases:
        got = solver(p=path)
        assert got == expected, f"{solver.__name__}({path.name}): got {got}, expected {expected}"
    print("All passed!")
