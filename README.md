# Ternary gate words

A tiny, dependency-free Python synthesizer for selectively advancing one ternary
register by one or two steps while leaving all the others untouched. A shared
gate can apply any permutation simultaneously to a fixed group of up to three
registers. Groups may overlap. Python 3.9+, MIT.

```pycon
>>> from ternary_gate_words import rotation, evaluate
>>> rows = [(0,1,2), (1,3,4), (2,5,6), (3,5,7), (4,6,8)]
>>> word = rotation(9, rows, 0)
>>> len(word)
6
>>> evaluate(9, rows, word) == ((1,1),) + ((1,0),)*8
True
>>> rotation(3, [(0,1,2)], 2) is None
True

```

Rows and registers are zero-based. A gate `(j, a, b)` applies `x ↦ a*x+b mod 3`
on row j. Signs are ±1; offsets are 0, 1, 2. These six maps give every
permutation of three symbols. The result is an execution-order tuple of gates.
No shortest-word claim is made for an individual result.

## Why six suffice

A nonzero rotation requires a register to belong to at least one row and
not have an identical incidence signature to any other register. Choose a
row containing the target. It has at most two neighbors. Either one toggle
row distinguishes the target from all its neighbors, or there are two
rows, each distinguishing it from just one. In either case the parity of
the chosen toggles is different on the target from each neighbor.

Rotate the first row by half the requested step (modulo 3), flip the chosen
toggle rows, rotate the first row again with the sign adjusted for the
target, and undo the toggles. The two rotations add at the target and
cancel elsewhere. Construction takes linear time in the number of rows.

Six is sharp in the example above: the tests compare the entire radius-two
ball around the identity with the radius-three ball around the requested
effect. The balls are disjoint, and the gate alphabet is closed under
inverses. This rules out every length at most five, including words that
mix reflections and rotations. The tests also check all 16,384 families
of nonempty rows of size at most three on four registers.

```sh
python -m unittest
python -m doctest README.md
```
