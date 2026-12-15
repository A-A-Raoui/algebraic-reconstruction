from collections import Counter
from functools import lru_cache
from math import isqrt
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CERTS = ROOT / 'certificates'


def check_minor(name, trace):
    if not name:
        return
    det = 1
    for _, _, value in trace:
        det = det * value % P
    assert det != 0
    assert len(set(i for i, j, a in trace)) == len(trace)
    assert len(set(j for i, j, a in trace)) == len(trace)
    path = CERTS / 'pivots' / (name+'.txt')
    lines = [f'prime {P} rank {len(trace)} determinant {det}',
             'row column pivot']
    lines.extend(f'{i} {j} {a}' for i,j,a in trace)
    content = chr(10).join(lines)+chr(10)
    assert path.read_text(encoding='ascii') == content, name


if not __debug__:
    raise RuntimeError("Please run with assertions enabled.")

P = 1000003
assert all(P % a for a in range(2, isqrt(P) + 1))


def parse(code):
    graph, stack = [], []
    for ch in code:
        if ch == '(':
            v = len(graph)
            graph.append([])
            if stack:
                graph[v].append(stack[-1])
                graph[stack[-1]].append(v)
            else:
                assert v == 0
            stack.append(v)
        else:
            assert ch == ')'
            stack.pop()
    assert not stack
    return graph


def rooted(graph, v, parent=None):
    children = sorted(rooted(graph, u, v) for u in graph[v] if u != parent)
    return '(' + ''.join(children) + ')'


def canonical(graph):
    return min(rooted(graph, v) for v in range(len(graph)))


@lru_cache(None)
def forget_root(code):
    return canonical(parse(code))


def grow(trees):
    larger = set()
    for code in trees:
        g = parse(code)
        n = len(g)
        for v in range(n):
            g[v].append(n)
            larger.add(canonical(g + [[v]]))
            g[v].pop()
    return sorted(larger)


def groups(items, k):
    if k == 0:
        if not items:
            yield ()
    elif len(items) >= k:
        a = items[-1]
        for blocks in groups(items[:-1], k-1):
            yield blocks + ((a,),)
        for blocks in groups(items[:-1], k):
            for j in range(k):
                yield blocks[:j] + (blocks[j] + (a,),) + blocks[j+1:]


def rows_of(trees, deletion=False):
    rows = {}
    for i, code in enumerate(trees):
        g = parse(code)
        for v, neighbors in enumerate(g):
            if deletion:
                for u in neighbors:
                    if u < v:
                        key = tuple(sorted((forget_root(rooted(g, u, v)),
                                            forget_root(rooted(g, v, u)))))
                        rows.setdefault(key, Counter())[i] += 1
            else:
                branches = tuple(rooted(g, u, v) for u in neighbors)
                for k in (2, 3):
                    for blocks in groups(branches, k):
                        key = tuple(sorted(forget_root('(' + ''.join(b) + ')')
                                           for b in blocks))
                        rows.setdefault(key, Counter())[i] += 1
    return list(rows.values())


def star_rows(trees):
    from itertools import combinations
    rows = {}
    for i, code in enumerate(trees):
        g = parse(code)
        for v, neighbors in enumerate(g):
            for a,b in combinations(neighbors,2):
                sub = '(' + ''.join(rooted(g,u,v) for u in neighbors if u not in (a,b)) + ')'
                key = tuple(sorted(forget_root(c) for c in (sub,rooted(g,a,v),rooted(g,b,v))))
                rows.setdefault(key, Counter())[i] += 1
    return list(rows.values())


def echelon(rows, name=None):
    pivots = {}
    trace = []
    for index, row in enumerate(sorted(rows, key=len), 1):
        a = dict(row)
        while a:
            j = min(a)
            factor = a[j]
            if j not in pivots:
                trace.append((index, j+1, factor))
                inv = pow(factor, -1, P)
                pivots[j] = {k: v * inv % P for k, v in a.items()}
                break
            for k, b in pivots[j].items():
                new = (a.get(k, 0) - factor * b) % P
                if new:
                    a[k] = new
                else:
                    a.pop(k, None)
    check_minor(name, trace)
    return pivots


def kernel(rows, size, solver, name=None):
    if solver:
        from subprocess import run
        lines = [f'{size} {len(rows)}']
        for a in sorted(rows, key=len):
            lines.append(str(len(a))+' '+' '.join(f'{j} {x}' for j,x in a.items()))
        result = run([solver], input=chr(10).join(lines)+chr(10), text=True,
                     check=True, stdout=-1)
        trace, answers = [], []
        for line in result.stdout.splitlines():
            if line.startswith('p '):
                trace.append(tuple(map(int, line.split()[1:])))
            else:
                answers.append(list(map(int, line.split())))
        check_minor(name, trace)
        free = [row[0] for row in answers]
        basis = [row[1:] for row in answers]
        assert sorted(free+[j-1 for _,j,_ in trace]) == list(range(size))
    else:
        pivots = echelon(rows, name)
        free = sorted(set(range(size)) - pivots.keys())
        basis = []
        for i in free:
            x = [0] * size
            x[i] = 40
            for j in sorted(pivots, reverse=True):
                val = -sum(x[k] * a for k, a in pivots[j].items()) % P
                x[j] = val if val <= P//2 else val-P
            basis.append(x)
    assert free == sorted(set(free)) and all(0 <= j < size for j in free)
    for i, x in zip(free, basis):
        assert len(x) == size and max(map(abs,x)) <= P//2
        assert [x[k] for k in free] == [40*int(k == i) for k in free]
        assert all(sum(x[k]*a for k,a in row.items()) == 0 for row in rows)
    return free, basis


def connected_partitions(code):
    g = parse(code)
    edges = [(v, u) for v, adj in enumerate(g) for u in adj if v < u]
    incident = [0] * len(g)
    for i, (a, b) in enumerate(edges):
        incident[a] |= 1 << i
        incident[b] |= 1 << i

    def piece(v, mask, parent_bit=0):
        branches = []
        bits = mask & incident[v] & ~parent_bit
        while bits:
            bit = bits & -bits
            bits ^= bit
            a, b = edges[bit.bit_length()-1]
            branches.append(piece(a+b-v, mask, bit))
        return '(' + ''.join(sorted(branches)) + ')'

    @lru_cache(None)
    def visit(mask):
        if mask == 0:
            return {(): 1}
        first = mask & -mask
        start = edges[first.bit_length()-1][0]
        rest = mask ^ first
        part = rest
        counts = Counter()
        while True:
            sub = part | first
            tree = piece(start, sub)
            if len(tree) == 2 * (bin(sub).count('1') + 1):
                key = forget_root(tree)
                for others, mult in visit(mask ^ sub).items():
                    counts[tuple(sorted(others + (key,)))] += mult
            if not part:
                break
            part = (part-1) & rest
        return counts

    answer = visit((1 << len(edges)) - 1)
    visit.cache_clear()
    assert answer.pop((code,)) == 1
    return answer


def check_all_partitions(trees, n, solver, free, basis):
    rows = {}
    for j, code in enumerate(trees):
        for key, value in connected_partitions(code).items():
            rows.setdefault(key, {})[j] = value
    expected = [1, 2, 5, 10, 23, 48, 107, 235, 533, 1214, 2833]
    assert len(rows) == expected[n - 3]
    nonpivots, lifts = kernel(list(rows.values()), len(trees), solver, f"partitions-{n}")
    assert (nonpivots, lifts) == (free, basis)
    print('All partitions:', n, 'vertices,', len(rows), 'rows, rank',
          len(trees)-len(nonpivots), flush=True)
    if n == 12:
        assert sum(map(len, rows.values())) == 116476
        assert sum(sum(row.values()) for row in rows.values()) == 4010880
        primitive = [x // 40 for x in lifts[0]]
        assert all(40 * v == x for v, x in zip(primitive, lifts[0]))
        assert primitive[465] == 1
        assert all(sum(primitive[j]*v for j, v in row.items()) == 0
                   for row in rows.values())
        active = sum(any(primitive[j] for j in row) for row in rows.values())
        assert active == 739
        print('All 1214 rows checked over the integers, including 739 meeting the support.')


def numerical_bounds():
    from fractions import Fraction as Q

    def log_ratio(t):

        assert 0 < t < 1
        lo = 2*sum(t**j/j for j in range(1, 21, 2))
        return lo, lo + 2*t**21/(21*(1-t*t))

    x, c = Q('.337'), Q('1.18')


    y=Q(1,8)
    assert c*y < Q(1,2) and c*y-(c*y)**2 > y
    log8lo, log8hi = (3*z for z in log_ratio(Q(1,3)))
    assert 1+y/2 > log8hi/2

    lo,hi = log_ratio((1-x)/(1+x))
    upper = 1-lo+c*(log_ratio(x/(2-x))[1]-x)
    assert upper < 0
    assert 1/x-1+c*(hi-1) < Q('2.071') < log8lo
    print("The inequality p > 1/8 is verified.")


def records(trees, basis):
    for j, code in enumerate(trees):
        weights = {str(k+1): row[j] for k,row in enumerate(basis) if row[j]}
        if weights:
            g = parse(code)
            edges = [[a,b] for a, adj in enumerate(g) for b in adj if a < b]
            yield {'column': j+1, 'edges': edges, 'weights': weights}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--full', action='store_true', help='check all partitions at order 13')
    parser.add_argument('--through', type=int, choices=(12,13,14,15), default=13)
    parser.add_argument('--solver', help='path to the compiled reduce executable')
    parser.add_argument('--export', metavar='NEW_FILE', help='save edge lists and weights')
    args = parser.parse_args()
    numerical_bounds()
    data = {}
    trees = ['()']
    checks = {12:(1,105,120), 13:(6,511,540), 14:(26,1907,5700), 15:(87,5814,39760)}
    print('n   types   split_rows   rank   nullity   exceptions   max_abs')
    for n in range(2, args.through+1):
        trees = grow(trees)
        if n < 3:
            continue
        rows = rows_of(trees)
        free, basis = kernel(rows, len(trees), args.solver, f"splits-{n}")
        count = sum(any(column) for column in zip(*basis))
        largest = max((abs(a) for x in basis for a in x), default=0)
        print(n,len(trees),len(rows),len(trees)-len(basis),len(basis),count,largest,flush=True)
        assert (len(basis),count,largest) == checks.get(n,(0,0,0))
        if n <= 12 or (n == 13 and args.full):
            check_all_partitions(trees, n, args.solver, free, basis)
        if n < 12:
            continue
        if n == 12:
            assert free == [465]
            w = basis[0]
            assert all(x % 40 == 0 for x in w)
            assert Counter(x//40 for x in w if x) == {-2:16,-1:38,1:33,2:17,3:1}
            graph = [[] for i in range(12)]
            for a,b in [(i,i+1) for i in range(9)]+[(1,10),(4,11)]:
                graph[a].append(b)
                graph[b].append(a)
            assert trees.index(canonical(graph)) == 9 and w[9] == -80


            for col, sizes, weight in [(454,(1,1,2,2),-1), (466,(1,2,1,2),1)]:
                g = [[1,2,3],[0,4,5],[0],[0],[1],[1]]
                for v, size in enumerate(sizes,2):
                    for _ in range(size):
                        g[v].append(len(g))
                        g.append([v])
                assert canonical(g) == trees[col-1] and w[col-1] == weight*40
            def depth(g, v, parent=-1):
                return max([0]+[1+depth(g,u,v) for u in g[v] if u != parent])
            def diameter(code):
                g = parse(code)
                return max(depth(g,v) for v in range(len(g)))
            short = [(i+1,diameter(t)) for i,t in enumerate(trees) if w[i]]
            assert [(i,d) for i,d in short if d <= 5] == [(454,5),(466,5)]
            print('Diameter five exceptions, columns 454 and 466, weights -1 and 1.')
            deletion = rows_of(trees, True)
            assert len(deletion) == len(echelon(deletion, "edge")) == 488
            assert all(sum(w[j]*a for j,a in row.items()) == 0 for row in deletion)
            extra = star_rows(trees)
            assert len(extra) == len(echelon(extra, "star")) == 284
            assert all(sum(w[j]*a for j,a in row.items()) == 0 for row in extra)
            assert len(echelon(deletion+extra, "combined")) == 550
            print('Deletion ranks 488, 284 and 550 combined. The relation cancels on every row.')
        data[str(n)] = {'free_columns':[j+1 for j in free], 'trees':list(records(trees,basis))}
    expected = json.loads((CERTS/'certificates.json').read_text())
    assert data == {str(k): expected[str(k)] for k in range(12, args.through+1)}
    if args.export:
        with open(args.export,'x',encoding='utf-8') as out:
            json.dump(data,out,separators=(',',':'))
            out.write('\n')


if __name__ == '__main__':
    main()
