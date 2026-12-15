# Verification

All checks ran grader-style: `python3 -P -s main.py` as user `nobody`
with `cwd=/`, stdin closed, input as the single file `/input/<id>.in`,
answers read back from `/output/<id>.out` (a byte-identical copy of
`main.py` was used for the run because the build VM's home directory is
not traversable by `nobody`; sha256 of both copies matched).

## Public examples (exact byte match)

- `ex1-brief` — output identical to the kit reference.
- `ex2-edges` — output identical to the kit reference (64 edge cases:
  empty graphs, complete graph on 40 vertices, cycles, Petersen graph,
  duplicated edges, small random graphs).
- `p1-practice` — output identical to the kit reference (38 random
  regular graphs on 40 vertices).

## Brute-force cross-check

469 graphs compared against exhaustive subset enumeration of the
minimum vertex cover, sent through the grader path in batches of 64:

- 400 random graphs, N=1–16, edge probability in
  {0, 0.1, 0.3, 0.5, 0.8, 1.0}, with ~30% of edges duplicated in
  either direction and the edge list shuffled.
- 60 random graphs, N=17–22, edge probability in {0.15, 0.4, 0.7}.
- Structured cases: single vertex, single edge (also listed three
  times), empty graphs (N=5 and N=40), complete graph K6, disjoint
  edges, one edge among 38 isolated vertices, 5-cycle.

All 469 answers matched brute force.

## Timing

See `STRATEGY.md`. Heaviest synthetic batch (64 random 3-regular
graphs on 40 vertices) ran in ~133 ms wall including interpreter start
on the shared build VM, against a 1.9 s cap; the practice example ran
in ~74 ms. Special constructions from the brief (trees, grids, 5-cube,
crown and complete bipartite graphs, complete multipartite 13x3,
Kneser K(8,2), Paley 37, disjoint triangles/5-cycles/cliques, wheel,
Mycielskian, complements of a tree and of a perfect matching,
generalised Petersen GP(20,3)) each solved 64 copies in under 45 ms.
