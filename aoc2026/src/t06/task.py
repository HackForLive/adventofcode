from pathlib import Path


from aoc.performance import timer_decorator

curr_dir = Path(__file__).parent
t_f = curr_dir / 'test.txt'
in_f = curr_dir / 'in.txt'


def build_rows(mat: dict, corner: str, second: str) -> list[list[str]]:
    # first row: walk along the border (3 links) until the next corner (2 links)
    row = [corner, second]
    while len(mat[row[-1]]) == 3:
        row.append(next(n for n in mat[row[-1]] if n != row[-2] and len(mat[n]) < 4))

    # next rows: each point has exactly one neighbor which is not placed yet
    rows, seen = [], set()
    while row:
        rows.append(row)
        seen.update(row)
        row = [n for node in row for n in mat[node] if n not in seen]
    return rows


def get_middle_point(mat: dict) -> int:
    # any corner will do: rotating or mirroring the grid keeps the middle in place
    corner = next(k for k, v in mat.items() if len(v) == 2)
    rows = build_rows(mat, corner, next(iter(mat[corner])))
    return int(rows[len(rows) // 2][len(rows[0]) // 2])


def find_coordinate(mat: dict, coord: dict[int,tuple[int, int]], target: int) -> str:
    res = (-1,-1)

    # every corner as [0,0], with each of its two neighbors as the x direction
    corners = [k for k, v in mat.items() if len(v) == 2]
    for corner in corners:
        for second in mat[corner]:
            rows = build_rows(mat, corner, second)
            grid = {int(node): (x, y)
                    for y, row in enumerate(rows)
                    for x, node in enumerate(row)}

            # grid fits only if all known points share the same offset
            offsets = {(cx - grid[i][0], cy - grid[i][1]) for i, (cx, cy) in coord.items()}
            if len(offsets) == 1:
                dx, dy = offsets.pop()
                res = (grid[target][0] + dx, grid[target][1] + dy)
                return str(','.join((str(i) for i in res)))

    return str(','.join((str(i) for i in res)))


@timer_decorator
def solve_1(p: Path):
    mat = {}
    with open(p, 'r', encoding='utf8') as f:
        for l in f:
            num, neighbor_list = l.strip().split('-',maxsplit=1)
            neighbors = neighbor_list.split(',')
            for n in neighbors:
                mat[num] = mat.get(num, set()).union([n])
                mat[n] = mat.get(n, set()).union([num])
    return get_middle_point(mat)


# The light with ID 1 goes at coordinates 47,30.
# The light with ID 2 goes at coordinates 29,59.
# The light with ID 3 goes at coordinates 56,35.
# the light with ID 1 at 11,20 
# the light with ID 2 at 10,22 
# the light with ID 3 at 12,20, 

# ID 7 would end up at coordinates 12,22.
@timer_decorator
def solve_2(p: Path, coord: dict[int, tuple[int,int]], target: int):
    mat = {}
    with open(p, 'r', encoding='utf8') as f:
        for l in f:
            num, neighbor_list = l.strip().split('-',maxsplit=1)
            neighbors = neighbor_list.split(',')
            for n in neighbors:
                mat[num] = mat.get(num, set()).union([n])
                mat[n] = mat.get(n, set()).union([num])
    return find_coordinate(mat, coord=coord, target=target)


if __name__ == '__main__':
    cases = [
        (solve_1, t_f, {}, 6),
        (solve_1, in_f, {}, 1657),
        (solve_2, t_f, {'coord': {1: (11, 20), 2: (10, 22), 3: (12, 20)}, 'target': 7}, '12,22'),
        (solve_2, in_f, {'coord': {1: (47, 30), 2: (29,59), 3: (56,35)}, 'target': 2026}, '30,40'),
    ]
    for solver, path, kwargs, expected in cases:
        got = solver(p=path, **kwargs)
        assert got == expected, f"{solver.__name__}({path.name}): got {got}, expected {expected}"
    print("All passed!")
