from collections import defaultdict
from fractions import Fraction
from pathlib import Path


from aoc.performance import timer_decorator

curr_dir = Path(__file__).parent
t_f = curr_dir / 'test.txt'
in_f = curr_dir / 'in.txt'

# --- Earlier approach: resolve one point at a time -----------------------------
# Kept to show why it is not enough. A line is usable only when it has exactly one
# unknown point. On in.txt this stops making progress before X is reached: what is
# left are lines with two or more unknowns each. Some of those depend on each other
# in cycles, so they have to be solved together (see gaussian_elimination below).

def compute_points(points: dict[str, tuple[int,int]], line: str) -> tuple[str, tuple[int,int]] | None:
    """Return the point this line can newly define, or None if it cannot (yet)."""
    name, rest = line.split(' is ')

    # (point to define, points it needs, how to compute it)
    # The lambda delays reading `points` until the needed points are known to exist.
    if rest.startswith('at '):
        y, x = rest.removeprefix('at ').split(',')
        found = [(name, [], lambda: (int(y), int(x)))]
    elif rest.startswith('between '):
        a, b = rest.removeprefix('between ').split(' and ')
        found = [
            (name, [a, b], lambda: ((points[a][0] + points[b][0])//2, (points[a][1] + points[b][1])//2)),  # (A + B) / 2
            (a, [name, b], lambda: (2*points[name][0] - points[b][0], 2*points[name][1] - points[b][1])),  # 2N - B
            (b, [name, a], lambda: (2*points[name][0] - points[a][0], 2*points[name][1] - points[a][1])),  # 2N - A
        ]
    else:
        coord, name_from = rest.split(' from ')
        y, x = coord.split(',')
        found = [
            (name, [name_from], lambda: (points[name_from][0] + int(y), points[name_from][1] + int(x))),
            (name_from, [name], lambda: (points[name][0] - int(y), points[name][1] - int(x))),
        ]

    # Never redefine a known point: the first value found for it is kept.
    for target, needs, compute in found:
        if target not in points and all(n in points for n in needs):
            return target, compute()
    return None


def propagate_points(lines: list[str]) -> dict[str, tuple[int,int]]:
    """Apply lines repeatedly until a whole pass adds no new point."""
    points: dict[str, tuple[int, int]] = {}
    count = -1

    while len(points) > count:
        count = len(points)
        unused = []
        for line in lines:
            if found := compute_points(points=points, line=line):
                name, location = found
                points[name] = location
            else:
                unused.append(line)
        lines = unused

    return points


# --- Gaussian elimination ------------------------------------------------------
# A linear equation: sum(coefficient * point) = value.
# Both numbers of a coordinate share the coefficients, so they are solved together.
Terms = dict[str, Fraction]
Value = tuple[Fraction, Fraction]


def parse_equation(line: str) -> tuple[Terms, Value]:
    """
    terms => variable and their scaling => lhs of eqn 
    value => rhs value of eqn
    """
    name, rest = line.split(' is ')
    terms: defaultdict[str, Fraction] = defaultdict(Fraction)
    value = '0,0'

    if rest.startswith('at '):          # N = v
        terms[name] += 1
        value = rest.removeprefix('at ')
    elif rest.startswith('between '):   # 2N - A - B = 0
        a, b = rest.removeprefix('between ').split(' and ')
        terms[name] += 2
        terms[a] -= 1
        terms[b] -= 1
    else:                               # N - M = d
        value, name_from = rest.split(' from ')
        terms[name] += 1
        terms[name_from] -= 1

    first, second = value.split(',')
    # Fraction is used due to possible divisions in gaussian elimination
    return {k: v for k, v in terms.items() if v}, (Fraction(int(first)), Fraction(int(second)))


def substitute(terms: Terms, value: Value, name: str, row: tuple[Terms, Value]) -> Value:
    """Subtract a multiple of `row` so that `name` disappears from the equation.

    `row` has coefficient 1 for `name`, so the multiple is the coefficient of
    `name` in `terms`. Changes `terms` in place and returns the new value.
    """
    row_terms, row_value = row
    factor = terms.pop(name)
    for other, coefficient in row_terms.items():
        if other == name:
            continue
        terms[other] = terms.get(other, Fraction(0)) - factor * coefficient
        if not terms[other]:
            del terms[other]
    return (value[0] - factor * row_value[0], value[1] - factor * row_value[1])

def gaussian_elimination(equations: list[tuple[Terms, Value]]) -> dict[str, Value]:
    """Solve all equations together and return every uniquely determined point.

    Equations are added one at a time to `rows`. Each row is stored under one of
    its names, the pivot, and reads:

        pivot + sum(coefficient * free name) = value

    Invariant after every equation: a pivot has coefficient 1 in its own row and
    appears in no other row.

    For each new equation:
      1. Reduce:    substitute every name that already is a pivot.
      2. Check:     if no names are left, it must read 0 = 0. It then added
                    nothing new; any other value is a contradiction.
      3. Normalize: pick a remaining name as pivot and divide by its coefficient.
      4. Eliminate: substitute the new pivot out of all earlier rows.

    Because earlier rows are cleaned immediately (Gauss-Jordan elimination), no
    back substitution is needed at the end.

    Cycles need no special handling. Example with N = B + 2 and N between A and B,
    where A = 0:
        N - B = 2
        2N - B = 0     (2N - A - B = 0 with A substituted)
    Neither line gives a value alone. Substituting N = B + 2 into the second
    gives B = -4, and then N = -2.

    Note: this modifies the term dicts passed in.
    """
    # pivot name -> (terms, value) of its row
    rows: dict[str, tuple[Terms, Value]] = {}

    for terms, value in equations:
        # 1. reduce
        for name in [n for n in terms if n in rows]:
            value = substitute(terms, value, name, rows[name])

        # 2. check
        if not terms:
            if any(value):
                raise ValueError('contradicting equations')
            continue

        # 3. normalize
        pivot, scale = next(iter(terms.items()))
        terms = {k: v / scale for k, v in terms.items()}
        value = (value[0] / scale, value[1] / scale)

        # 4. eliminate
        for name, (other_terms, other_value) in rows.items():
            if pivot in other_terms:
                rows[name] = (other_terms, substitute(other_terms, other_value, pivot, (terms, value)))

        rows[pivot] = (terms, value)

    # A row with only its pivot is a fixed value. A row that still has free names
    # means the input does not pin that point down.
    return {name: value for name, (terms, value) in rows.items() if len(terms) == 1}


# X could not be found straightaway; solve eqn system
#   ┌──────────────────────┬────────────────┐
#   │         Line         │    Equation    │
#   ├──────────────────────┼────────────────┤
#   │ N is at v            │ N = v          │
#   ├──────────────────────┼────────────────┤
#   │ N is +d from M       │ N - M = d      │
#   ├──────────────────────┼────────────────┤
#   │ N is between A and B │ 2N - A - B = 0 │
#   └──────────────────────┴────────────────┘
def get_quantum_point(lines: list[str], target: str) -> str:
    points = propagate_points(lines)
    if target not in points:
        print(f'one-at-a-time stalled at {len(points)} points without {target}, '
              'solving all equations together')

    solved = gaussian_elimination([parse_equation(line) for line in lines])
    if target not in solved:
        raise ValueError(f'{target} is not determined by the input')

    first, second = solved[target]
    if first.denominator != 1 or second.denominator != 1:
        raise ValueError(f'{target} is not a whole point: {first},{second}')
    return f"{first},{second}"


@timer_decorator
def solve_1(p: Path, target: str):
    with open(p, 'r', encoding='utf8') as f:
        lines = [l.strip() for l in f if l.strip()]
    points = propagate_points(lines)
    if target not in points:
        print(f'Could not found resolve location for {target}')
    y,x = points[target]
    return f"{y},{x}"

@timer_decorator
def solve_2(p: Path, target: str):
    with open(p, 'r', encoding='utf8') as f:
        lines = [l.strip() for l in f if l.strip()]
    return get_quantum_point(lines, target)

if __name__ == '__main__':
    cases = [
        (solve_1, t_f, {'target': 'SHOVEL'}, '10185,13797'),
        (solve_1, in_f, {'target': 'SHOVEL'}, '15512,14274'),
        (solve_2, in_f, {'target': 'X'}, '12187,14041'),
    ]
    for solver, path, kwargs, expected in cases:
        got = solver(p=path, **kwargs)
        assert got == expected, f"{solver.__name__}({path.name}): got {got}, expected {expected}"
    print("All passed!")
