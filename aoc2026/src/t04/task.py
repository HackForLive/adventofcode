from itertools import combinations
from pathlib import Path

import numpy as np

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


def get_shortest_subs_fft(line: str) -> int:
    """
    Same result as get_shortest_subs, but O(L log L) instead of O(L^2) worst case.

    WHAT
        Finds the shortest n such that `line` is a prefix of a length-n colour sequence
        repeated forever, where '?' matches any colour.

    WHY it can be solved with differences
        Position i lands in slot i % n. A length n is INVALID exactly when two positions
        i < j with DIFFERENT known colours share a slot, i.e. n divides d = j - i.
        So all we need is the set of "conflict distances" d: distances at which some pair
        of different colours occurs. A length n is bad if any multiple of n is a conflict
        distance. The smallest n that is not bad is the answer.

    HOW
        1. Per colour build an indicator array (1 where the colour is, else 0).
           '?' gets no array - it never conflicts.
        2. For every colour pair (a, b) cross-correlate their indicators:
               corr[d] = sum_i A[i] * B[i + d]   = number of (a at i, b at i + d) pairs
           A direct correlation is O(L^2); via FFT it is O(L log L)
           (correlation in the time domain = conj(FFT(A)) * FFT(B) in the frequency domain).
           Zero-pad to N >= 2L so the circular correlation does not wrap around.
           Index d (1..L-1) holds "a before b" at distance d, index N-d holds "b before a".
           corr > 0.5 means at least one pair exists (0.5 absorbs float rounding).
        3. Sieve: bad[n] = any(conflict[n], conflict[2n], conflict[3n], ...)
           -> harmonic sum L/1 + L/2 + ... = O(L log L).
        4. Return the first n in [uniq_c, L-1] that is not bad, otherwise L.
    """
    length = len(line)
    colors = sorted(set(line) - {'?'})
    uniq_c = max(1, len(colors))

    # conflict[d] == True -> two different colours exist at distance d
    conflict = np.zeros(length, dtype=bool)

    arr = np.frombuffer(line.encode('ascii'), dtype=np.uint8)
    size = 1 << (2 * length - 1).bit_length()  # power of two >= 2L, avoids wrap-around
    spectra = {c: np.fft.rfft((arr == ord(c)).astype(np.float64), size) for c in colors}

    for a, b in combinations(colors, 2):
        corr = np.fft.irfft(np.conj(spectra[a]) * spectra[b], size)
        # d > 0: a then b at distance d (index d); b then a at distance d (index size - d)
        conflict[1:] |= corr[1:length] > 0.5
        conflict[1:] |= corr[size - length + 1:][::-1] > 0.5

    for n in range(uniq_c, length):
        # n is bad if any multiple of n (< L) is a conflict distance
        if not conflict[n::n].any():
            return n
    return length


@timer_decorator
def solve_1(p: Path):
    with open(p, 'r', encoding='utf8') as f:
        return sum(get_shortest_subs(line=l.strip()) for l in f)


@timer_decorator
def solve_2(p: Path):
    with open(p, 'r', encoding='utf8') as f:
        line=''.join([l.strip() for l in f])
        return get_shortest_subs(line=line.strip())



@timer_decorator
def solve_1_fft(p: Path):
    with open(p, 'r', encoding='utf8') as f:
        return sum(get_shortest_subs_fft(line=l.strip()) for l in f)


@timer_decorator
def solve_2_fft(p: Path):
    with open(p, 'r', encoding='utf8') as f:
        line = ''.join([l.strip() for l in f])
        return get_shortest_subs_fft(line=line)


if __name__ == '__main__':
    cases = [
        # 16 (3 + 2 + 5 + 4 + 1 + 1)
        (solve_1, t_f, 16),
        (solve_1, in_f, 8101),
        (solve_2, t_f2, 16),
        (solve_2, in_f, 1628),
        # FFT variant must give identical results
        (solve_1_fft, t_f, 16),
        (solve_1_fft, in_f, 8101),
        (solve_2_fft, t_f2, 16),
        (solve_2_fft, in_f, 1628),
    ]
    for solver, path, expected in cases:
        got = solver(p=path)
        assert got == expected, f"{solver.__name__}({path.name}): got {got}, expected {expected}"
    print("All passed!")
