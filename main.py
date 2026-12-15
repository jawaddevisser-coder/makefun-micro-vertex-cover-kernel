"""Minimum vertex cover size for a batch of graphs (N <= 40).

Minimum vertex cover = N - maximum independent set (MIS), and a maximum
independent set of G is a maximum clique of the complement graph.  Each
connected component is solved with a Tomita-style branch and bound on the
complement: candidates are kept as a Python int bitmask, a greedy colouring
of the complement (colour classes are cliques of G, so each class holds at
most one independent vertex) gives the pruning bound, and vertices are
branched on from the highest colour down.  A greedy independent set
(minimum-degree first, plus two static degree orders) seeds the lower
bound, vertices that cannot belong to a clique beating that bound are
peeled off first (core reduction), and components whose degree spread is
wide enough are relabelled by increasing degree so the colouring meets
low-degree vertices first.
"""

from os import listdir

BIT = tuple(1 << i for i in range(64))


def component_mis(adj, comp, n):
    """Size of a maximum independent set of one connected component."""
    vs = []
    x = comp
    while x:
        b = x & -x
        vs.append(b.bit_length() - 1)
        x ^= b
    m = len(vs)
    if m == 1:
        return 1
    degs = [(adj[v] & comp).bit_count() for v in vs]
    relabel = max(degs) - min(degs) >= 3 and sum(degs) <= 14 * m
    if relabel:
        # Relabel by increasing degree (colouring order heuristic).  The
        # relabel only pays for itself when degrees actually spread out
        # and the graph is not so dense that rebuilding adjacency masks
        # costs more than the search nodes it saves.
        order = sorted(range(m), key=degs.__getitem__)
        vs = [vs[i] for i in order]
        degs = [degs[i] for i in order]
    if not relabel and comp == (1 << n) - 1 and vs == list(range(n)):
        oadj = adj[:]
    else:
        idx = [0] * n
        for i, v in enumerate(vs):
            idx[v] = i
        oadj = [0] * m
        for i, v in enumerate(vs):
            mask = 0
            nb = adj[v] & comp
            while nb:
                b = nb & -nb
                mask |= BIT[idx[b.bit_length() - 1]]
                nb ^= b
            oadj[i] = mask
    full = (1 << m) - 1
    cadj = [full ^ oadj[i] ^ BIT[i] for i in range(m)]

    # Lower bound: minimum-degree greedy independent set.
    a = full
    best = 0
    while a:
        mv = -1
        md = 99
        x = a
        while x:
            b = x & -x
            v = b.bit_length() - 1
            d = (oadj[v] & a).bit_count()
            if d < md:
                md = d
                mv = v
            x ^= b
        best += 1
        a &= ~(oadj[mv] | BIT[mv])
    # Two static-order greedy passes (degree order, then reversed).
    for perm in (range(m), range(m - 1, -1, -1)):
        blocked = 0
        c = 0
        for v in perm:
            if not (blocked >> v) & 1:
                c += 1
                blocked |= oadj[v] | BIT[v]
        if c > best:
            best = c
    if best == m:
        return m

    # Core reduction on the complement: a vertex in a clique larger than
    # `best` needs at least `best` complement neighbours still present.
    cand = full
    if m - 1 - max(degs) < best:
        changed = True
        while changed:
            changed = False
            x = cand
            while x:
                b = x & -x
                if (cadj[b.bit_length() - 1] & cand).bit_count() < best:
                    cand &= ~b
                    changed = True
                x ^= b
        if not cand or cand.bit_count() <= best:
            return best

    def expand(csize, cand, best, cadj=cadj):
        # Greedy colouring of the complement induced by `cand`; each
        # colour class is a clique of G.  Order codes pack colour<<6|v.
        order = []
        append = order.append
        p = cand
        color = 0
        while p:
            color += 1
            code = color << 6
            q = p
            while q:
                b = q & -q
                v = b.bit_length() - 1
                append(code | v)
                p &= ~b
                q &= ~b
                q &= ~cadj[v]
        for i in range(len(order) - 1, -1, -1):
            code = order[i]
            if csize + (code >> 6) <= best:
                break
            v = code & 63
            new = cand & cadj[v]
            if new:
                if csize + 1 + new.bit_count() > best:
                    best = expand(csize + 1, new, best)
            elif csize + 1 > best:
                best = csize + 1
            cand &= ~BIT[v]
        return best

    return expand(0, cand, best)


def cover_size(n, adj):
    """Minimum vertex cover size: n minus MIS, summed over components."""
    rest = (1 << n) - 1
    mis = 0
    while rest:
        lsb = rest & -rest
        comp = lsb
        frontier = lsb
        while frontier:
            nb = 0
            x = frontier
            while x:
                b = x & -x
                nb |= adj[b.bit_length() - 1]
                x ^= b
            frontier = nb & rest & ~comp
            comp |= frontier
        rest &= ~comp
        if comp & (comp - 1) == 0:
            mis += 1
        else:
            mis += component_mis(adj, comp, n)
    return n - mis


def main():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as fh:
        data = list(map(int, fh.read().split()))
    out = []
    i = 1
    for _ in range(data[0]):
        n = data[i]
        m = data[i + 1]
        i += 2
        adj = [0] * n
        for _ in range(m):
            u = data[i]
            v = data[i + 1]
            i += 2
            adj[u] |= BIT[v]
            adj[v] |= BIT[u]
        out.append(str(cover_size(n, adj)))
    with open("/output/" + name[:-3] + ".out", "w") as fh:
        fh.write("\n".join(out) + "\n")


main()
