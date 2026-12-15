import argparse
from collections import Counter
import tarfile
import verify


def archived_rows(filename):
    with tarfile.open(filename, 'r:gz') as archive:
        data = archive.extractfile('TF12/TF12.mtx')
        lines = (line for line in data if not line.startswith(b'%'))
        assert tuple(map(int, next(lines).split())) == (488, 552, 4231)
        rows = [{} for _ in range(488)]
        for line in lines:
            i, j, x = map(int, line.split())
            assert 1 <= i <= 488 and 2 <= j <= 552 and x > 0
            assert j-2 not in rows[i-1]
            rows[i-1][j-2] = x
        assert sum(map(len, rows)) == 4231
    return rows


def transpose(rows):
    cols = [{} for _ in range(551)]
    for i, row in enumerate(rows):
        for j, value in row.items():
            cols[j][i] = value
    return cols


def refine(left, right, left_colors, right_colors):
    def signatures(rows, colors):
        return [tuple(sorted((colors[j], x) for j, x in row.items())) for row in rows]
    a = signatures(left, left_colors)
    b = signatures(right, right_colors)
    assert Counter(a) == Counter(b)
    labels = {s: i for i, s in enumerate(sorted(set(a)))}
    return [labels[s] for s in a], [labels[s] for s in b]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('archive')
    args = parser.parse_args()
    trees = ['()']
    for n in range(2, 13):
        trees = verify.grow(trees)
    a = archived_rows(args.archive)
    b = verify.rows_of(trees, deletion=True)
    at, bt = transpose(a), transpose(b)
    ca = cb = [0]*551
    for _ in range(2):
        ra, rb = refine(a, b, ca, cb)
        ca, cb = refine(at, bt, ra, rb)
    assert len(set(ra)) == 488 and len(set(ca)) == 551
    row_map = [rb.index(i) for i in ra]
    col_map = [cb.index(i) for i in ca]
    for i, row in enumerate(a):
        assert {col_map[j]: x for j, x in row.items()} == b[row_map[i]]
    assert len(verify.echelon(a)) == 488
    free, basis = verify.kernel(verify.rows_of(trees), 551, None)
    assert free == [465]
    w = [basis[0][j] for j in col_map]
    assert all(sum(w[j]*x for j, x in row.items()) == 0 for row in a)
    assert [col_map.index(i-1)+2 for i in (10,454,466)] == [414,471,446]
    print('All entries match after removing the first zero column and reordering.')
    print('Rank 488. The relation cancels on every row. Figure 1 gives archive columns 471 and 446.')


if __name__ == '__main__':
    main()
