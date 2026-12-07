import pytest

from task import get_quantum_point, in_f, propagate_points

# N and B can only be found together:
#   N = B + 2   and   2N = A + B   with A = 0   ->   B = -4, N = -2
CYCLE = [
    'A is at 0,0',
    'N is +2,+6 from B',
    'N is between A and B',
]


def test_one_at_a_time_stalls_on_cycle():
    assert set(propagate_points(CYCLE)) == {'A'}


@pytest.mark.parametrize('target, expected', [('B', '-4,-12'), ('N', '-2,-6')])
def test_gaussian_elimination_solves_cycle(target, expected):
    assert get_quantum_point(CYCLE, target) == expected


def test_input_needs_gaussian_elimination():
    with open(in_f, 'r', encoding='utf8') as f:
        lines = [l.strip() for l in f if l.strip()]

    assert 'X' not in propagate_points(lines)
    assert get_quantum_point(lines, 'X') == '12187,14041'


@pytest.mark.parametrize('lines, message', [
    (['N is +1,+1 from M'], 'not determined'),
    (['A is at 1,1', 'A is at 2,2'], 'contradicting'),
])
def test_unsolvable_input_raises(lines, message):
    with pytest.raises(ValueError, match=message):
        get_quantum_point(lines, lines[0].split()[0])
