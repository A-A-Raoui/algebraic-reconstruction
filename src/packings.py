from collections import Counter
from itertools import product
from math import comb

if not __debug__:
    raise RuntimeError("Run without -O.")

def chunks(vertices, k):
    assert len(vertices) % k == 0
    return [vertices[i:i+k] for i in range(0, len(vertices), k)]


def cross(left, right):
    assert len(left) % 6 == 0 and len(right) >= 2
    if len(right) % 2:
        yield from product(chunks(left, 2), [right[:3]])
        right = right[3:]
    yield from product(chunks(right, 2), chunks(left, 3))


def packing(n):
    if n < 5:
        return []
    if n < 7:
        return [((0,1), (2,3,4))]
    if n < 9:
        return [((0,1), (2,3,4)), ((2,3), (4,5,6)), ((5,6), (0,1,4))]
    if n < 12:
        result = packing(7) + list(cross([0,1,2,3,5,6], list(range(7,n))))
        if n == 11:
            result.append(((4,7), (8,9,10)))
        return result
    if n == 12:
        p = [(2*i,2*i+1) for i in range(5)]
        return [(p[i], p[(i+j)%5]+(9+j,)) for i in range(5) for j in (1,2)]
    if n == 13:
        return [((i,(i+1)%13), tuple((i+j)%13 for j in (2,4,6))) for i in range(13)]
    if n == 14:
        return packing(12) + list(cross(list(range(12)), [12,13]))
    r = n-12
    translated = [(tuple(r-1+x for x in a), tuple(r-1+y for y in b))
                  for a,b in packing(13)]
    return packing(r) + translated + list(cross(list(range(r,n)), list(range(r-1))))


def check(n):
    blocks = packing(n)
    t = len(blocks)
    L = 6*t
    edges = {}
    for h, (left, right) in enumerate(blocks):
        assert len(left) == 2 and len(right) == 3
        assert len(set(left) | set(right)) == 5
        for i,u in enumerate(left):
            for j,v in enumerate(right):
                e = tuple(sorted((u,v)))
                assert 0 <= e[0] < e[1] < n and e not in edges
                edges[e] = (h + i*(L//2) + j*(L//3)) % L
    assert sorted(edges.values()) == list(range(L))
    leave = comb(n,2)-L
    assert leave == [3,6,4,9,3,10,6,9,7,6,0,7][(n-3)%12]
    if (n == 7 or n >= 9) and n != 10:
        assert leave < n-1
        assert t - (comb(n,2)-n+1)//6 == (n-1-leave+5)//6
    return leave


def order_ten():

    edges = {}
    for c in range(7):
        for b in range(3):
            v = (c+b+1)%7
            for u, shift in [(c,0), (7+b,21)]:
                e = tuple(sorted((u,v)))
                assert e not in edges
                edges[e] = (14*b+6*c+shift)%42
    assert sorted(edges.values()) == list(range(42))

    def divide(a, b):
        a = a[:]
        q = [0]*(len(a)-len(b)+1)
        for i in range(len(q)-1, -1, -1):
            q[i] = a[i+len(b)-1]
            for j,x in enumerate(b):
                a[i+j] -= x*q[i]
        assert not any(a)
        return q
    phi = [1]+[0]*20+[1]
    phi = divide(phi, [1,1])
    for k in (3,7):
        phi = divide(phi, [(-1)**i for i in range(k)])
    assert len(phi) == 13
    for v in range(10):
        terms = Counter(a for e,a in edges.items() if v in e)
        divide([terms[i] for i in range(42)], phi)


if __name__ == '__main__':
    print('Uncovered edges, orders 3 to 14:', [check(n) for n in range(3,15)])
    for n in range(15, 64):
        check(n)
    order_ten()
    print('Extensions through order 63 and order-ten weights verified.')
