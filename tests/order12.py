from collections import Counter, defaultdict
from functools import lru_cache
import json
import csv
from math import isqrt
from pathlib import Path

if not __debug__:
    raise RuntimeError('Run without -O.')

P = 65537
assert all(P % i for i in range(2, isqrt(P)+1))


def rooted_types(n):

    types = [(1, ())]
    def children(total, first):
        if total == 0:
            yield ()
        for i in range(first, len(types)):
            size, t = types[i]
            if size > total:
                break
            for rest in children(total-size, i):
                yield (t,) + rest
    for k in range(2, n+1):
        layer = list(children(k-1, 0))
        types.extend((k, t) for t in layer)
    return layer


def edges(tree):
    pairs = []
    def visit(v, t):
        for branch in t:
            u = len(pairs)+1
            pairs.append((v,u))
            visit(u,branch)
    visit(0,tree)
    return tuple(pairs)


def adjacency(pairs):
    g = defaultdict(list)
    for a,b in pairs:
        g[a].append(b)
        g[b].append(a)
    return g


def rooted(g,v,parent=-1):
    return '('+''.join(sorted(rooted(g,u,v) for u in g[v] if u!=parent))+')'


def name(pairs):
    g = adjacency(pairs)
    return min(rooted(g,v) for v in g)


@lru_cache(None)
def piece_name(code):

    def parts(t):
        start = 1
        depth = 0
        for i in range(1,len(t)-1):
            depth += 1 if t[i]=='(' else -1
            if depth == 0:
                yield t[start:i+1]
                start = i+1
    def walk(children, back):
        groups = children + ([back] if back else [])
        yield '('+''.join(sorted(groups))+')'
        for i,t in enumerate(children):
            parent = '('+''.join(sorted(groups[:i]+groups[i+1:]))+')'
            yield from walk(list(parts(t)),parent)
    return min(walk(list(parts(code)),None))


def split_column(tree):
    g = adjacency(tree)
    column = Counter()
    for v,adj in g.items():
        if len(adj) < 2:
            continue
        limbs = [rooted(g,u,v) for u in adj]

        def distribute(i, blocks):
            if i == len(limbs):
                if len(blocks) > 1:
                    row = tuple(sorted(piece_name('('+''.join(sorted(b))+')') for b in blocks))
                    column[row] += 1
                return
            for b in blocks:
                b.append(limbs[i])
                distribute(i+1,blocks)
                b.pop()
            if len(blocks) < 3:
                distribute(i+1,blocks+[[limbs[i]]])
        distribute(0,[])
    return column


def main():
    layer = rooted_types(12)
    types = {}
    for tree in layer:
        data = edges(tree)
        types[name(data)] = data
    assert len(layer) == 4766 and len(types) == 551
    codes = sorted(types)
    book = Path(__file__).resolve().parents[1]/'certificates'/'certificates.json'
    cert = json.loads(book.read_text(encoding='utf-8'))['12']
    assert cert['free_columns'] == [466] and len(cert['trees']) == 105
    weights = {}
    degree_sums = Counter()
    for record in cert['trees']:
        j = record['column']
        assert j not in weights and 1 <= j <= 551
        assert name(record['edges']) == codes[j-1]
        a = record['weights']['1']
        assert a and a%40 == 0
        weights[j] = a//40
        degrees = tuple(sorted(len(a) for a in adjacency(record['edges']).values()))
        degree_sums[degrees] += weights[j]
    assert all(x == 0 for x in degree_sums.values())
    assert weights[454] == -1 and weights[466] == 1
    print('4766 rooted trees, 551 unrooted trees, 105 nonzero entries.')
    with (book.parent/'order-12.csv').open(encoding='utf-8', newline='') as f:
        table = list(csv.DictReader(f))
    assert len(table) == 551
    for j,record in enumerate(table,1):
        code = codes[j-1]
        deg = sorted((len(a) for a in adjacency(types[code]).values()), reverse=True)
        assert int(record['column']) == j and record['code'] == code
        assert int(record['coefficient']) == weights.get(j,0)
        assert record['degree_sequence'] == ' '.join(map(str,deg))
        assert record['figure'] == {454:'A',466:'B'}.get(j,'')
    rows = {}
    residual = Counter()
    pivots = {}
    for j,code in enumerate(codes,1):
        column = split_column(types[code])
        a = {}
        for key,x in column.items():
            i = rows.setdefault(key,len(rows))
            residual[i] += x*weights.get(j,0)
            a[i] = x % P
        if j == 466:
            continue

        while a:
            i = max(a)
            if i not in pivots:
                inverse = pow(a[i],-1,P)
                pivots[i] = {r:(x*inverse)%P for r,x in a.items()}
                break
            c = a[i]
            for r,x in pivots[i].items():
                y = (a.get(r,0)-c*x)%P
                if y:
                    a[r] = y
                else:
                    a.pop(r,None)
        else:
            raise AssertionError(f'Dependent column {j}')
    assert len(rows)==916 and len(pivots)==550 and not any(residual.values())
    print('All 916 split residuals vanish over the integers.')
    print('The 550 columns other than 466 are independent modulo 65537.')


if __name__ == '__main__':
    main()
