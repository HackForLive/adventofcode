from collections import Counter
from math import prod
from pathlib import Path

from aoc.performance import timer_decorator

curr_dir = Path(__file__).parent
t_f = curr_dir / 'test.txt'
t_f2 = curr_dir / 'test_2.txt'
t_f3 = curr_dir / 'test_3.txt'
in_f = curr_dir / 'in.txt'


sequence = "roygbv"
n = len(sequence)

positions = {c: i for i, c in enumerate(sequence)}

distances = {
    a: {
        b: (positions[b] - positions[a]) % n or n
        for b in sequence
    }
    for a in sequence
}

@timer_decorator
def solve_1(p: Path):
    res = 0
    curr = sequence[0]
    with open(p, 'r', encoding='utf8') as f:
        for l in f:
            for c in l:
                if not c.strip() :
                    break
                res += distances[curr][c.strip()]
                curr = c.strip()
    return res

# @timer_decorator
# def solve_2(p: Path):
#     return top3_key_product(p, ascending=True)

if __name__ == '__main__':
    assert solve_1(p=t_f) == 11
    assert solve_1(p=t_f2) == 30
    assert solve_1(p=t_f3) == 35
    assert solve_1(p=in_f) == 3337

    # assert solve_2(p=t_f) == 193050
    # assert solve_2(p=in_f) == 49776384
    print("All passed!")
