# Strategy

## Reduction

For every graph, `min vertex cover = N - max independent set (MIS)`, and
an MIS of `G` is a maximum clique of the complement graph. The solver
therefore searches for a maximum clique in the complement, which lets a
greedy colouring of the complement bound the search: each colour class
is a clique of `G`, so it contributes at most one vertex to any
independent set.

## Algorithm (per graph)

1. Parse the whole batch with `map(int, data.split())`; build adjacency
   as Python `int` bitmasks (duplicate edges collapse naturally).
2. Split into connected components by bitmask flood fill; isolated
   vertices contribute 1 to the MIS. Components are solved separately
   and summed — disjoint unions, isolated vertices and small components
   never enter the exponential search at full size.
3. Per component, optionally relabel vertices by increasing degree.
   This only happens when the degree spread is at least 3 and the
   average degree is at most 14: measured on synthetic batches,
   relabelling dense or near-regular components costs more time
   rebuilding adjacency masks than the search nodes it saves.
4. Lower bound: a minimum-degree greedy independent set, plus two
   static-order greedy passes (degree order and reversed).
5. Core reduction on the complement: iteratively drop vertices with
   fewer complement neighbours than the lower bound — they cannot sit
   in a clique that beats it. Skipped when the minimum complement
   degree already clears the bound.
6. Tomita-style branch and bound: candidates are an `int` bitmask;
   each node greedily colours the complement induced by the candidates
   (bit-parallel colour classes), then branches on vertices from the
   highest colour down, pruning when `current + colour <= best`.
   Colour/vertex pairs are packed into single ints (`colour<<6 | v`)
   to keep the inner loop allocation-light.

Variants measured and rejected on synthetic batches mimicking the
hidden tests (random regular, random `G(n,p)`, circulant, bipartite,
planted-cover, complements of sparse graphs): a direct MIS branch on
the maximum-degree vertex with degree-≤1 reductions and memoisation
(~5x slower on the practice batch), the same with a clique-cover bound
computed per node (bound cost exceeded node savings), degree-ordered
colouring inside every node (halved node count, doubled per-node cost,
net slower), set-based candidate intersection (slower than bitmasks),
and extra randomised greedy lower-bound passes (node savings below
their cost).

## Benchmarks

Grader-style runs on the build VM (shared CPU, Python 3.12; wall time
including interpreter start, best of 5; a do-nothing program takes
~28 ms best-of on the same VM, so net solve time is roughly the figure
minus that):

| batch (64 graphs, N=40 unless noted) | wall |
| --- | --- |
| random regular degree 3 | 133 ms |
| random regular degree 5 | 128 ms |
| random regular degree 7 | 114 ms |
| random regular degree 9 | 89 ms |
| random regular degree 13 | 75 ms |
| G(40, 0.20) | 64 ms |
| G(40, 0.30) | 66 ms |
| G(40, 0.44) | 62 ms |
| G(40, 0.60) | 59 ms |
| G(40, 0.90) | 61 ms |
| planted cover | 54 ms |
| random bipartite | 50 ms |
| practice example (38 regular graphs) | 74 ms |

The heaviest synthetic batch is ~14x under the 1.9 s per-test cap even
on this slow shared VM, before subtracting the null-entry control.
