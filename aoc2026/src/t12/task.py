# Once you have your fully-expanded map, you need to find the fewest steps required to get from any position 
# in the leftmost column (the front door) to any position in the rightmost column (the receiving department).
# In the above example, this would take 19472200 steps.

# Start with a recursive deployment of room T, perform a total of eight recursive expansions, 
# and then deploy every room on your resulting map in mundane mode. Then, what is the fewest steps 
# required to get from any empty space in the leftmost column to any empty space in the rightmost column?


from functools import reduce
from pathlib import Path
from aoc.performance import timer_decorator

import numpy as np

curr_dir = Path(__file__).parent
t_f = curr_dir / 'test.txt'
in_f = curr_dir / 'in.txt'

@timer_decorator
def solve_1(p: Path, number: int):
    with open(p, 'r', encoding='utf8') as f:

        is_recursive = False
        room_name = ''
        recursive = []
        mundane = []

        rooms = {}
        for l in f:
            line = l.strip()
            if line.startswith('Room'):
                mundane = []
                recursive = []

                room_name = line.split('"')[1].strip()
                is_recursive = True
                continue
            elif line and is_recursive:
                recursive.append([l for l in line])
            elif line and not is_recursive:
                mundane.append([l for l in line])
            else:
                if recursive and is_recursive:
                    is_recursive = False
                elif mundane and room_name not in rooms:
                    recursive_matrix = np.asmatrix(np.array(recursive))
                    mundane_matrix = np.asmatrix(np.array(mundane))
                    rooms[room_name] = [recursive_matrix, mundane_matrix]


        for name,rooms in rooms.items():
            print(name)
            print(rooms[0])
            print(rooms[1])

        return 0

if __name__ == '__main__':
    cases = [
        (solve_1, t_f, {'number': 2026}, 19472200),
        (solve_1, in_f, {'number': 2026}, 0),
    ]
    for solver, path, kwargs, expected in cases:
        got = solver(p=path, **kwargs)
        assert got == expected, f"{solver.__name__}({path.name}): got {got}, expected {expected}"
    print("All passed!")
