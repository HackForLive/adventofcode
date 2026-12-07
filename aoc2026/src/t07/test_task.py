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


def test_gaussian_elimination_solves_cycle():
    assert get_quantum_point(CYCLE, 'B') == '-4,-12'
    assert get_quantum_point(CYCLE, 'N') == '-2,-6'


def test_input_needs_gaussian_elimination():
    with open(in_f, 'r', encoding='utf8') as f:
        lines = [l.strip() for l in f if l.strip()]

    assert 'X' not in propagate_points(lines)
    assert get_quantum_point(lines, 'X') == '12187,14041'


def test_undetermined_point_raises():
    try:
        get_quantum_point(['N is +1,+1 from M'], 'N')
    except ValueError as e:
        assert 'not determined' in str(e)
    else:
        raise AssertionError('expected ValueError')


def test_contradiction_raises():
    try:
        get_quantum_point(['A is at 1,1', 'A is at 2,2'], 'A')
    except ValueError as e:
        assert 'contradicting' in str(e)
    else:
        raise AssertionError('expected ValueError')


if __name__ == '__main__':
    for name, test in list(globals().items()):
        if name.startswith('test_'):
            test()
            print(f'passed: {name}')
