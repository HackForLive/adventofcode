from collections import deque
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


def can_place(fit: str, pos: tuple[int, int], matrix: np.ndarray) -> bool:

    shapeUp = matrix[pos[0]-1, pos[1]]
    shapeDown = matrix[pos[0]+1, pos[1]]
    shapeLeft = matrix[pos[0], pos[1]-1]
    shapeRight = matrix[pos[0], pos[1]+1]

    is_connected_up = (shapeUp == '|') or (shapeUp == '7') or (shapeUp == 'F')
    is_connected_down = (shapeDown == '|') or (shapeDown == 'J') or (shapeDown == 'L')
    is_connected_left = (shapeLeft == 'F') or (shapeLeft == 'L') or (shapeLeft == '-')
    is_connected_right = (shapeRight == '7') or (shapeRight == 'J') or (shapeRight == '-')

    can_up = (shapeUp == '.') or is_connected_up
    can_down = (shapeDown == '.') or is_connected_down
    can_left = (shapeLeft == '.') or is_connected_left
    can_right = (shapeRight == '.') or is_connected_right

    if matrix[pos[0], pos[1]] != '.':
        return False
    
    if fit == '|':
        return can_up and can_down and not (is_connected_right or is_connected_left)
    if fit == '-':
        return can_left and can_right and not (is_connected_up or is_connected_down)
    if fit == 'F':
        return can_down and can_right and not (is_connected_left or is_connected_up)
    if fit == 'L':
        return can_up and can_right and not (is_connected_left or is_connected_down)
    if fit == '7':
        return can_down and can_left and not (is_connected_right or is_connected_up)
    if fit == 'J':
        return can_up and can_left and not (is_connected_right or is_connected_down)
    
    raise ValueError(f'Unknown shape {fit}')

def get_matrix_with_offset(matrix: np.matrix, val: str, offset: int) -> np.ndarray:
    rows, cols = offset, offset
    offset_matrix = np.full((2*rows+matrix.shape[0], 2*cols+matrix.shape[1]), fill_value=val, 
                            dtype=str)
    offset_matrix[rows:rows+matrix.shape[0], cols:cols+matrix.shape[1]] = matrix
    return offset_matrix

# So, the print time of a tile in the top-left corner would be multiplied by a position factor of 1 (1 + 0 + 0), whereas the print time of a tile in the bottom-right corner of a board which is 26 tiles tall and 3 tiles wide would be multiplied by a position factor of 2026 (1 + 25 + 2000). (If that bottom-right tile were a J shape, it would take a total of 26338 microseconds (13 * 2026) to print that one trace.)
def get_microseconds(matrix: np.ndarray, offset: int):
    # print(matrix)
    to_print:set[tuple[int,int]] = set()

    # stupid all in O(n^4)
    while True:
        n = 0
        for y, x in np.ndindex(matrix.shape):
            if matrix[y, x] == '#':
                continue
            if matrix[y, x] == '.':
                fits = [i for i in allowed if can_place(fit=i, pos=(y, x), matrix=matrix)]
                if len(fits) == 1:
                    # print((y,x))
                    matrix[y,x] = fits[0]
                    to_print.add((y, x))
                    n += 1
            else:
                to_print.add((y, x))
        if n == 0:
            break
        # print(matrix)
    return sum(cc[matrix[i[0], i[1]]]* (1 + (i[0]-offset) + (i[1]-offset)*1000) for i in to_print)


@timer_decorator
def solve_1(p: Path, start_adj: int = 0):
    offset = 1
    with open(p, 'r', encoding='utf8') as f:
        arr_2d = np.array([[c for c in line.strip()] for line in f.readlines()])
        matrix = np.asmatrix(arr_2d)
        matrix_with_offset = get_matrix_with_offset(matrix=matrix, val='#', offset=offset)
    return get_microseconds(matrix=matrix_with_offset, offset=offset)

# @timer_decorator
# def solve(p: Path, start_adj: int = 0):
#     with open(p, 'r', encoding='utf8') as f:
#         seed, start, n = [l.strip().split(': ')[1] for l in f if l.strip()]
#     return get_pwd(seed=seed, start=int(start)+start_adj, n=int(n))

if __name__ == '__main__':
    cases = [
        (solve_1, t_f, {}, 290521),
        (solve_1, t2_f, {}, 50104),
        (solve_1, t3_f, {}, 1853455),
        (solve_1, in_f, {}, 8019015902),
    ]
    for solver, path, kwargs, expected in cases:
        got = solver(p=path, **kwargs)
        assert got == expected, f"{solver.__name__}({path.name}): got {got}, expected {expected}"
    print("All passed!")
