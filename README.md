# Almost all trees are not algebraically reconstructible

This repository contains the verification programs and certificates for the following paper.

> Raoui, A. A. (2026). Almost all trees are not algebraically reconstructible. *Zenodo*. [https://doi.org/10.5281/zenodo.25218613](https://doi.org/10.5281/zenodo.25218613)

On twelve vertices the 551 tree types satisfy one independent relation in the tree projection of the reconstruction algebra. The relation has 105 nonzero entries. Each such entry identifies a tree whose orbit sum lies outside the algebra.

[Inspect all 551 coordinates](certificates/order-12.csv) · [Computed ranks](results/verification.txt) · [Weighted spider](results/spider-check.txt) · [Finite bounds](results/orders-check.txt)

## Check the first counterexamples

From the repository root, with Python 3.9 or later, run

```sh
python3 verify_all.py certificate
```

This short check reads the integer relation directly. It independently enumerates the 4,766 rooted trees of order twelve as multisets of branches and finds 551 unrooted types. It constructs the 916 split equations of Proposition 3.3, checks all integer residuals and verifies that deleting column 466 leaves independent columns modulo 65,537. It also checks cancellation in every degree class, the two columns of Figure 1 and every row of the CSV.

To reproduce the full edge-partition calculation through order twelve as well, run

```sh
python3 verify_all.py first
```

The full matrix has 1,214 rows. Every row annihilates the relation, including all 739 rows that meet its support. Single-edge deletion and two-edge-star deletion have ranks 488 and 284 respectively. Together they have rank 550.

## Reproduce all finite calculations

```sh
python3 verify_all.py
```

No third-party Python packages, downloads, random input or GPU are required. Use `python` in place of `python3` if that is how your system invokes Python 3. The runner checks the stored certificates and compares the output with the files in [results](results). A successful run ends with **All requested checks passed.** An unsuccessful check returns a nonzero exit status.

For the larger matrices the runner uses a temporary C++17 executable if it finds `g++` or `clang++`. The complete run is considerably slower in pure Python. Use `--python-only` to disable compilation. The smaller `first` and `certificate` checks always use Python alone.

| Command after `python3 verify_all.py` | Computation | Paper |
|---|---|---|
| `certificate` | Independent check of the twelve-vertex relation | Theorem 2.1, Proposition 3.3 |
| `first` | Both constructions through order 12, deletion tests and Figure 1 | Sections 2–3 |
| `trees` | Edge partitions through order 13, splits through order 15, integer bases and numerical bound for the constant | Sections 2–3, Lemma 10.1 |
| `spider` | All 1,607 marked types and 3,927 rows, including the three functionals | Theorem 5.4 |
| `bounds` | Integer coefficient bounds for 16–31 and directed upper bounds for 32–255 | Theorem 11.2 |
| `appendix` | Packing table, sample extensions through order 63 and exact order-ten weights | Theorem A.1 |

The order-ten check works in the cyclotomic ring by division by the 42nd cyclotomic polynomial. The extensions beyond the table illustrate the general construction. The infinite families and asymptotic results are proved in the paper.

## How to read the certificates

* [order-12.csv](certificates/order-12.csv) gives the column, canonical parentheses code, primitive integer coefficient, degree sequence and Figure 1 label. Columns 454 and 466 have coefficients −1 and 1. A zero coefficient means the tree is algebraically reconstructible.
* [certificates.json](certificates/certificates.json) gives the free columns, edge lists and sparse coordinates of the integer kernel bases for orders 12–15. Columns and basis indices start at 1. Vertices start at 0. Missing entries are zero. Each basis vector has value 40 at its own free column and zero at the others. Divide by 40 at order twelve to get the primitive relation.
* [spider-certificates.json](certificates/spider-certificates.json) contains three integer vectors indexed by free column. Each list starts at column 1 in the order of Section 5. The free coordinate of each stored vector is 1.
* [pivots](certificates/pivots) records the minors for the rank lower bounds. Rows are in order of first occurrence during generation, then stably sorted by increasing number of nonzero entries. For the combined deletion test concatenate the edge rows and star rows before sorting. The row and column numbers are one-based. Each line gives the next input row selected, the pivot column and the pivot before normalization. In that row and column order the determinant of the selected minor is the product of these pivots modulo 1,000,003. The header records the prime, rank and determinant. Both elimination implementations check the same files.

A nonzero minor modulo a prime gives a rational rank lower bound. The reverse inequality follows from independent lifted vectors checked over the integers. A small modular rank alone would not certify a rational rank defect.

## Optional comparison with the historical matrix

Download the original [TF12 Matrix Market archive](https://sparse.tamu.edu/MM/JGD_Forest/TF12.tar.gz) from the [SuiteSparse Matrix Collection](https://sparse.tamu.edu/JGD_Forest/TF12). Without extracting it, run

```sh
python3 src/check_archive.py TF12.tar.gz
```

This optional comparison needs only the local archive. It removes the initial zero column, matches the row and column permutations, compares all entries and checks the relation. Figure 1 corresponds to columns 471 and 446 in the original numbering. The external archive is not redistributed here.

## Citation and license

Please cite the paper above and identify the version of the code used for your calculation. [CITATION.cff](CITATION.cff) gives the citation in machine-readable form. The verification code is distributed under the [MIT License](LICENSE).
