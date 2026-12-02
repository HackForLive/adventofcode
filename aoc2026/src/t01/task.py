from collections import Counter
from math import prod
from pathlib import Path

from aoc.performance import timer_decorator

curr_dir = Path(__file__).parent
t_f = curr_dir / 'test.txt'
in_f = curr_dir / 'in.txt'

def top3_key_product(p: Path, ascending: bool):
    with open(p, 'r', encoding='utf8') as f:
        counts = sorted(Counter(int(l) for l in f).items(), key=lambda x: x[1])
    if not ascending:
        counts.reverse()
    return prod(k for k, _ in counts[:3])

@timer_decorator
def solve_1(p: Path):
    return top3_key_product(p, ascending=False)

@timer_decorator
def solve_2(p: Path):
    return top3_key_product(p, ascending=True)

if __name__ == '__main__':
    cases = [
        (solve_1, t_f, 186276),
        (solve_1, in_f, 65837772),
        (solve_2, t_f, 193050),
        (solve_2, in_f, 49776384),
    ]
    for solver, path, expected in cases:
        got = solver(p=path)
        assert got == expected, f"{solver.__name__}({path.name}): got {got}, expected {expected}"
    print("All passed!")
