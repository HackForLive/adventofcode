from functools import reduce
from pathlib import Path
from aoc.performance import timer_decorator

curr_dir = Path(__file__).parent
t_f = curr_dir / 'test.txt'
in_f = curr_dir / 'in.txt'


def run_instr(start: int, line: str):
    parts = [i.strip() for i in line.split(' ') if i.strip()]
    if '<' in parts:
        if int(parts[-1]) <= start:
            return start
    if '>' in parts:
        if int(parts[-1]) >= start:
            return start
    
    if parts[2] == 'acc':
        return start + int(parts[4])

    else:
        return int(parts[2]) - start

@timer_decorator
def solve_1(p: Path, number: int):
    with open(p, 'r', encoding='utf8') as f:
        lines = [''.join([c for c in line.strip()]) for line in f.readlines()]
        return reduce(lambda acc, line: run_instr(start=acc, line=line), lines, number)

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
        (solve_1, t_f, {'number': 2026}, 3545),
        (solve_1, in_f, {'number': 2026}, 10899657),
        # (solve_2, t_f, {}, 662985),
        # (solve_2, in_f, {}, 8736912679),
    ]
    for solver, path, kwargs, expected in cases:
        got = solver(p=path, **kwargs)
        assert got == expected, f"{solver.__name__}({path.name}): got {got}, expected {expected}"
    print("All passed!")
