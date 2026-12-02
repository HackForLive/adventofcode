from collections import Counter
from itertools import takewhile
from pathlib import Path

from aoc.performance import timer_decorator

curr_dir = Path(__file__).parent
t_f = curr_dir / 'test.txt'
t_f2 = curr_dir / 'test_2.txt'
t_f3 = curr_dir / 'test_3.txt'
t_f4 = curr_dir / 'test_4.txt'
in_f = curr_dir / 'in.txt'


sequence = "roygbv"
n = len(sequence)

positions = {c: i for i, c in enumerate(sequence)}

# Steps from a to b around the cycle; a -> a is a full loop (n), not 0.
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
        for line in f:
            # Each line is read up to its first whitespace character.
            for c in takewhile(lambda ch: not ch.isspace(), line):
                res += distances[curr][c]
                curr = c
    return res


@timer_decorator
def solve_2(p: Path):
    with open(p, 'r', encoding='utf8') as f:
        counter = Counter(c for line in f for c in line if c != '\n')

    start = sequence[0]
    res = 0
    remaining = set(counter)

    while remaining:
        # Distances from `start` are distinct per color, so the max is unique.
        nxt = max(remaining, key=lambda i: distances[start][i])
        remaining.remove(nxt)
        # Walk to the farthest color, then do a full loop for each repeat.
        res += distances[start][nxt] + n * (counter[nxt] - 1)
        start = nxt
    return res


if __name__ == '__main__':
    assert solve_1(p=t_f) == 11
    assert solve_1(p=t_f2) == 30
    assert solve_1(p=t_f3) == 35
    assert solve_1(p=in_f) == 3337

    assert solve_2(p=t_f4) == 32
    assert solve_2(p=in_f) == 5539
    print("All passed!")
