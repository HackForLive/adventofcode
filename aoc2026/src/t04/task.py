from pathlib import Path

from aoc.performance import timer_decorator

curr_dir = Path(__file__).parent
t_f = curr_dir / 'test.txt'
t_f2 = curr_dir / 'test_2.txt'
in_f = curr_dir / 'in.txt'


def get_shortest_subs(line: str) -> int:
    """
    We can have ? r o y g b v characters
    Could be cut off at the end -> does not matter
    """
    # set max possible long subs
    res = len(line)
    # unique colors (without wildcard) is the minimum of the total length
    uniq_c = max(1, len(set(line) - {'?'}))

    # test each length if we can get valid subs
    for n in range(uniq_c, len(line)):
        if is_valid_period(line, n):
            return n

    return res


def is_valid_period(line: str, n: int) -> bool:
    """
    line is a prefix of a sub of length n repeated; '?' matches any color.
    Every position i belongs to slot i % n; all known colors in a slot must be equal.
    """
    slots: list[str | None] = [None] * n
    for i, c in enumerate(line):
        if c == '?':
            continue
        s = i % n
        if slots[s] is None:
            slots[s] = c
        elif slots[s] != c:
            return False
    return True


@timer_decorator
def solve_1(p: Path):
    with open(p, 'r', encoding='utf8') as f:
        return sum(get_shortest_subs(line=l.strip()) for l in f)


@timer_decorator
def solve_2(p: Path):
    with open(p, 'r', encoding='utf8') as f:
        line=''.join([l.strip() for l in f])
        return get_shortest_subs(line=line.strip())



if __name__ == '__main__':
    cases = [
        # 16 (3 + 2 + 5 + 4 + 1 + 1)
        (solve_1, t_f, 16),
        (solve_1, in_f, 8101),
        (solve_2, t_f2, 16),
        (solve_2, in_f, 1628),
    ]
    for solver, path, expected in cases:
        got = solver(p=path)
        assert got == expected, f"{solver.__name__}({path.name}): got {got}, expected {expected}"
    print("All passed!")
