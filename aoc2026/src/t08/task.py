from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from math import sqrt

from aoc.performance import timer_decorator

curr_dir = Path(__file__).parent
t_f = curr_dir / 'test.txt'
in_f = curr_dir / 'in.txt'

def get_pwd(seed: str, start: int, n: int):
    numbers = [i for i in seed]

    j = 0
    for i in range(1, start + n):
        if start + n< (i*(i+1))/2 + len(numbers)-1:
            j = i
            break

    offset = (j*(j+1))//2 + len(numbers)-1 - (start + n) 
    start = j-1 + offset + 1 + 1
    end = start + n
    for i in range(1, start+n):
        if len(numbers) >= end:
            break        
        for j in reversed(range(i-1, i+i-1)):
            numbers.append(numbers[j])

    return ''.join((str(i) for i  in reversed(numbers[start:end])))

@timer_decorator
def solve(p: Path, start_adj: int = 0):
    with open(p, 'r', encoding='utf8') as f:
        seed, start, n = [l.strip().split(': ')[1] for l in f if l.strip()]
    return get_pwd(seed=seed, start=int(start)+start_adj, n=int(n))

if __name__ == '__main__':
    cases = [
        (solve, t_f, {}, 'dceacbed'),
        (solve, in_f, {}, 'ckscvtksgnvtkwks'),
        (solve, in_f, {'start_adj': 100000000000000}, 'kwcgnvvcsgnvtkwc'),
    ]
    for solver, path, kwargs, expected in cases:
        got = solver(p=path, **kwargs)
        assert got == expected, f"{solver.__name__}({path.name}): got {got}, expected {expected}"
    print("All passed!")
