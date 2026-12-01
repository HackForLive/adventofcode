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

def all_orientations(shape: list[tuple[int, int]]):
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

def generate_placements(pos: tuple[int, int], shapes: list[list[tuple[int, int]]]) -> list:
    placements = []
    x = pos[0]
    y = pos[1]
    for shape in shapes:
        mask = 0
        for dx,dy in shape:
            bit = (y + dy) * dy  + (x + dx)
            mask |= 1 << bit
        placements.append(mask)
    return placements


def adjust_placements(pos: tuple[int, int], shapes: list[list[tuple[int, int]]]) -> list:
    x = pos[0]
    y = pos[1]
    placements = []
    for shape in shapes:
        placement = []
        for dx,dy in shape:
            placement.append((x+dx, y+dy))
        placements.append(placement)
    return placements


def feasible(W: int, L: int, base_shapes: list[list[tuple[int, int]]], tile_count: list[int]):
    all_rotations = [all_orientations(shape) for shape in base_shapes]

    for i in all_rotations:
        for j in all_rotations:
            for x in range(5):
                for y in range(x,5):
                    ip = generate_placements(pos=(x,y), shapes=i)
                    jp = generate_placements(pos=(x,y), shapes=j)
                    for idx,iip in enumerate(ip):
                        for jdx,jjp in enumerate(jp):
                            if not (iip & jjp): 
                                print(bin(iip))
                                print(bin(jjp))
                                print(ip[idx])
                                print(jp[jdx])

    dd = {}
    dd_o = {}

    dist = {}
    for idi,i in enumerate(base_shapes):
        for idj,j in enumerate(base_shapes):
            for x in range(5):
                for y in range(x,5):
                    for x2 in range(5):
                        for y2 in range(x2,5):
                            iadj = adjust_placements((x,y),all_orientations(i))
                            jadj = adjust_placements((x2,y2),all_orientations(j))
                            for iid,ii in enumerate(iadj):
                                for jjd,jj in enumerate(jadj):
                                    if not set(ii).intersection(jj):
                                        merg = ii + jj
                                        minx = min(x for x,_ in merg)
                                        miny = min(y for _,y in merg)
                                        maxx = max(x for x,_ in merg)
                                        maxy = max(y for _,y in merg)

                                        area = abs(minx-maxx)*abs(maxy-miny)

                                        dd[area] = merg
                                        dd_o[area] = [(idi,ii),(idj,jj)]

    for key in sorted(dd)[:3]:
        print(key, dd[key])
        b = np.zeros((8,8), dtype=int)
        for x,y in dd[key]:
            b[x,y] = 1
        print(b)
        print(dd_o[key][0][0])
        print(dd_o[key][0][1])
        print(dd_o[key][1][0])
        print(dd_o[key][1][1])
    # exit(0)

                            



    # check patterns composed of 1<->3 tiles

    return 0


def compute(presents: dict[str, list[tuple[int,int]]], wide: int, long: int, indices: list[int]) -> int:

    shapes = list(presents.values())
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
    print(solve_1(p=in_f))
    # assert solve_1(p=t_f) == 2
    # print(solve_1(p=in_f)) # 607

    print("All passed!")
