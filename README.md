# List edge coloring of linear hypergraphs with an additive cube-root error

[Qian Peng](https://orcid.org/0009-0009-2486-2485) and [Peiwei Wu](https://orcid.org/0009-0008-3096-1669)  
Correspondence to [Qian Peng](mailto:qianpeng@student.unimelb.edu.au)

## Main result

Let $H$ be a linear hypergraph on $n$ vertices with every edge of size at least two. Let $G$ be the graph of its two-point edges and put $g=n^{1/3}(\log n)^{1000010}$, with natural logarithms. For all sufficiently large $n$,

$$
\chi'_\ell(H)\le n+\left\lceil\max\left\{0,\,100g-\frac{n-\Delta(G)}{10}\right\}\right\rceil .
$$

Thus $n+\lceil100g\rceil$ colors per list always suffice in this range. The additive term is $O(n^{1/3+\varepsilon})$ for every fixed $\varepsilon>0$. A shorter argument gives the same interpolation with $g=\sqrt n(\log n)^{10}$.

## Exact list coloring

Lists of size $n$ suffice in each of the following cases.

- For sufficiently large $n$, the deficit $n-\Delta(G)$ is at least $1000g$ (strengthening the fixed linear-deficit threshold $\Delta(H) \le (1-\varepsilon)n$ of Kang–Kelly–Kühn–Methuku–Osthus to a sublinear cube-root deficit and recovering the minimum edge size $\ge 3$ case).
- For sufficiently large $n$, every edge has size at most $\sqrt n/2$ and at most $g$ vertices have graph degree greater than $n-1000g$.
- One line of a projective plane of any order $q\ge2$ is replaced by a linear family on its $q+1$ points.
- For sufficiently large $n$, an edge contains at least $n-\sqrt n$ vertices.
- There are $m\le n$ edges, or there are $m>n$ edges with $m-n$ pairs of disjoint edges and no edge used twice.

The proof combines a coloring of the larger edges with tests on frequent colors, a flow at each graph vertex and a matching that leaves few uncolored edges at every vertex. The appendix proves the local matching estimate and the disjoint-choice theorem for pairs with multiplicity at most seven. The general exact bound at full graph degree remains open.

## Files

| File | Contents |
| --- | --- |
| `main.tex` | Self-contained manuscript and appendix |
| `main.pdf` | Compiled manuscript for the release |
| `verify_list_efl.py` | Finite checks using the Python standard library |
| `CITATION.cff` | Citation metadata for the repository and preprint |
| `.zenodo.json` | Preprint deposit metadata |
| `LICENSE` | MIT license for the code |

The manuscript is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Reproducing the finite checks

Run both modes from the repository root.

```sh
OMP_NUM_THREADS=1 python3 -W error -I -B verify_list_efl.py
OMP_NUM_THREADS=1 python3 -O -W error -I -B verify_list_efl.py
```

Both modes should give identical output ending in `PASS`. The program uses exact integer and rational arithmetic, without floating-point operations.

| Check | Count |
| --- | ---: |
| Exponent levels | 29,193 |
| Closed pin sets | 14,891 |
| Pin transitions | 181,842 |
| Transition schedules | 703 |
| Centered correction outcomes | 28 |
| Interval flow cuts compared with direct feasibility | 1,536 |
| Adaptive palette cuts | 815 |
| Matching comparisons | 256 |
| Bipartite jobs with varying row budgets | 1,344 |
| Mixed-rank systems | 30 |
| Negative controls rejected for their designated reasons | 35 |

The examples include two small projective planes, complete graphs, degenerate planes and the affine triple system whose nine spokes have only six common residual choices. The checks also cover constant inequalities, three-row rounding, padding, repeated entries, reserve choices, switches and the shorter deficiency recurrence. The concentration estimates, high-moment bounds and asymptotic existence arguments are analytic.

## Author contributions and use of AI

Qian Peng and Peiwei Wu conceived the research program, shaped the mathematical framework and proof strategy, and take responsibility for the content of the paper. An AI assistant (Antigravity) contributed to proof exploration, verification scripting, and manuscript drafting.
