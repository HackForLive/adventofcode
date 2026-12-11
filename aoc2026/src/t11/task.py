from functools import reduce
from pathlib import Path
from aoc.performance import timer_decorator

curr_dir = Path(__file__).parent
t_f = curr_dir / 'test.txt'
in_f = curr_dir / 'in.txt'

LO, HI = -10**16, 10**16

def parse(line: str):
    """-> (is_add, k, op, t): acc+k or k-acc, optional 'if acc <op> t'."""
    p = line.split()
    is_add = p[2] == 'acc'
    k = int(p[4]) if is_add else int(p[2])
    return is_add, k, (p[7] if 'if' in p else None), (int(p[8]) if 'if' in p else 0)

def run_fwd(start: int, line: str):
    is_add, n, op, t = parse(line=line)

    if op == '<' and start >= t:
        return start 
    elif op == '>' and start <= t:
            return start 
        
    return start + n if is_add else n - start


def merge(intervals):
    out = []
    for lo, hi in sorted(intervals):
        if out and lo <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def start_values(lines: list[str], number: int) -> list[tuple[int, int]]:
    """
    Walk the lines backwards from `number`
    return the intervals of start values that end at `number`."""

    # start interval
    cur = [(number, number)]

    # go in reverse (forward pass is problematic)
    for line in reversed(lines):
        is_add, k, op, t = parse(line)
        if op == '<':
            holds, fails = (LO, t - 1), (t, HI)
        elif op == '>':
            holds, fails = (t + 1, HI), (LO, t)
        else:
            holds, fails = (LO, HI), (1, 0)                    # fails: empty
        nxt = []

        # iterate all intervals
        for lo, hi in cur:
            # line applied: invert it, keep where the condition holds

            # interval - k (acc + k) ... k - interval (k - acc)
            p_lo, p_hi = (lo - k, hi - k) if is_add else (k - hi, k - lo)
            p_lo, p_hi = max(p_lo, holds[0]), min(p_hi, holds[1])
            if p_lo <= p_hi:
                nxt.append((p_lo, p_hi))
            # line skipped: value unchanged, keep where the condition fails
            q_lo, q_hi = max(lo, fails[0]), min(hi, fails[1])
            if q_lo <= q_hi:
                nxt.append((q_lo, q_hi))
        cur = merge(nxt)
    return cur


@timer_decorator
def solve_1(p: Path, number: int):
    with open(p, 'r', encoding='utf8') as f:
        lines = [''.join([c for c in line.strip()]) for line in f.readlines()]
        return reduce(lambda acc, line: run_fwd(start=acc, line=line), lines, number)

@timer_decorator
def solve_2(p: Path, number: int):
    with open(p, 'r', encoding='utf8') as f:
        lines = [line.strip() for line in f if line.strip()]
    return sum(hi - lo + 1 for lo, hi in start_values(lines, number))

if __name__ == '__main__':
    cases = [
        (solve_1, t_f, {'number': 2026}, 3545),
        (solve_1, in_f, {'number': 2026}, 10899657),
        (solve_2, t_f, {'number': 2026}, 40),
        (solve_2, in_f, {'number': 2026}, 174664516251382)
    ]
    for solver, path, kwargs, expected in cases:
        got = solver(p=path, **kwargs)
        assert got == expected, f"{solver.__name__}({path.name}): got {got}, expected {expected}"
    print("All passed!")
