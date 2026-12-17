import math
from pathlib import Path

from aoc.performance import timer_decorator

curr_dir = Path(__file__).parent
t_f = curr_dir / 'test.txt'
t2_f = curr_dir / 'test_2.txt'
in_f = curr_dir / 'in.txt'

def get_idx(number: int, base_len: int) -> int:
    if number < base_len:
        return number
    # position counted from the end of the seed
    m = number - base_len + 1
    # float version, off by one for huge numbers:
    # d = math.ceil((-1 + sqrt(1 + 8*(number-base_len+1))) / 2)
    # quadratic formula, integers only
    d = (math.isqrt(8*m - 7) + 1) // 2
    # index based
    s = m - (d*(d-1))//2

    return get_idx(number=d-1 + (d-s), base_len=base_len)

def get_pwd(seed: str, start: int, n: int):
    numbers = [i for i in seed]

    return ''.join((str(i) for i in (
        numbers[get_idx(number=j, base_len=len(numbers))] for j in range(start,start+n))))

@timer_decorator
def solve(p: Path, start_adj: int = 0, custom_n: int = 0):
    with open(p, 'r', encoding='utf8') as f:
        seed, start, n = [l.strip().split(': ')[1] for l in f if l.strip()]
    return get_pwd(seed=seed, start=int(start)+start_adj-1, n=custom_n if custom_n else int(n))

if __name__ == '__main__':
    cases = [
        (solve, t2_f, {'start_adj': -1, 'custom_n': 6}, 'dccaed'),
        (solve, t2_f, {'start_adj': 2}, 'a'),
        (solve, t2_f, {'start_adj': 1}, 'c'),
        (solve, t2_f, {}, 'c'),
        (solve, t2_f, {'start_adj': -1}, 'd'),
        (solve, t2_f, {'start_adj': -2}, 'e'),
        (solve, t_f, {}, 'dceacbed'),
        (solve, in_f, {}, 'ckscvtksgnvtkwks'),
        (solve, in_f, {'start_adj': 100000000000000}, 'kwcgnvvcsgnvtkwc'),
    ]
    for solver, path, kwargs, expected in cases:
        got = solver(p=path, **kwargs)
        assert got == expected, f"{solver.__name__}({path.name}): got {got}, expected {expected}"
    print("All passed!")
