from collections import Counter
from functools import lru_cache
from itertools import product
import verify

def markings(trees):
    for t in trees:
        g = verify.parse(t)
        seen = set()
        for a, neighbors in enumerate(g):
            for b in neighbors:
                if b <= a:
                    continue
                pair = tuple(sorted((verify.rooted(g,a,b),verify.rooted(g,b,a))))
                if pair not in seen:
                    yield t,(a,b)
                    seen.add(pair)


@lru_cache(None)
def simple_parts(code):
    counts = verify.connected_partitions(code)
    counts[(code,)] = 1
    return counts


def partitions(t, edge):
    g = verify.parse(t)
    n = len(g)
    a,b = edge
    other = [(v,u) for v,row in enumerate(g) for u in row
             if v < u and (v,u) != edge]
    adj = [[] for _ in g]
    for k,(v,u) in enumerate(other):
        adj[v].append((u,1<<k))
        adj[u].append((v,1<<k))
    full = (1<<len(other))-1

    @lru_cache(None)
    def branch(v,mask):

        used = 0
        branches = []
        for u,bit in adj[v]:
            if mask & bit:
                x,code = branch(u,mask ^ bit)
                used |= bit | x
                branches.append(code)
        return used, '(' + ''.join(sorted(branches)) + ')'

    def components(mask, retain):
        if retain:
            xa,ca = branch(a,mask)
            xb,cb = branch(b,mask)
            yield verify.forget_root('('+ca[1:-1]+cb+')')
            mask ^= xa | xb
        while mask:
            i = (mask & -mask).bit_length()-1
            sub,code = branch(other[i][0],mask)
            yield verify.forget_root(code)
            mask ^= sub

    result = Counter()
    for mask in range(full):

        xa,ca = branch(a,mask)
        xb,cb = branch(b,mask)
        if xa | xb != mask:
            continue
        for retain in (False, True):
            if retain:
                key = verify.forget_root('('+ca[1:-1]+cb+')')
            else:
                key = '*'+''.join(sorted((ca,cb)))
            rest = tuple(components(full ^ mask,retain))
            choices = []
            for code in rest:
                parts = simple_parts(code)
                choices.append([(k,v) for k,v in parts.items()
                                if len(code)<2*n or k!=(code,)])
            for sel in product(*choices):
                pieces = [key]
                count = 1
                for sub,mult in sel:
                    pieces.extend(sub)
                    count *= mult
                result[tuple(sorted(pieces))] += count
    branch.cache_clear()
    return result


def compute(solver):
    trees = ['()']
    for _ in range(10):
        trees = verify.grow(trees)
    cols = list(markings(trees))
    assert len(cols) == 1607
    g = [[] for _ in range(11)]
    edges = [(i, i+1) for i in range(8)] + [(8, 9), (8, 10)]
    for v, u in edges:
        g[v].append(u)
        g[u].append(v)
    code = verify.canonical(g)
    assert cols[5:14] == [(code, e) for e in edges[:-1]]
    rows = {}
    for i, (t, edge) in enumerate(cols):
        for pieces, mult in partitions(t, edge).items():
            rows.setdefault(pieces, {})[i] = mult
    assert len(rows) == 3927 and sum(map(len, rows.values())) == 635859
    assert sum(sum(a.values()) for a in rows.values()) == 13518394
    print('3927 rows, 1607 columns, 635859 nonzero entries.', flush=True)
    free, basis = verify.kernel(list(rows.values()), len(cols), solver, "spider")
    indices = [k+1 for k in free]
    assert indices == [1013, 1022, 1369, 1405, 1424, 1437]
    print('Free columns', indices)
    data = {}
    for f, critical, bound in [(1022, [0, 1, -1, 0], 1),
                               (1369, [0, 2, -1, -1], 2),
                               (1437, [90, 65, -81, -74], 130)]:

        raw = basis[indices.index(f)]
        assert all(x % 40 == 0 for x in raw)
        w = [x//40 for x in raw]
        assert w[5:14] == [0, 0] + critical + [0, 0, 0]
        assert w[f-1] == 1 and max(map(abs, w)) == bound
        error = max(abs(sum(a*w[k] for k, a in row.items()))
                    for row in rows.values())
        assert error == 0
        print(f, critical, 'maximum absolute entry', bound, 'maximum residual', error)
        data[str(f)] = w
    return data


if __name__ == '__main__':
    import argparse
    import json
    parser = argparse.ArgumentParser()
    parser.add_argument('--solver', help='path to the compiled reduce executable')
    parser.add_argument('--export', help='new file to receive the three integer vectors')
    args = parser.parse_args()
    data = compute(args.solver)
    assert data == json.loads((verify.CERTS/'spider-certificates.json').read_text())
    if args.export:
        with open(args.export, 'x', encoding='utf-8') as stream:
            json.dump(data, stream)
            stream.write('\n')
