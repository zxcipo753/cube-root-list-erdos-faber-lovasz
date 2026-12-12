"""Finite checks for the list coloring argument. Python 3.9+, exact arithmetic."""
import ast
from fractions import Fraction as Q
from itertools import combinations, product


class Invalid(Exception):
    pass


def check(condition, reason):
    if not condition:
        raise Invalid(reason)


rejected = []


def reject(reason, fn, *args):
    try:
        fn(*args)
    except Invalid as error:
        check(error.args == (reason,), "wrong rejection reason")
        check(reason not in rejected, "duplicate control")
        rejected.append(reason)
        return
    raise Invalid("mutant survived " + reason)


def syntax():
    with open(__file__, encoding="utf-8") as src:
        tree = ast.parse(src.read())
    bad = [0, 0, 0, 0]
    for node in ast.walk(tree):
        bad[0] += isinstance(node, ast.Assert)
        bad[1] += isinstance(node, ast.Constant) and isinstance(node.value, (float, complex))
        bad[2] += isinstance(node, ast.Div)
        if isinstance(node, ast.Import):
            bad[3] += any(x.name != "ast" for x in node.names)
        if isinstance(node, ast.ImportFrom):
            bad[3] += node.level != 0 or node.module not in ("fractions", "itertools")
        if isinstance(node, ast.Call):
            name = getattr(node.func, "id", getattr(node.func, "attr", ""))
            bad[3] += name in ("eval", "exec", "__import__", "compile", "system", "popen")
    check(not any(bad), "AST")
    print("AST", *bad)


def powers(a, b, cutoff):
    # Rank r ~ sqrt(n), relative gap n^-a, target overhead n^b.
    check(1 - a >= Q(5, 6), "neighborhood saving")
    check(Q(1, 2) + a < 1 - a, "upper bucket too large")
    check(1 - a + Q(1, 2) <= 1 + b, "terminal incidence cost")
    check(1 - a >= Q(1, 2), "per-name prediction")
    check(b >= Q(1, 3), "graph surplus")
    check(b < Q(1, 2), "square root target")
    check(cutoff > Q(1, 2), "huge count")
    check(2 - 2 * cutoff <= b, "huge count exceeds budget")


def degree_budget(slack, transfer):
    check(Q(55, 100) < slack, "slot buffer")
    check(slack + 6 * transfer <= Q(86, 100), "endpoint overspend")
    check(slack * Q(9, 10) > Q(61, 100), "large cut threshold")


def constants():
    a, b = Q(1, 6), Q(1, 3)
    powers(a, b, Q(5, 6))
    reject("neighborhood saving", powers, Q(1, 5), b, Q(5, 6))
    reject("terminal incidence cost", powers, Q(1, 7), b, Q(5, 6))
    reject("square root target", powers, a, Q(1, 2), Q(5, 6))
    reject("huge count exceeds budget", powers, a, b, Q(3, 4))
    check(Q(2, 5) - b == Q(1, 15), "absorbing logarithms")
    # M fixed first. K0 = 2^(120 M) dominates exp(40 M) since e < 3.
    rho = Q(1, 10**10)
    p = rho * Q(1, 100)
    big_m = 10**60
    check(Q(800, big_m) < rho * p**3 * Q(1, 32), "sparse order")
    check(rho * big_m >= 400 and big_m * p >= 8, "band separation")
    check(2**60 > 3**20 * 400000, "symbolic B and c")
    check(10**84 < 2**300 and 120 * big_m > 300, "prediction constants")
    check(2 * Q(1, 32) * (1 - rho)**(-1) * 3 < Q(1, 2), "blocker union")
    check(min(Q(1, 16 * 8 * 32 * 2), Q(1, 8 * 2 * 32**2 * 2))
          > Q(1, 10**6) > 8 * rho, "color savings")
    check(2 * rho * Q(1, 10) + rho**2 < Q(1, 100), "main interval")
    check(Q(1, 2) * (1 - Q(1, 10**5))**(-1) + Q(2, 10**5)
          < Q(51, 100), "small job load")
    check(Q(51, 100) + Q(1, 100) < Q(55, 100), "layer margin")
    check(Q(55, 100) * Q(999, 1000) >= Q(54, 100), "survival floor")
    check(Q(44, 100)**(-2) < 6 and 6 * Q(102, 100) < 7, "multiplicity")
    degree_budget(Q(4, 5), Q(1, 100))
    reject("slot buffer", degree_budget, Q(1, 2), Q(1, 100))
    reject("endpoint overspend", degree_budget, Q(4, 5), Q(1, 50))
    reject("large cut threshold", degree_budget, Q(3, 5), Q(1, 100))
    small = Q(1, 10**18)
    delta, xi, error = Q(1, 10**60), Q(1, 10**40), Q(1, 10**12)
    check(10000 * delta < xi < small**2, "error hierarchy")
    check(2000 * delta + 6 * small < error, "tail transfer")
    check(10 * small + error < Q(1, 10**8) * (1 - error), "medium cut")
    check(Q(49, 1000) * Q(44, 100) - Q(12, 1000) > Q(9, 1000),
          "bad-row discrepancy")
    check(Q(9, 1000)**2 > error and 1000 * Q(1, 10**8) < Q(1, 1000),
          "bad-row mass")
    check(1 - small - 2 * error - 6 * (Q(1, 1000) + Q(1, 10**8)) > Q(99, 100),
          "outside mass")
    check(Q(99, 10**6) > 2 * error + 10 * small, "cut improvement")
    check(1 - Q(86, 100) > Q(1, 10) and 100 > 16, "rounded slack")
    check(100 - 1000 * Q(1, 10) == 0, "exact range")
    print("Rank, concentration, flow and interpolation budgets passed")


def early_exponents(radius, moment):
    check(moment >= radius, "locality")
    check(moment + 2 * radius <= 1, "inverse iteration")
    check(Q(1, 2) + radius - moment * Q(1, 2) >= Q(2, 3), "filter accuracy")
    check(1 - moment >= Q(2, 3), "quadratic error")


def reserve_exponents(alpha):
    check(2 * alpha < 1, "reserve density")
    check(4 * alpha - 1 >= Q(1, 3), "witness moment")
    check(3 * alpha - 1 >= 0, "heavy threshold")
    check(3 * alpha - (1 - alpha) == 4 * alpha - 1, "resource balance")
    check(Q(1, 3) + 3 * alpha - 1 <= 4 * alpha - 1, "resource fluctuation")


def fbound(t, level):
    if level == 2 * t + 1:
        return 3 * t + 2
    return (3 * level) // 2


def check_pin_budget(t, level, f):
    s, ell = 2 * t + 1, 3 * t + 3
    check(s * f <= (ell - 1) * level, "terminal pin exponent")
    if level >= 2:
        check(4 * (f - 1) <= 9 * (level - 1), "early pin exponent")


def engine_powers():
    third = Q(1, 3)
    early_exponents(third, third)
    reject("locality", early_exponents, third, Q(1, 4))
    reject("inverse iteration", early_exponents, Q(2, 5), Q(2, 5))
    reject("filter accuracy", early_exponents, Q(1, 4), Q(1, 4))
    reject("reserve density", reserve_exponents, Q(1, 2))
    reject("witness moment", reserve_exponents, Q(3, 10))
    reject("terminal pin exponent", check_pin_budget, 3, 7, 12)
    # p = D^-y. Each exponent compared here is affine on the two intervals.
    for y in (Q(0), third):
        m = third - y
        lam = y - 1
        check(m + 2 * m + lam <= 0 and m + lam * Q(1, 2) < 0, "early hypothesis")
        check(-y + (m + lam) * Q(1, 2) - m <= -2 * third, "filter term")
        check(-y + m + lam <= -2 * third, "bias term")
        check(-y + lam * Q(3, 4) <= -2 * third, "row term")
    levels = 0
    for t in list(range(1, 129)) + [512, 1667, 4096]:
        s, ell = 2 * t + 1, 3 * t + 3
        b = Q(s, ell - 1)
        check(2 * third - b == Q(1, 3 * (3 * t + 2)), "tree gap")
        check(2 * third - b <= Q(1, 9 * t), "log absorption")
        reserve_exponents(1 - b)
        prev = 0
        for j in range(1, s + 1):
            f = fbound(t, j)
            check_pin_budget(t, j, f)
            check(f > prev, "transition discount")
            prev = f
            # Power of the j-th source in (48) relative to (49).
            for q in (0, 1):
                value3 = -3 * j + q * f + (1 - q) * (j - 1) + 3 - q
                check(4 * value3 <= -3 * (j - 1), "early sources")
            for num, den in ((1, 3), (s, ell - 1)):
                check((-den * j + (f - 2) * num) * (ell - 1) + 2 * s * den <= 0,
                      "late sources")
            check(200 * (j + 1) - 1000000 * f < -500000, "pin logarithms")
            levels += 1
    reserve_exponents(third)
    check(1006 - 3 * 100000 < -50000 and 50000 + 1006 < 60000,
          "filter logarithms")
    check(60000 + 11000 < 1000000 - 30, "degree logarithms")
    check(4 * 2000000 - 10 > 1000000 + 1 + 3 * 2000000 and 76 < 2000000,
          "reserve logarithms")
    print("Folded-tree power levels", levels)


def geometry(n, edges):
    seen = set()
    bills = [0] * n
    for e in edges:
        check(len(e) >= 2 and all(0 <= v < n for v in e), "edge domain")
        for pair in combinations(sorted(e), 2):
            check(pair not in seen, "linearity")
            seen.add(pair)
        for v in e:
            bills[v] += len(e) - 1
    check(max(bills) < n and sum(bills) == 2 * len(seen) <= n * (n - 1), "pair identity")
    d = [sum(v in e and len(e) == 2 for e in edges) for v in range(n)]
    check(sum(len(e) * (len(e) - 1) for e in edges if len(e) > 2)
          <= sum(n - 1 - z for z in d), "hyperedge bill")
    return d


def slots(n, edges, lists):
    counts = {}
    loads = {}
    for j, e in enumerate(edges):
        for c in lists[j]:
            offer = [(0, j)] + [(1, v, c) for v in sorted(e)]
            for pair in combinations(offer, 2):
                counts[pair] = counts.get(pair, 0) + 1
            for index in offer[1:]:
                loads[index] = loads.get(index, 0) + len(e) - 1
    check(max(counts.values(), default=0) <= 1, "assignment codegree")
    check(max(loads.values(), default=0) < n, "weighted slot degree")


def proper(edges, lists, colors):
    check(len(colors) == len(edges), "coverage")
    for i, c in enumerate(colors):
        check(c in lists[i], "off-list")
        for j in range(i):
            check(c != colors[j] or not edges[i] & edges[j], "color collision")


def search(edges, lists):
    assigned = [None] * len(edges)
    adj = [[j for j, f in enumerate(edges) if i != j and e & f] for i, e in enumerate(edges)]

    def visit(left):
        if not left:
            return True
        options = [(len(ls), i, ls) for i in left
                   for ls in [lists[i] - {assigned[j] for j in adj[i]}]]
        _, i, ls = min(options)
        for c in sorted(ls):
            assigned[i] = c
            if visit(left - {i}):
                return True
        assigned[i] = None
        return False

    if visit(set(range(len(edges)))):
        return assigned
    return None


def pg(q):
    vectors = [v for v in product(range(q), repeat=3) if any(v)
               and next(x for x in v if x) == 1]
    lines = [frozenset(i for i, v in enumerate(vectors)
                       if sum(x * y for x, y in zip(w, v)) % q == 0) for w in vectors]
    n = q * q + q + 1
    check(len(lines) == len(vectors) == n and all(len(e) == q + 1 for e in lines),
          "plane parameters")
    check(all(len(e & f) == 1 for e, f in combinations(lines, 2)), "plane clique")
    return n, lines


def affine():
    classes = [[frozenset(3 * x + (a * x + b) % 3 for x in range(3)) for b in range(3)]
               for a in range(3)]
    classes.append([frozenset(range(3 * x, 3 * x + 3)) for x in range(3)])
    return classes


def hall(lists):
    for s in range(1, len(lists) + 1):
        for group in combinations(lists, s):
            check(len(set().union(*group)) >= s, "Hall deficit")


def test_graphs():
    samples = 0
    for q in (2, 3):
        n, edges = pg(q)
        geometry(n, edges)
        lists = [set(range(n + 1)) - {i} for i in range(n)]
        slots(n, edges, lists)
        proper(edges, lists, search(edges, lists))
        samples += 1
    for n in range(3, 15):
        star = [frozenset((i, n - 1)) for i in range(n - 1)]
        plane = [frozenset(range(n - 1))] + star
        geometry(n, plane)
        check(all(e & f for e, f in combinations(plane, 2)), "degenerate plane")
        lists = [set(range(n)) for _ in plane]
        proper(plane, lists, list(range(n)))
        kn = list(map(frozenset, combinations(range(n), 2)))
        geometry(n, kn)
        colors = [sum(e) % n for e in kn]
        shifted = [(set(range(n)) - {(c + 1) % n}) | {n + j % 3}
                   for j, c in enumerate(colors)]
        proper(kn, shifted, colors)
        slots(n, kn, shifted)
        samples += 2
    classes = affine()
    triples = sum(classes, [])
    spokes = [frozenset((i, 9)) for i in range(9)]
    edges = triples + spokes
    check(geometry(10, edges) == [1] * 9 + [9], "star degrees")
    lists = [set(range(10)) for _ in edges]
    slots(10, edges, lists)
    adverse = [i // 3 for i in range(12)]
    proper(triples, lists[:12], adverse)
    reduced = [lists[j + 12] - {adverse[i] for i, t in enumerate(triples) if t & e}
               for j, e in enumerate(spokes)]
    check(all(s == set(range(4, 10)) for s in reduced), "common residual lists")
    check(all(2 * len(s) >= 1 + 9 + 2 for s in reduced), "average-degree slack")
    reject("Hall deficit", hall, reduced)
    check(search(spokes, reduced) is None, "adversarial extension")
    good = list(range(9))
    for i, e in enumerate(triples):
        good_color = min(set(range(10)) - set(e) -
                         {good[9 + j] for j in range(i) if e & triples[j]})
        good.append(good_color)
    proper(spokes + triples, lists, good)
    mixed = 0
    for n in range(7, 12):
        for shift in range(6):
            large = [frozenset(range(4)), frozenset((0, 4, 5)), frozenset((1, 4, 6))]
            graph = [frozenset(p) for p in combinations(range(n), 2)
                     if all(not set(p) <= e for e in large)]
            edges = large + graph
            geometry(n, edges)
            ll = [set(range(n + 2)) - {(j + shift) % (n + 2), (2 * j + shift + 1) % (n + 2)}
                  for j in range(len(edges))]
            ll = [set(sorted(row)[:n]) for row in ll]
            slots(n, edges, ll)
            solution = search(edges, ll)
            check(solution is not None, "mixed ranks")
            proper(edges, ll, solution)
            mixed += 1
    reject("linearity", geometry, 4, [{0, 1, 2}, {1, 2, 3}])
    reject("assignment codegree", slots, 4, [{0, 1, 2}, {1, 2, 3}], [{0}, {0}])
    reject("edge domain", geometry, 3, [{1}])
    reject("off-list", proper, [{0, 1}], [{3}], [2])
    reject("color collision", proper, [{0, 1}, {1, 2}], [{0}, {0}], [0, 0])
    print("Planes and complete graphs", samples, "mixed", mixed, "STS star 9 versus 6")



def max_pairs(edges):
    if len(edges) < 2:
        return 0
    best = max_pairs(edges[1:])
    for j in range(1, len(edges)):
        if not edges[0] & edges[j]:
            best = max(best, 1 + max_pairs(edges[1:j] + edges[j + 1:]))
    return best


def components(edges):
    todo = set(range(len(edges)))
    while todo:
        seed = todo.pop()
        comp = {seed}
        layer = {seed}
        while layer:
            layer = {i for i in todo if any(not edges[i] & edges[j] for j in layer)}
            todo.difference_update(layer)
            comp.update(layer)
        yield comp


def criterion(edges):
    best = len(edges) // 2
    for j in range(best):
        for removed in combinations(range(len(edges)), j):
            left = [e for i, e in enumerate(edges) if i not in removed]
            best = min(best, j + sum(len(c) // 2 for c in components(left)))
    return best


def gram_identity(n, edges, shift):
    for i, e in enumerate(edges):
        for j, f in enumerate(edges):
            entry = sum((u in e) * (u in f) for u in range(n)) - shift
            target = len(e) - 1 if i == j else -int(not e & f)
            check(entry == target, "Gram off-diagonal")


def projective_edit(q, s, budget):
    old = s * q
    later = s * (Q(q, s - 1) - 1)
    check(old + later < budget, "projective edit")


def cross_degree(n, t, j, loss):
    m = n - t
    for i in range(t):
        a = (i + j) % m
        outgoing = a + sum((i2 + j) % m > a for i2 in range(t))
        check(outgoing < m - loss, "cross orientation")


def check_planes():
    family = sum(affine(), [])
    gram_identity(9, family, 1)
    reject("Gram off-diagonal", gram_identity, 9, family, 0)
    # Each subset of the affine lines is a union of parallel classes in F.
    tests = 0
    for sizes in product(range(4), repeat=4):
        e = [line for j, row in enumerate(affine()) for line in row[:sizes[j]]]
        result = max_pairs(e)
        check(result == sum(z // 2 for z in sizes) == criterion(e), "disjoint matching")
        check(result >= len(e) - 9, "affine pair coverage")
        tests += 1
    for q in range(2, 101):
        for s in range(2, q + 2):
            projective_edit(q, s, q * q + q + 1)
    reject("projective edit", projective_edit, 3, 4, 12)
    for q in (2, 3):
        n, lines = pg(q)
        add = list(map(frozenset, combinations(sorted(lines[-1]), 2)))
        e = lines[:-1] + add
        geometry(n, e)
        ll = [set(range(n + 1)) - {(2 * i + 1) % (n + 1)} for i in range(len(e))]
        colors = []
        for i, line in enumerate(e):
            cand = ll[i] - {colors[j] for j in range(i) if line & e[j]}
            check(bool(cand), "replaced line lists")
            colors.append(min(cand))
        proper(e, ll, colors)
    for t in range(10, 23):
        n = t * t
        for j in range(n - t):
            loss = t // 2 if j < t * (t - 1) // 2 else 0
            cross_degree(n, t, j, loss)
    reject("cross orientation", cross_degree, 100, 10, 89, 5)
    print("Disjointness matching criteria", tests, "and plane edits passed")


def peel_checks():
    # Test exact incidences behind B2 and B3, including mixed sizes.
    seen = 0
    for n, edges in [pg(2), pg(3), (9, sum(affine(), [])),
                     (8, [{0, 1, 2}, {0, 3, 4, 5}, {1, 3, 6}, {2, 4, 6, 7}])]:
        for stop in range(1, len(edges) + 1):
            fam = edges[:stop]
            geometry(n, fam)
            r = min(map(len, fam))
            d = [sum(y in f for f in fam) for y in range(n)]
            defect = [n - (r - 1) * z for z in d]
            for e in fam:
                hood = [f for f in fam if e != f and e & f]
                check(len(hood) == sum(d[v] - 1 for v in e), "exact neighbor count")
                check(sum(defect[v] for v in e) == n * len(e) - (r - 1) * (len(hood) + len(e)),
                      "defect formula")
                cap = sum((len(e) - 1) * (d[v] - 1) for v in e)
                larger = sum(len(f) >= len(e) for f in hood)
                check(larger * (len(e) - 1) <= len(e) * (n - len(e)), "descending cost")
                check(cap == (len(e) - 1) * len(hood), "neighbor multiplicity")
                for f in hood:
                    actual = sum(bool(g & f) for g in hood if g != f)
                    upper = Q(n, r - 1) + (len(e) - 1) * (len(f) - 1)
                    check(actual <= upper, "sparse pair bound")
                if len(e) == r:
                    excess = sum(len(f) - r for f in hood)
                    check(excess <= sum(defect[v] for v in e), "excess volume")
                    outside = [sum(y in f for f in hood) for y in range(n) if y not in e]
                    check(all(z <= r for z in outside), "exposure at outside vertex")
                    check(sum(outside) == (r - 1) * len(hood) + excess, "exposure mass")
                seen += 1
    print("Peeling and volume rows", seen)


def popcounts(lists, p, weights):
    k = len(p)
    d = len(lists)
    palette = sorted(set.union(*lists))
    total = sum(weights)
    tail = [len(row - p) for row in lists]
    cases = 0
    for size in range(k + 1):
        for names in combinations(palette, size):
            s = set(names)
            miss = [len(s - row) for row in lists]
            m = sum(miss)
            t = k - size
            check(sum(tail) <= d * t + m, "popularity")
            check(d * len(p ^ s) <= 3 * t * d + 4 * m, "palette replacement")
            check(all(d * z <= 4 * d * t + d * b + 4 * m for z, b in zip(tail, miss)),
                  "row replacement")
            check(sum(a * b for a, b in zip(weights, tail)) <= 4 * total * t + 5 * m,
                  "weighted tails")
            cases += 1
    return cases


def flow_cut(rows, eta, cap):
    cols = len(rows[0])
    for mask in product((0, 1), repeat=cols):
        required = 0
        for row, t in zip(rows, eta):
            mass = sum(z for z, keep in zip(row, mask) if keep)
            required += mass - t * min(mass, sum(row) - mass)
        if required > cap * sum(mask):
            return False
    return True


def flow_direct(rows, eta, cap):
    # Intervals are integral for this test. Enumerate actual row assignments.
    cols = len(rows[0])
    possible = {(0,) * cols}
    for row, t in zip(rows, eta):
        spans = []
        for z in row:
            half = t * z
            check(half.denominator == 1, "integer test width")
            spans.append(range(z - int(half), z + int(half) + 1))
        choices = [a for a in product(*spans) if sum(a) == sum(row)]
        possible = {tuple(x + y for x, y in zip(prev, cur))
                    for prev in possible for cur in choices
                    if all(x + y <= cap for x, y in zip(prev, cur))}
    return bool(possible)


def need_flow(rows, eta, cap):
    check(flow_cut(rows, eta, cap), "uncorrected column")


def flow_tests():
    k = 4
    palette = range(8)
    total = 0
    for stride in (1, 2, 3, 5, 7):
        lists = [{(i * stride + j) % 8 for j in range(k)} for i in range(6)]
        p = set(sorted(palette, key=lambda x: (-sum(x in r for r in lists), x))[:k])
        total += popcounts(lists, p, [Q(i + 1, 6) for i in range(6)])
    reject("popularity", popcounts, [{0, 1}, {0, 1}, {2, 3}], {2, 3}, [1] * 3)
    options = [(2, 2, 0), (0, 2, 2), (2, 0, 2), (0, 4, 0)]
    trials = 0
    for rows in product(options, repeat=3):
        for widths in product((Q(0), Q(1, 2)), repeat=3):
            for cap in (4, 5, 6):
                check(flow_cut(rows, widths, cap) == flow_direct(rows, widths, cap), "flow cuts")
                trials += 1
    rows = [(2, 2, 0), (2, 2, 0), (2, 0, 2)]
    need_flow(rows, [Q(1, 2)] * 3, 5)
    reject("uncorrected column", need_flow, rows, [Q(0)] * 3, 5)
    print("Adaptive palette cuts", total, "interval flow comparisons", trials)


def kernel(mat):
    # An exact nonzero right null vector of a short wide matrix.
    cols = len(mat[0])
    a = [[Q(z) for z in row] for row in mat]
    pivot = []
    for j in range(cols):
        i = len(pivot)
        row = next((r for r in range(i, len(a)) if a[r][j]), None)
        if row is None:
            continue
        a[i], a[row] = a[row], a[i]
        a[i] = [z * a[i][j]**(-1) for z in a[i]]
        for r in range(len(a)):
            if r != i:
                a[r] = [z - a[r][j] * y for z, y in zip(a[r], a[i])]
        pivot.append(j)
    free = next(j for j in range(cols) if j not in pivot)
    ans = [Q(0)] * cols
    ans[free] = Q(1)
    for i, j in enumerate(pivot):
        ans[j] = -a[i][free]
    check(all(sum(a * b for a, b in zip(row, ans)) == 0 for row in mat), "null vector")
    return ans


def rounding():
    # A column uses one job and two slots. Several occurrences survive per pair.
    edges = list(combinations(range(6), 2))
    columns = [((0, i), (1, u, c), (1, v, c)) for i, (u, v) in enumerate(edges)
               for c in range(5)]
    rows = sorted({r for col in columns for r in col})
    orig = [Q(1 + (i * 17) % 31, 5) for i in range(len(columns))]
    val = orig[:]
    steps = 0
    while True:
        free = [i for i, z in enumerate(val) if z.denominator > 1]
        if not free:
            break
        mat = [[int(r in columns[i]) for i in free] for r in rows]
        control = [row for row in mat if sum(row) >= 4]
        check(4 * len(control) <= 3 * len(free), "sparse rounding")
        direction = kernel(control) if control else [Q(1)] * len(free)
        gaps = []
        for i, y in zip(free, direction):
            if y:
                z = val[i]
                gaps.append((z.numerator // z.denominator + int(y > 0) - z) * y**(-1))
        step = min(gaps)
        for i, y in zip(free, direction):
            val[i] += step * y
        steps += 1
        check(steps <= len(columns), "rounding descent")
    check(all(0 <= int(v) <= 7 and abs(v - z) < 1 for v, z in zip(val, orig)),
          "rounding interval")
    for r in rows:
        check(abs(sum(val[i] - orig[i] for i, col in enumerate(columns) if r in col)) <= 3,
              "rounding row error")
    print("Three-row rounding steps", steps)



def prod(numbers):
    value = Q(1)
    for z in numbers:
        value *= z
    return value


def mark_law(edges, rates, coin_multiplier):
    nb = [[j for j, f in enumerate(edges) if i != j and e & f]
          for i, e in enumerate(edges)]
    iso = [prod(1 - rates[j] for j in row) for row in nb]
    coins = [coin_multiplier * z**(-1) for z in iso]
    check(all(0 < z <= 1 for z in coins), "coin domain")
    law = {}
    for raw in product((0, 1), repeat=len(edges)):
        pm = prod(p if a else 1 - p for a, p in zip(raw, rates))
        free = [i for i, a in enumerate(raw) if a and not any(raw[j] for j in nb[i])]
        for keep in product((0, 1), repeat=len(free)):
            key = tuple(i for a, i in zip(keep, free) if a)
            probability = pm * prod(coins[i] if a else 1 - coins[i] for a, i in zip(keep, free))
            law[key] = law.get(key, Q(0)) + probability
    check(sum(law.values()) == 1, "layer mass")
    for i, r in enumerate(rates):
        check(sum(p for key, p in law.items() if i in key) == r * Q(1, 2),
              "isolated marginal")
    for key in law:
        check(all(not edges[i] & edges[j] for i, j in combinations(key, 2)), "isolation")
        ratio = Q(1)
        for j, e in enumerate(edges):
            hits = sum(bool(e & edges[i]) for i in key)
            if hits >= 2:
                ratio *= (1 - rates[j])**(1 - hits)
        expected = ratio * prod(rates[i] * Q(1, 2) for i in key)
        check(sum(p for sup, p in law.items() if set(key) <= set(sup)) == expected,
              "joint ratio")
    return law


def layer_tests():
    # A variable-rank job, a second job sharing a slot, and singleton padding.
    e = [{0, 2, 3, 4}, {0, 5, 6, 7}, {1, 2, 8}, {1, 5, 9}, {3}, {8}]
    rates = [Q(1, 100), Q(1, 100), Q(1, 100), Q(1, 100), Q(1, 200), Q(1, 200)]
    law = mark_law(e, rates, Q(1, 2))
    reject("isolated marginal", mark_law, e, rates, Q(1, 3))
    for i in range(10):
        prob = sum(p for key, p in law.items() if all(i not in e[j] for j in key))
        check(prob == 1 - Q(1, 2) * sum(r for f, r in zip(e, rates) if i in f),
              "slot equalization")
    for x in (Q(1, 1000), Q(1, 2), Q(1)):
        q, p, theta = Q(1), Q(1), Q(1, 800)
        b = Q(11, 20) * x + Q(1, 10**8)
        for _ in range(25):
            target = q * b * p**(-1)
            check(target > Q(51, 100) * q * x * p**(-1) and target < 3,
                  "supplement")
            q *= 1 - theta
            p *= 1 - theta * target
            check(p == 1 - (1 - q) * b, "survival product")
    # The B.1 count is per distinct color, including proposals outside the list.
    def saving(raw):
        f = [{0, 1}, {1, 2}, {2, 3}, {3, 4}, {4, 0}]
        retained = [i for i, z in enumerate(raw) if z and
                    all(i == j or z != raw[j] or not f[i] & f[j] for j in range(5))]
        colors = [raw[i] for i in retained]
        return sum(c == 3 or colors.count(c) >= 2 for c in set(colors))
    probabilities = [Q(31, 32), Q(1, 96), Q(1, 96), Q(1, 96)]
    table = {r: saving(r) for r in product(range(4), repeat=5)}
    for raw, fval in table.items():
        cost = Q(0)
        for i in range(5):
            for z, prob in enumerate(probabilities):
                diff = fval - table[raw[:i] + (z,) + raw[i + 1:]]
                check(abs(diff) <= 2, "two changed colors")
                cost += max(diff, 0)**2 * prob
        check(cost <= 8 * fval, "saving variance")
    print("Mark outcomes", len(law), "saving resamplings", len(table) * 20)


def tree(t):
    ptr = t
    triples = []
    for i in range(t - 1):
        triples.append((i, i + 1, ptr))
        ptr += 1
    for i in range(t):
        arms = 3 - int(i > 0) - int(i + 1 < t)
        for _ in range(arms):
            triples.append((i, ptr, ptr + 1))
            ptr += 2
    check(ptr == 4 * t + 3 and len(triples) == 2 * t + 1, "compressed size")
    return ptr, [sum(1 << i for i in e) for e in triples]


def bitcount(z):
    return bin(z).count("1")


def close(bits, triples):
    prev = -1
    while bits != prev:
        prev = bits
        for e in triples:
            gap = e & ~bits
            if gap and not gap & (gap - 1):
                bits |= e
    return bits


def level(bits, triples):
    return bitcount(bits) - 1 - sum(bits & e == e for e in triples)


def verify_closure(bits, triples):
    check(bits == close(bits, triples), "missing forced node")


def verify_level(before, after, triples):
    check(level(after, triples) == level(before, triples) + 1, "pin transition")


def pins():
    cases, trans = 0, 0
    for t in range(1, 5):
        size, triples = tree(t)
        full = (1 << size) - 1
        allowed = {1 << j for j in range(size)}
        pending = list(allowed)
        while pending:
            bits = pending.pop()
            h = level(bits, triples)
            leaves = bitcount(bits >> t)
            check(0 <= h <= 2 * t + 1 and bitcount(bits) <= 2 * h + 1, "forest rank")
            check(max(0, leaves - 1) <= fbound(t, h), "leaf count")
            cases += 1
            rest = full ^ bits
            while rest:
                one = rest & (-rest)
                rest ^= one
                new = close(bits | one, triples)
                verify_level(bits, new, triples)
                trans += 1
                if new not in allowed:
                    allowed.add(new)
                    pending.append(new)
        check(full in allowed, "full pins")
    reject("missing forced node", verify_closure, triples[0] & (triples[0] - 1), triples)
    reject("pin transition", verify_level, 1, full, triples)
    # Test the time discounts in the backward expansion of (47).
    schedules = 0
    for t in range(1, 5):
        u = 1 - Q(1, 8 * (4 * t + 3))
        for last in range(1, min(9, 2 * t + 1) + 1):
            for when in combinations(range(8), last - 1):
                h = last
                actual = Q(1)
                for i in range(8):
                    if i in when:
                        h -= 1
                    else:
                        actual *= u**(-fbound(t, h))
                discounted = u**(-8 * fbound(t, last)) * prod(u**(7 - i) for i in when)
                check(h == 1 and actual <= discounted, "time discount")
                schedules += 1
    print("Closed pin sets", cases, "transitions", trans, "schedules", schedules)


def vadd(x, y):
    return [a + b for a, b in zip(x, y)]


def scale(s, x):
    return [s * a for a in x]


def mv(mat, x):
    return [sum(a * b for a, b in zip(row, x)) for row in mat]


def center_check(mean):
    check(not any(mean), "centering")


def telescope(lhs, rhs):
    check(lhs == rhs, "telescope sign")


def correction(bias):
    # Small exact product space with three pair options, private centers and
    # singletons. The filter is the degree-two cosine polynomial at ell=2.
    sets = [(0, 1), (1, 2), (2, 0), (0,), (1,), (2,)]
    all_sets = [set(e) | ({i + 3} if i < 3 else set()) for i, e in enumerate(sets)]
    n = 3
    idx = range(n)
    marks = [Q(1, 60)] * 6
    law = mark_law(all_sets, marks, Q(1, 2))
    q = 1 - Q(1, 40)
    w = Q(1, 3)
    states = []
    for key, probability in law.items():
        used = set().union(*(all_sets[j] for j in key))
        live = [int(not e & used) for e in all_sets]
        states.append({"p": probability, "live": live, "used": used})
    offers = range(len(sets))
    av = [sum(st["p"] * st["live"][i] for st in states) for i in offers]
    ell = [q * w * x**(-1) for x in av]
    gram = [[w * sum(i in e and j in e for e in sets) for j in idx] for i in idx]
    P = [[gram[i][j] if i == j else (1 - bias) * gram[i][j] for j in idx] for i in idx]

    def A(x):
        return vadd(mv(P, x), scale(-1, x))

    def T(x):
        y = A(x)
        return vadd(scale(2, y), scale(Q(-4, 5), mv(P, y)))

    def filt(x):
        return vadd(vadd(x, scale(-2, mv(P, x))), scale(Q(4, 5), mv(P, mv(P, x))))

    def edge_values(x):
        return [sum(x[y] for y in e) for e in sets]

    def sums(a, x):
        return [sum(z * b for z, b in zip(row, x)) for row in a]

    def mean(key):
        return [sum(st["p"] * st[key][i] for st in states) for i in idx]

    zero = [Q(0)] * n
    for st in states:
        used = st["used"]
        a = [[ell[i] if y in sets[i] and not (all_sets[i] - {y}) & used else Q(0)
              for i in offers] for y in idx]
        st["a"] = a
        r = [sum(row) - 1 for row in a]
        st["r"] = r
        st["d"] = [z if y not in used else Q(0) for y, z in enumerate(r)]
        st["sumd"] = st["d"][:]
        st["start"] = st["d"][:]
        for key in ("Z", "H", "F", "alt"):
            st[key] = zero[:]
        st["K"] = [Q(0)] * 6
    center_check(mean("d"))
    nonzero_means = 0
    for step in range(4):
        for st in states:
            d = st["d"]
            st["z"] = scale(q**(-1), T(d))
            check(mv(P, T(d)) == vadd(A(d), scale(-1, filt(A(d)))), "filter product")
            st["edge"] = edge_values(st["z"])
            st["H"] = vadd(st["H"], filt(A(d)))
            st["Z"] = vadd(st["Z"], st["z"])
            st["alt"] = vadd(st["alt"], scale((-1)**step, st["z"]))
        center_check(mean("z"))
        k = [sum(st["p"] * st["live"][i] * st["edge"][i] for st in states) * av[i]**(-1)
             for i in offers]
        nonzero_means += int(any(k))
        for st in states:
            a, z, used = st["a"], st["z"], st["used"]
            row = sums(a, vadd(st["edge"], scale(-1, k)))
            force = vadd(row, scale(-1, mv(P, z)))
            nxt = vadd([r if y not in used else 0 for y, r in enumerate(row)],
                       scale(-q, mv(gram, z)))
            for y in idx:
                rhs = int(y not in used) * force[y] + (int(y not in used) - q) * mv(P, z)[y]
                rhs -= q * (mv(gram, z)[y] - mv(P, z)[y])
                check(rhs == nxt[y], "whole-label recurrence")
            st["d"] = nxt
            st["sumd"] = vadd(st["sumd"], nxt)
            st["K"] = vadd(st["K"], k)
            st["F"] = vadd(st["F"], force)
        center_check(mean("d"))
    check(nonzero_means > 0, "nonvacuous conditional term")
    bad_sign = None
    for st in states:
        Z, a, r = st["Z"], st["a"], st["r"]
        left = vadd(scale(q, mv(P, Z)), scale(-1, A(st["sumd"])))
        right = scale(-1, vadd(A(st["d"]), st["H"]))
        telescope(left, right)
        wrong = vadd(scale(q, mv(P, st["alt"])), scale(-1, A(st["sumd"])))
        if wrong != right:
            bad_sign = (wrong, right)
        v = [(r[y] + st["F"][y]) * (1 + r[y])**(-1) for y in idx]
        factors = [1 + z - k - u for z, k, u in zip(edge_values(Z), st["K"], edge_values(v))]
        for y in idx:
            if y not in st["used"]:
                direct = sum(a[y][j] * factors[j] for j in offers) - 1
                off = sum(a[y][j] * sum(v[u] for u in sets[j] if u != y) for j in offers)
                check(direct == mv(P, Z)[y] - off, "corrected row")
    check(bad_sign is not None, "effective sign test")
    if not bias:
        reject("telescope sign", telescope, *bad_sign)
        reject("centering", center_check, [k[0], k[1], k[2]])
    return len(states)


def padding(degree, modulus):
    used = set()
    counts = {}
    for j in range(degree):
        for i in range(modulus):
            edge = [(a, (i + a * j) % modulus) for a in range(3)]
            for pair in combinations(edge, 2):
                check(pair not in used, "padding codegree")
                used.add(pair)
            for point in edge:
                counts[point] = counts.get(point, 0) + 1
    check(len(counts) == 3 * modulus and set(counts.values()) == {degree}, "padding degree")


def switches(options):
    used = set()
    for witnesses, reserved in options:
        check(len(set(witnesses)) == 2 and not used.intersection(witnesses), "donor reuse")
        used.update(witnesses)
        check(len(set(reserved)) == len(reserved) and not used.intersection(reserved), "reserve collision")
        used.update(reserved)


def reserve_tests():
    for d in range(1, 26):
        padding(d, 2 * d + 1)
    reject("padding codegree", padding, 4, 6)
    switches([((0, 1), (4, 5, 6, 7)), ((2, 3), (8, 9))])
    reject("donor reuse", switches, [((0, 1), (4, 5)), ((1, 3), (8, 9))])
    reject("reserve collision", switches, [((0, 1), (4, 5)), ((2, 3), (5, 7))])
    for mult in range(1, 8):
        success = [(i // 3, 100 + i // 3) for i in range(90) for _ in range(mult)]
        chosen, taken = [], set()
        for pair in success:
            if not taken.intersection(pair):
                chosen.append(pair)
                taken.update(pair)
        check(len(chosen) * 6 * mult >= len(success), "trim extraction")
        check(max(sum(y in e for e in success) for y in taken) <= 3 * mult,
              "per-job repeated use")
    print("Padding degrees 1 through 25 and repeated entries 1 through 7 passed")


def global_reserve_capacity(degree, colors, reserve):
    check(degree <= colors - reserve, "insufficient unreserved slots")


def reserve_log(log_power):
    check(log_power > max(1000001, 16, 2), "missed jobs versus reserve")


def short_budget(y):
    pair_power = 2 * y - 1
    check(pair_power <= 0, "short matching pair scale")
    check(-y + pair_power * Q(1, 2) == Q(-1, 2), "short deficit scale")


def extra_budgets():
    reserve_log(1000010)
    reject("missed jobs versus reserve", reserve_log, 1000001)
    check(Q(1, 8) < Q(1, 7) and Q(1, 16) * 2 == Q(1, 8), "distinct reserve count")
    check(4 * Q(2, 3) > 2 and 100 - 50 > 4, "occurrence tail")
    check(Q(1, 3) - Q(1, 2) < 0 and 10 > 8 > 2, "shorter logarithms")
    for z in (Q(0), Q(1, 2)):
        short_budget(z)
    reject("short matching pair scale", short_budget, Q(3, 5))
    # Deterministic propagation for a small exact instance of the degree error bound.
    u = Q(99, 100)
    p, deficiency, envelope = Q(1), Q(0), Q(0)
    for _ in range(80):
        eps = Q(1, 10**5) * p**(-1)
        deficiency = 1 - (1 - deficiency - eps) * (1 + eps)**(-1)
        envelope += 2 * eps
        check(0 <= deficiency <= envelope <= Q(200, 10**5) * p**(-1), "short recurrence")
        p *= u
    # Reserve multiplicities count names and occurrences differently.
    mult = [1, 7, 3, 1, 6, 4]
    for selection in product((0, 1), repeat=len(mult)):
        a = sum(selection)
        b = sum(x * y for x, y in zip(selection, mult))
        check(a <= b <= 7 * a, "reserve support")
    print("Whole-name reserve and short matching recurrence passed")


def boundary_examples():
    global_reserve_capacity(18, 19, 1)
    reject("insufficient unreserved slots", global_reserve_capacity, 18, 19, 2)
    for n in range(5, 24, 2):
        m = n - 2
        inner = list(map(frozenset, combinations(range(n - 1), 2)))
        spokes = [frozenset((n - 1, i)) for i in range(n - 1)]
        fixed = []
        full = [sum(e) % n for e in inner + spokes]
        for e in inner:
            x, y = sorted(e)
            fixed.append(x if y == m else ((x + y) * ((m + 1) // 2)) % m)
        ll = [set(range(n)) for e in inner + spokes]
        for i in range(len(inner)):
            # Keep both the partial color and the independently supplied full color.
            omit = min(ll[i] - {fixed[i], full[i]})
            ll[i].remove(omit)
            ll[i].add(n + i)
        proper(inner, ll, fixed)
        proper(inner + spokes, ll, full)
        for e in spokes:
            free = set(range(n)) - {fixed[i] for i, f in enumerate(inner) if e & f}
            check(free == {n - 2, n - 1}, "fixed clique residue")
        check(len(spokes) > len(free), "nonextendable clique")
    # An alternating two-edge path whose reverse violates both lists.
    path = [{0, 1}, {1, 2}]
    ll = [{0, 2, 3}, {1, 2, 3}]
    proper(path, ll, [0, 1])
    check(all(c not in row for row, c in zip(ll, [1, 0])), "unavailable swap")
    print("Fixed clique boundaries and asymmetric list swap passed")


def matrix_trace():
    # E tr(Y^4) = half the sum of the replacement pairings of G and Y^3.
    def mul(a, b):
        return [[sum(a[i][k] * b[k][j] for k in range(2)) for j in range(2)]
                for i in range(2)]

    def diff(a, b):
        return [[a[i][j] - b[i][j] for j in range(2)] for i in range(2)]

    def trace(a):
        return a[0][0] + a[1][1]

    signs = list(product((-1, 1), repeat=3))
    val, potential, cube = {}, {}, {}
    for key in signs:
        x, y, z = key
        val[key] = [[x + y * z, y + x * z], [y + x * z, 2 * z + x * y * z]]
        potential[key] = [[x + Q(y * z, 2), y + Q(x * z, 2)],
                          [y + Q(x * z, 2), 2 * z + Q(x * y * z, 3)]]
        cube[key] = mul(mul(val[key], val[key]), val[key])
    check(any(mul(val[i], val[j]) != mul(val[j], val[i]) for i, j in combinations(signs, 2)),
          "noncommuting trace test")
    lhs = sum(trace(mul(val[k], cube[k])) for k in signs)
    rhs = Q(0)
    for key in signs:
        for i in range(3):
            flipped = key[:i] + (-key[i],) + key[i + 1:]
            rhs += Q(1, 4) * trace(mul(diff(potential[key], potential[flipped]),
                                        diff(cube[key], cube[flipped])))
    check(lhs == rhs and lhs > 0, "matrix resampling identity")
    print("Noncommuting matrix replacement identity passed")


def cross_rows():
    # Unequal row budgets. Assign integer priorities, then actually color
    # the bipartite edges by the stable matching algorithm for offered names.
    check(Q(1, 3) * 2 < 1 and Q(1, 2) + Q(1, 3) < 1, "exceptional set powers")
    check(100 - 2 > 50, "postponed graph slack")
    examples = 0
    for t in range(1, 7):
        n = 12 * t + 19
        special = set(range(2 * t))
        lab = {}
        budgets = [n - t - i for i in range(t)]
        for i, d in enumerate(budgets):
            positions = list(range(d - 1))
            row = {}
            for j in sorted(special):
                blocked = {a for (h, w), a in lab.items() if w == j}
                row[j] = min(set(range(2 * t, d)) - blocked - set(row.values()))
            remaining = set(range(d)) - set(row.values())
            owner = {}

            def augment(j, seen):
                forbidden = {lab[h, j] for h in range(i) if (h, j) in lab}
                for a in sorted(remaining - forbidden):
                    if a in seen:
                        continue
                    seen.add(a)
                    if a not in owner or augment(owner[a], seen):
                        owner[a] = j
                        return True
                return False

            for j in positions:
                if j not in special:
                    check(augment(j, set()), "priority representatives")
            row.update({j: a for a, j in owner.items()})
            check(len(row) == d - 1 and len(set(row.values())) == len(row), "priority row")
            lab.update({(i, j): a for j, a in row.items()})
        choices = {}
        out = {}
        for (i, j), a in lab.items():
            check(0 <= a < budgets[i], "priority interval")
            check(sum(w == j and z == a for (h, w), z in lab.items()) == 1, "priority column")
            out[i, j] = {e for e, z in lab.items() if
                         (i == e[0] and a < z) or (j == e[1] and z < a)}
            size = budgets[i] - (t if j in special else 0)
            check(len(out[i, j]) < size, "priority outdegree")
            choices[i, j] = {(z + i + j) % (n + 2) for z in range(size)}
        todo = set(lab)
        result = {}
        for c in range(n + 2):
            offers = {e for e in todo if c in choices[e]}
            prefs = [sorted((e for e in offers if e[0] == i), key=lab.get) for i in range(t)]
            held = {}
            free = list(range(t))
            while free:
                i = free.pop()
                if not prefs[i]:
                    continue
                e = prefs[i].pop()
                j = e[1]
                if j not in held or lab[e] < lab[held[j]]:
                    if j in held:
                        free.append(held[j][0])
                    held[j] = e
                else:
                    free.append(i)
            chosen = set(held.values())
            check(all(out[e] & chosen for e in offers - chosen), "stable kernel")
            check(len({e[0] for e in chosen}) == len(chosen), "stable disjointness")
            for e in chosen:
                result[e] = c
            todo.difference_update(chosen)
        check(not todo and all(result[e] in choices[e] for e in lab), "stable completion")
        examples += len(lab)
    print("Bipartite jobs with row-dependent budgets", examples)


def main():
    syntax()
    constants()
    extra_budgets()
    engine_powers()
    test_graphs()
    boundary_examples()
    check_planes()
    cross_rows()
    peel_checks()
    flow_tests()
    rounding()
    layer_tests()
    matrix_trace()
    pins()
    print("Centered correction outcomes", correction(Q(0)) + correction(Q(1, 5)))
    reserve_tests()
    check(len(rejected) >= 15, "too few semantic controls")
    print("Semantic controls rejected", len(rejected))
    print("PASS")


if __name__ == "__main__":
    main()

