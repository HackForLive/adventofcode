from collections import deque
import dataclasses
from pathlib import Path

import numpy as np

from aoc.performance import timer_decorator

curr_dir = Path(__file__).parent
t_f = curr_dir / 'test.txt'
in_f = curr_dir / 'in.txt'

@dataclasses.dataclass(frozen=True, init=True)
class Board:
    wide: int
    long: int
    indices: list[int]

def normalize(shape):
    minx = min(x for x,_ in shape)
    miny = min(y for _,y in shape)
    return tuple(sorted((x-minx, y-miny) for x,y in shape))

def rotate(shape):
    return [(y, -x) for x,y in shape]

def flip(shape):
    return [(-x, y) for x,y in shape]

def all_orientations(shape):
    seen = set()
    shapes = []

    cur = shape
    for _ in range(4):
        cur = rotate(cur)
        for s in (cur, flip(cur)):
            n = normalize(s)
            if n not in seen:
                seen.add(n)
                shapes.append(list(n))
    return shapes


def generate_placements(W, L, shapes):
    placements = []
    for shape in shapes:
        maxx = max(x for x,y in shape)
        maxy = max(y for x,y in shape)
        for px in range(W - maxx):
            for py in range(L - maxy):
                mask = 0
                for dx,dy in shape:
                    bit = (py + dy) * W + (px + dx)
                    mask |= 1 << bit
                placements.append(mask)
    return placements


def connected_components(mask, W, L):
    free = ~mask & ((1 << (W*L)) - 1)
    visited = 0
    components = []

    while free:
        start = free & -free
        stack = [start]
        comp = 0

        while stack:
            cell = stack.pop()
            if visited & cell:
                continue
            visited |= cell
            comp |= cell

            idx = (cell.bit_length() - 1)
            x = idx % W
            y = idx // W

            for nx,ny in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if 0 <= nx < W and 0 <= ny < L:
                    nbit = 1 << (ny*W + nx)
                    if free & nbit:
                        stack.append(nbit)

        components.append(comp)
        free &= ~comp

    return components



def feasible(W, L, base_shapes, tile_count):
    T = len(base_shapes)

    # --- preprocess orientations ---
    rotations = [all_orientations(shape) for shape in base_shapes]

    for b in base_shapes:
        for o in all_orientations(b):
            tmp=np.zeros((3,3))
            for x,y in o:
                tmp[y,x]=1
            print(tmp)
    # print(rotations)

    # --- generate placements ---
    placements = []
    tile_area = []
    for t in range(T):
        tile_area.append(len(rotations[t][0]))
        placements.append(generate_placements(W, L, rotations[t]))

    # --- expand tile instances ---
    tiles = []
    for t in range(T):
        tiles.extend([t] * tile_count[t])

    # --- MRV ordering ---
    tiles.sort(key=lambda t: len(placements[t]))

    total_cells = W * L

    def dfs(k, used):
        if k == len(tiles):
            return True

        # --- area pruning ---
        remaining = sum(tile_area[t] for t in tiles[k:])
        free_cells = total_cells - used.bit_count()
        if remaining > free_cells:
            return False

        # --- connectivity pruning ---
        for comp in connected_components(used, W, L):
            if comp.bit_count() < min(tile_area[t] for t in tiles[k:]):
                return False

        t = tiles[k]

        # --- anchor on first free cell ---
        free_mask = ~used & ((1 << total_cells) - 1)
        anchor = free_mask & -free_mask

        for m in placements[t]:
            if m & used:
                continue
            if not (m & anchor):
                continue
            if dfs(k+1, used | m):
                return True

        return False

    return dfs(0, 0)


def compute(presents: dict[str, list[tuple[int,int]]], wide: int, long: int, indices: list[int]) -> int:

    shapes = presents.values()
    res = feasible(W=wide, L=long, base_shapes=shapes, tile_count=indices)
    # print(all_orientations(shape=presents['5']))
    print(res)
    if res:
        return 1
    return 0

def compute_all(presents: dict[str, list[tuple[int,int]]], boards: list[Board]) -> int:
    return sum(compute(presents=presents, wide=b.wide, long=b.long, indices=b.indices) for b in boards)


@timer_decorator
def solve_1(p: Path):
    presents = {}
    boards = []
    with open(p, 'r', encoding='utf8') as f:
        is_present = True
        last_p_id = 0
        last_p = []
        i = 0
        for l in f:
            if 'x' in l:
                is_present = False
            
            if is_present:
                line = l.strip()
                if ':' in line:
                    last_p_id = line[0]
                elif not line:
                    presents[last_p_id] = last_p
                    last_p = []
                    i = 0
                    continue
                else:
                    for j in range(3):
                        if line[j] == '#':
                            last_p.append((i,j))
                    i += 1
                    
            else:
                le, ri = l.strip().split(':')

                wide, long = [int(i.strip()) for i in le.split('x') if i.strip()]
                indices = [int(i.strip()) for i in ri.split(' ') if i.strip()]

                boards.append(Board(wide=wide, long=long, indices=indices))

    return compute_all(presents=presents, boards=boards)

if __name__ == '__main__':
    # print(solve_1(p=in_f))
    assert solve_1(p=t_f) == 2
    # print(solve_1(p=in_f)) # 607

    print("All passed!")
