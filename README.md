# Minimum Vertex Cover: Fast Exact Graph Kernel

[![make.fun](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/jawaddevisser-coder/makefun-micro-vertex-cover-kernel/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/jawaddevisser-coder/makefun-micro-vertex-cover-kernel/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard)

Exact minimum vertex cover sizes for a batch of up to 64 graphs of up to
40 vertices, in pure Python 3.13 (standard library only), built for the
[make.fun bounty](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd).

`main.py` reads the batch from the single file in `/input` (`<id>.in`:
`T`, then per graph `N M` and `M` edge lines; duplicate edges allowed)
and writes one integer per graph — the size of a minimum vertex cover —
to `/output/<id>.out`.

## How it works

Minimum vertex cover = `N` − maximum independent set, and a maximum
independent set of `G` is a maximum clique of the complement graph.
Each connected component is solved with a Tomita-style branch and bound
on the complement: candidates are a Python `int` bitmask, a greedy
colouring of the complement (colour classes are cliques of `G`, so each
holds at most one independent vertex) gives the pruning bound, and
branching goes from the highest colour down. A greedy independent set
(minimum-degree first, plus two static degree orders) seeds the lower
bound, a core reduction peels vertices that cannot beat it, and
components with a wide degree spread are relabelled by increasing
degree when that pays for itself. See `STRATEGY.md` for details and
benchmarks, and `CHECK.md` for verification.
