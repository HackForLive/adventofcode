"""
[A]: When pressed, appends A to the displayed value. 
(If the displayed value was 0, it is replaced with A instead.) 
So, if the screen currently shows 0, pushing [3] once would change the value to 3, 
and pushing it a second time would change the value to 33.

[*A]: When pressed, multiplies the displayed value by A. If the screen currently shows 0, 
pushing [*11] once would leave the value as 0; if the screen currently shows 123, pushing [*11] 
would change the value to 1353.

[/A]: When pressed, divides the displayed value by A, rounded down. 
If the screen currently shows 118, pushing [/7] would change the value to 16; pushing [/7] 
again would change the value to 2.

[A->B]: When pressed, replaces all instances of A in the displayed value with B. 
If the screen currently shows 101, pushing [1->8] would change the value to 808. 
If the screen currently shows 0, pushing [0->8] would change the value to 8.

[oct]: When pressed, replaces the displayed value with the digits of its octal representation. 
If the screen currently shows 123, pushing [oct] would change the value to 173; pushing [oct] 
a second time would change the value to 255.

[bksp]: When pressed, removes the rightmost digit of the displayed value. 
(If the displayed value only had one digit, the value becomes 0 instead.) If the screen currently 
shows 26, pushing [bksp] would change the value to 2; pushing [bksp] a second time would change 
the value to 0, and pushing [bksp] again would leave the value as 0.
"""

from functools import reduce
from itertools import product, chain
from pathlib import Path


from aoc.performance import timer_decorator

curr_dir = Path(__file__).parent
t_f = curr_dir / 'test.txt'
t_f2 = curr_dir / 'test_2.txt'
in_f = curr_dir / 'in.txt'

def execure_action(val: int, action: str) -> int:
    if action == '[bksp]':
        return val // 10
    if action == '[oct]':
        return int(oct(val)[2:])
    if action.startswith('[*'):
        return int(action[2:-1]) * val
    if action.startswith('[/'):
        return val // int(action[2:-1])
    if '->' in action:
        a,b = action[1:-1].split('->', maxsplit=1)
        return int(str(val).replace(a,b))
    else:
        tmp = action[1:-1]
        return int(tmp) if val == 0 else int(str(val) + tmp)


def execure_action_with_limit(val: int, action: str) -> int:
    tmp = execure_action(val=val, action=action)
    if len(str(tmp)) > 4:
        return val
    return tmp


@timer_decorator
def solve_1(p: Path):
    with open(p, 'r', encoding='utf8') as f:
        actions=[l.strip().split(' ') for l in f if l.strip()]
        assert len(actions) == 1
        actions = actions[0]
    combos = chain.from_iterable(product(actions, repeat=n) for n in range(4))
    vals = {reduce(lambda v, a: execure_action(v, a), combo, 0) for combo in combos}
    return sum(vals)


def explore(frontier: set[int], actions: list[str], visited: set[int], depth: int) -> None:
    """Expand one layer: apply every action to every value of the frontier.
    Values already visited are dropped (they were reached with <= steps),
    the rest becomes the next layer. Layer-wise processing guarantees each
    number is first seen at its minimal depth, so pruning never loses reachability."""
    if depth == 0 or not frontier:
        return
    new: set[int] = set()
    for val in frontier:
        for action in actions:
            nxt = execure_action_with_limit(val=val, action=action)
            if nxt not in visited:
                visited.add(nxt)
                new.add(nxt)
    explore(new, actions, visited, depth - 1)


@timer_decorator
def solve_2(p: Path, max_presses: int = 15):
    with open(p, 'r', encoding='utf8') as f:
        actions=[l.strip().split(' ') for l in f if l.strip()]
        assert len(actions) == 1
        actions = actions[0]
    visited: set[int] = {0}
    explore({0}, actions, visited, max_presses)
    return sum(visited)


if __name__ == '__main__':
    cases = [
        (solve_1, t_f, 4268),
        (solve_1, in_f, 15355),
        (solve_2, t_f, 35332647),
        (solve_2, in_f, 43548514)
    ]
    for solver, path, expected in cases:
        got = solver(p=path)
        assert got == expected, f"{solver.__name__}({path.name}): got {got}, expected {expected}"
    print("All passed!")
