from math import comb, factorial, expm1, lgamma, log
from decimal import Decimal, localcontext, ROUND_CEILING

if not __debug__:
    raise RuntimeError("Run with assertions enabled.")

def partitions(k, lower=1):
    if not k:
        yield ()
    for j in range(lower, k+1):
        if k == j or k >= 2*j:
            for other in partitions(k-j, j):
                yield (j,) + other


def euler(c):
    d = len(c)-1
    u = [0]*(d+1)
    for j in range(1, d+1):
        for k in range(j, d+1, j):
            u[k] += j*c[j]
    result = [1]
    for k in range(1, d+1):
        value = sum(u[j]*result[k-j] for j in range(1, k+1))
        assert value % k == 0
        result.append(value//k)
    return result


def coefficients(m, d):
    numer = [0]*(d+1)
    denom = factorial(m)
    for parts in partitions(m):
        order = previous = repetition = 0
        centralizer = 1
        cycles = [0]*(d+1)
        for j in parts:
            repetition = repetition+1 if j == previous else 1
            centralizer *= j*repetition
            previous = j
            if j <= d:
                cycles[j] += order + (j-1)//2
            if j % 2 == 0 and j//2 <= d:
                cycles[j//2] += 1
            order += j
        assert denom % centralizer == 0
        size = denom//centralizer
        h = [1]+[0]*d
        for j in range(1,d+1):
            for _ in range(cycles[j]):
                for k in range(d,j-1,-1):
                    h[k] += h[k-j]
        for i, a in enumerate(h):
            numer[i] += size*a
    return [(a+denom-1)//denom for a in numer]


def small(n):
    d = 4*n-35
    upper = euler(coefficients(n-1, d))[d]
    total = comb(comb(n, 2), d)
    a = 1000*factorial(n)*upper
    assert a < 950*total
    return (a+total-1)//total


def grid(n):
    scale = 10**6
    edges = comb(n, 2)
    b = int(scale*expm1((lgamma(n+1)+log(4))/edges))+1
    assert 0 < b < scale
    c = 4*factorial(n)
    target = c*scale**edges
    assert (scale+b)**edges >= target > (scale+b-1)**edges
    return b, scale


def upper_value(n):
    b, scale = grid(n)
    m = n-1
    with localcontext() as ctx:
        ctx.prec = 28
        ctx.rounding = ROUND_CEILING


        q = [None] + [Decimal(scale**j + b**j) / Decimal(scale**j)
                      for j in range(1, m+1)]
        p = [Decimal(1)] + [Decimal(0)]*m
        for j in range(1, m+1):
            factor = q[j//2] if j % 2 == 0 else Decimal(1)
            for _ in range((j-1)//2):
                factor *= q[j]
            weights = []
            for k in range(m-j+1):
                weights.append(factor / j)
                factor *= q[j]
            for k in range(m, j-1, -1):
                coef = Decimal(1)
                for i in range(1, k//j + 1):
                    coef = coef * weights[k-i*j] / i
                    p[k] += p[k-i*j] * coef


        value = (p[m]-1)*scale/(scale-b)
        assert value < Decimal('1.34'), (n, value)
        return value


if __name__ == '__main__':
    print('Orders 16 to 31, upper ratios in thousandths, rounded up')
    print([small(n) for n in range(16, 32)], flush=True)
    for start, end, ceiling in [(32, 39, '1.326'), (40, 63, '1.019'),
                                (64, 127, '0.617'), (128, 255, '0.309')]:
        value, n = max((upper_value(n), n) for n in range(start, end+1))
        assert value < Decimal(ceiling)
        print(f'Orders {start} to {end}, largest upper bound {value} at {n}', flush=True)
