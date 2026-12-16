import unittest
from itertools import combinations
from ternary_gate_words import evaluate,rotation

EXAMPLE = ((0,1,2),(1,3,4),(2,5,6),(3,5,7),(4,6,8))

def effect(width, rows, word):
    # Independent truth tables: follow all three possible input symbols.
    out = [tuple(range(3)) for _ in range(width)]
    for row,a,b in word:
        for i in rows[row]:
            out[i] = tuple((a*x+b)%3 for x in out[i])
    return tuple(out)

def neighborhood(state, depth):
    reached = {state}
    front = {state}
    actions = [(i,a,b) for i in range(len(EXAMPLE))
               for a in (-1,1) for b in (0,1,2) if (a,b)!=(1,0)]
    for _ in range(depth):
        nxt = set()
        for old in front:
            for i,a,b in actions:
                new = list(old)
                for j in EXAMPLE[i]:
                    new[j] = tuple((a*x+b)%3 for x in old[j])
                nxt.add(tuple(new))
        front = nxt - reached
        reached |= nxt
    return reached

class TestGates(unittest.TestCase):
    def test_all_small_wirings(self):
        n = 4
        possible = tuple(row for k in (1,2,3) for row in combinations(range(n),k))
        for bits in range(1<<len(possible)):
            rows = [r for j,r in enumerate(possible) if bits>>j & 1]
            signatures = [tuple(i for i,r in enumerate(rows) if j in r)
                          for j in range(n)]
            for j,s in enumerate(signatures):
                word = rotation(n,rows,j)
                self.assertEqual(word is not None, bool(s) and signatures.count(s)==1)
                if word is not None:
                    self.assertLessEqual(len(word),6)
                    expected = tuple((1,int(i==j)) for i in range(n))
                    self.assertEqual(evaluate(n,rows,word),expected)
                    self.assertEqual(effect(n,rows,word), tuple(
                        tuple((x+int(i==j))%3 for x in range(3)) for i in range(n)))
    def test_six_is_sharp(self):
        self.assertEqual(len(rotation(9, EXAMPLE,0)),6)
        start = ((0,1,2),)*9
        goal = ((1,2,0),)+start[1:]
        self.assertEqual(effect(9,EXAMPLE,rotation(9,EXAMPLE,0)),goal)
        near = neighborhood(start,2)
        far = neighborhood(goal,3)
        self.assertTrue(near.isdisjoint(far))
    def test_repeated_rows_reverse_and_empty(self):
        rows = [(),(1,2),(2,1),(1,)]
        self.assertIsNone(rotation(3,rows,0))
        self.assertEqual(rotation(3,rows,0,3),())
        self.assertEqual(evaluate(3,rows,rotation(3,rows,2,-1)),((1,0),(1,0),(1,2)))
        self.assertEqual(evaluate(0,[],()),())
    def test_bad_inputs(self):
        for args in [(-1,[],0),(2,[],2),(2,[(0,2)],1),(4,[(0,1,2,3)],2),(1,[],True)]:
            with self.assertRaises(ValueError):
                rotation(*args)
        with self.assertRaises(ValueError):
            evaluate(1,[(0,)],[(0,0,1)])
        with self.assertRaises(ValueError):
            evaluate(1,[(0,)],[(3,1,0)])

if __name__=='__main__':
    unittest.main()
