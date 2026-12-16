"""Selective rotations on ternary registers with shared, rank-three wiring.

A gate is (row_index, sign, offset): x -> sign*x + offset (mod 3) on
every register wired to that row. Words use execution order.
"""

def _validate(width, rows):
    if type(width) is not int or width < 0:
        raise ValueError('width must be a non-negative integer')
    data = tuple(frozenset(row) for row in rows)
    for row in data:
        if len(row) > 3 or any(type(i) is not int or not 0 <= i < width for i in row):
            raise ValueError('rows must have at most three valid register indices')
    return data

def evaluate(width, rows, word):
    """Return (sign, offset) for each register; this tests every input at once."""
    rows = _validate(width, rows)
    state = [(1, 0)] * width
    for row, sign, offset in word:
        if type(row) is not int or not 0 <= row < len(rows):
            raise ValueError('invalid row')
        if (type(sign) is not int or sign not in (-1, 1)
                or type(offset) is not int or not 0 <= offset < 3):
            raise ValueError('invalid ternary affine map')
        for i in rows[row]:
            a,b = state[i]
            state[i] = (sign*a, (sign*b+offset) % 3)
    return tuple(state)

def rotation(width, rows, target, amount=1):
    """Return a rotation word of length at most six or None if impossible.

    All other registers must be unchanged. Returned words are not promised
    shortest. The zero rotation is always the empty word.
    """
    rows = _validate(width, rows)
    if type(target) is not int or not 0 <= target < width:
        raise ValueError('invalid target')
    if type(amount) is not int:
        raise ValueError('amount must be an integer')
    step = amount % 3
    if not step:
        return ()
    root = next((j for j,r in enumerate(rows) if target in r),None)
    if root is None:
        return None
    neighbors = rows[root] - {target}
    if not neighbors:
        return ((root,1,step),)
    cuts = {}
    for j,row in enumerate(rows):
        profile = frozenset(i for i in neighbors if (target in row) != (i in row))
        if profile:
            cuts.setdefault(profile, j)
    if frozenset().union(*cuts) != neighbors:
        return None
    if neighbors in cuts:
        toggles = (cuts[neighbors],)
    else:
        toggles = tuple(cuts.values())
    assert 1 <= len(toggles) <= 2
    flips = tuple((j,-1,0) for j in toggles)
    parity = sum(target in rows[j] for j in toggles) % 2
    half = (-step) % 3
    middle = (-half) % 3 if parity else half
    return ((root,1,half),) + flips + ((root,1,middle),) + flips[::-1]
