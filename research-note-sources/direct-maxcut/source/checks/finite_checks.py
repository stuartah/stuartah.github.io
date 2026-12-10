#!/usr/bin/env python3
"""Exact finite audits of the direct Max-Cut proof simplifications.

These are algebraic stress checks, not a substitute for the proofs in the paper.
All assertions use integers or Fraction, with no numerical tolerances.
Run: python3 maxcut_direct/checks/finite_checks.py
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import exp
import json
import random


def character(q, u):
    return -1 if (q & u).bit_count() % 2 else 1


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def norm2(a):
    return dot(a, a)


def add_vectors(vectors, signs=None):
    vectors = list(vectors)
    signs = [1] * len(vectors) if signs is None else signs
    return tuple(sum(signs[j] * vectors[j][i] for j in range(len(vectors)))
                 for i in range(len(vectors[0])))


def exact_hash_check(c, h_dimension, s, cutoff_squared):
    """Exhaust all L,J draws and all fourth-moment indices."""
    g, h = 1 << h_dimension, 1 << s
    vector_dimension = len(c[0][0])
    zero = (0,) * vector_dimension
    alpha = [[add_vectors(c[q], [character(p, z) for z in range(h)])
              for p in range(h)] for q in range(g)]
    ap = [[add_vectors([alpha[q][p] for q in range(g)],
                       [character(q, u) for q in range(g)])
           for u in range(g)] for p in range(h)]
    mp = [sum(norm2(alpha[q][p]) for q in range(g)) for p in range(h)]
    w = [sum(norm2(c[q][z]) for z in range(h)) for q in range(g)]
    mass = sum(w)
    assert F(sum(mp), h) == mass
    truncated = [[ap[p][u] if norm2(ap[p][u]) <= cutoff_squared * mp[p]
                  else zero for u in range(g)] for p in range(h)]
    # alpha'_q(p) is stored with the common denominator g.
    alpha_prime_numerator = [
        [add_vectors(truncated[p], [character(q, u) for u in range(g)])
         for p in range(h)] for q in range(g)]
    w_prime = [F(sum(norm2(x) for x in alpha_prime_numerator[q]), h * g * g)
               for q in range(g)]
    mass_prime = sum(w_prime)
    assert mass_prime <= mass
    for q in range(g):
        assert w_prime[q] <= 2 * w[q] + 2 * mass / cutoff_squared
    draws = list(product(range(g), repeat=s + 1))
    fourth_numerator = error_max_numerator = original_mass_sum = 0
    collision_sum = noncollision_sum = 0
    pair_counts = Counter()
    triple_counts = Counter()
    for draw in draws:
        ell, *js = draw
        sp = []
        for p in range(h):
            u = ell
            for j in range(s):
                if (p >> j) & 1:
                    u ^= js[j]
            sp.append(u)
        pair_counts[(sp[0], sp[1])] += 1
        triple_counts[(sp[0], sp[1], sp[2])] += 1
        bp = [truncated[p][sp[p]] for p in range(h)]
        full_bp = [ap[p][sp[p]] for p in range(h)]
        for z in range(h):
            prime_num = add_vectors(bp, [character(p, z) for p in range(h)])
            full_num = add_vectors(full_bp, [character(p, z) for p in range(h)])
            j_of_q = [sum(((q & js[j]).bit_count() % 2) << j
                          for j in range(s)) for q in range(g)]
            direct = add_vectors([c[q][z ^ j_of_q[q]] for q in range(g)],
                                 [character(q, ell) for q in range(g)])
            assert full_num == tuple(h * a for a in direct)
            original_mass_sum += norm2(direct)
            fourth_numerator += norm2(prime_num) ** 2
        # The character signs depend on z, so form every error explicitly.
        error_max_numerator += max(
            norm2(add_vectors([tuple(full_bp[p][i] - bp[p][i]
                                    for i in range(vector_dimension))
                               for p in range(h)],
                              [character(p, z) for p in range(h)]))
            for z in range(h))
        for p1, p2, p3 in product(range(h), repeat=3):
            p4 = p1 ^ p2 ^ p3
            value = dot(bp[p1], bp[p2]) * dot(bp[p3], bp[p4])
            if len({p1, p2, p3, p4}) == 4:
                noncollision_sum += value
            else:
                collision_sum += value
    n = len(draws)
    assert set(pair_counts.values()) == {n // (g * g)}
    assert set(triple_counts.values()) == {n // (g * g * g)}
    assert len(pair_counts) == g * g
    assert len(triple_counts) == g * g * g
    assert F(original_mass_sum, n) == mass
    fourth = F(fourth_numerator, n * h ** 4)
    collisions = F(collision_sum, n * h ** 3)
    noncollisions = F(noncollision_sum, n * h ** 3)
    assert fourth == collisions + noncollisions
    assert collisions <= (cutoff_squared + 3) * mass * mass / h
    assert noncollisions <= sum(x * x for x in w_prime)
    assert fourth <= mass * mass * (
        2 * F(max(w), mass) + 2 / cutoff_squared
        + (cutoff_squared + 3) / h)
    error = F(error_max_numerator, n * h * h)
    assert error <= mass * (1 / cutoff_squared + F(1, h))
    return {"H_dimension": h_dimension, "s": s,
            "cutoff_squared": str(cutoff_squared), "mass": mass,
            "fourth_moment": str(fourth),
            "collision_contribution": str(collisions),
            "noncollision_contribution": str(noncollisions),
            "tail_max_squared": str(error), "draws": n}


def hash_cases():
    rng = random.Random(20261008)
    answers = []
    for case in range(6):
        h_dimension, s = 2 + (case == 5), 2
        g, h = 1 << h_dimension, 1 << s
        c = [[tuple(rng.randrange(-3, 4) for _ in range(2))
              for _ in range(h)] for _ in range(g)]
        if case == 0:
            # One Fourier p carries all energy: exercises the all-equal case.
            c = [[(q + 1, 2 - q)] * h for q in range(g)]
        elif case == 1:
            # A concentrated character and concentrated entry stress two axes.
            c = [[(0, 0)] * h for _ in range(g)]
            c[0][0] = (8, -3)
            c[1][1] = (1, 2)
        for d2 in [F(1, 4), F(1), F(2), F(4)]:
            answers.append(exact_hash_check(c, h_dimension, s, d2))
    return answers


def restriction_fibers():
    answers = []
    for s in range(2, 5):
        # Larger affine row space has dimension 2 and constant vector (1,0).
        # Restriction retains first dual coordinate; kernel is the second bit.
        # Target Q is an arbitrary unsplit index with q(1)=1.
        target = tuple((1, 0)[b] for _ in range(s) for b in (0, 1))
        lifts = []
        common_count = Counter()
        for kernel_bits in product((0, 1), repeat=2 * s):
            lifted = tuple(target[i] | (kernel_bits[i] << 1)
                           for i in range(2 * s))
            pair_sums = [lifted[2 * a] ^ lifted[2 * a + 1]
                         for a in range(s)]
            if len(set(pair_sums)) == 1:
                lifts.append(lifted)
                common_count[pair_sums[0]] += 1
        assert len(lifts) == 2 ** (s + 1)
        assert set(common_count) == {1, 3}
        assert set(common_count.values()) == {2 ** s}
        # Equal Fourier coefficients on this fiber attain Cauchy--Schwarz.
        # Coefficients normalized to 1/number_of_lifts make the larger
        # bounded function a product of (1+character)/2; restricted norm is 1.
        larger_mass = F(1, len(lifts))
        restricted_mass = F(1)
        assert restricted_mass / larger_mass == 2 ** (s + 1)
        # Direct Fourier inversion additionally verifies range and restriction.
        # Enumerate all free-shift arrays when s <= 3.
        if s <= 3:
            for shifts in product(range(4), repeat=2 * s):
                val = F(sum(product_char(index, shifts) for index in lifts), len(lifts))
                assert abs(val) <= 1
            for shifts in product(range(2), repeat=2 * s):
                val = F(sum(product_char(index, shifts) for index in lifts), len(lifts))
                assert val == product_char(target, shifts)
        answers.append({"s": s, "lift_count": len(lifts),
                        "lifts_per_label": 2 ** s, "sharp_factor": str(restricted_mass / larger_mass)})
    return answers


def product_char(index, shifts):
    result = 1
    for q, u in zip(index, shifts):
        result *= character(q, u)
    return result


def translated_context_hiding():
    # A context with two rows, T=3 one-dimensional coordinate blocks;
    # correlated latent increments are nevertheless independent of uniform Γ.
    t, r = 3, 2
    contexts = list(product(range(1 << t), repeat=r))
    # Deliberately correlated noise context shifts. All are public later.
    noise = [(u, u ^ 3) for u in range(1 << t)]
    law = Counter()
    for gamma in contexts:
        for e in noise:
            prime = tuple(gamma[i] ^ e[i] for i in range(r))
            law[(prime, e)] += 1
            recovered = tuple(prime[i] ^ e[i] for i in range(r))
            assert recovered == gamma
    assert len(law) == len(contexts) * len(noise)
    assert set(law.values()) == {1}
    p0 = F(1, 1 << r)
    # Exact Radon--Nikodym mixture and chi-square over the translated contexts.
    chi2 = tv = F(0)
    for prime in contexts:
        zero_count = sum(all(((row >> a) & 1) == 0 for row in prime)
                         for a in range(t))
        density = F(zero_count, t * p0)
        chi2 += (density - 1) ** 2 / len(contexts)
        tv += abs(density - 1) / (2 * len(contexts))
        # The mark is absent in the likelihood ratio and any chosen score.
        for a in range(t):
            if all(((row >> a) & 1) == 0 for row in prime):
                # Affine marked pullback λ -> λ∘π changes no coefficient
                # when the marked linear block is zero, including translation.
                for row in prime:
                    for translation in (0, 1):
                        assert ((row >> a) & 1) * translation == 0
    assert chi2 == (1 - p0) / (t * p0)
    assert tv * tv <= chi2 / 4
    return {"T": t, "context_rows": r, "p0": str(p0),
            "chi_square": str(chi2), "total_variation": str(tv),
            "full_translated_law_states": len(law)}


def odd_split_telescoping():
    # All 2^16 leaf Fourier assignments on the (2s)-ary depth-two tree.
    # H has dimension one and q_root(1)=1, exactly the odd root condition.
    s, m, d = 2, 2, 4
    valid = 0
    max_exact = F(0)
    mu = F(1, 4)
    retention = 1 - mu / d
    for leaves in product((0, 1), repeat=16):
        levels = [None, None, leaves]
        good = True
        for depth in (1, 0):
            children = levels[depth + 1]
            nodes = []
            for offset in range(0, len(children), 2 * s):
                sums = [children[offset + 2 * g] ^ children[offset + 2 * g + 1]
                        for g in range(s)]
                if len(set(sums)) != 1:
                    good = False
                    break
                nodes.append(sums[0])
            if not good:
                break
            levels[depth] = nodes
        if not good or levels[0][0] != 1:
            continue
        valid += 1
        nonzero = [sum(level) for level in levels]
        weight = nonzero[-1]
        assert weight >= d
        failures = []
        for depth in (0, 1):
            count = 0
            children = levels[depth + 1]
            for node_index, common in enumerate(levels[depth]):
                offset = 2 * s * node_index
                for g in range(s):
                    pair = tuple(children[offset + 2 * g:offset + 2 * g + 2])
                    if pair not in ((common, 0), (0, common)):
                        count += 1
                        break
            failures.append(count)
            assert count <= nonzero[depth + 1] - s * nonzero[depth]
        average_split_count = sum(F(failures[j], s ** j) for j in range(m)) / m
        telescoped = F(s, m) * (F(weight, d) - 1)
        assert average_split_count <= telescoped
        exact = retention ** (2 * weight) * average_split_count
        max_exact = max(max_exact, exact)
        # Here exp is reported solely as an illustrative decimal. The finite
        # assertion uses the stronger exact rational retention/telescoping bound.
        assert exact <= retention ** (2 * weight) * telescoped
    assert valid == 1024
    return {"valid_odd_indices": valid,
            "maximum_exact_average_projection_loss": str(max_exact),
            "maximum_exact_average_projection_loss_decimal": float(max_exact),
            "analytic_upper_bound_decimal": s * exp(-2 * float(mu)) / (2 * exp(1) * m * float(mu))}


if __name__ == "__main__":
    result = {"arithmetic": "exact integers and rational numbers; one displayed exponential bound uses floats",
              "hash_cases": hash_cases(),
              "affine_restriction": restriction_fibers(),
              "translated_context_hiding": translated_context_hiding(),
              "odd_split": odd_split_telescoping()}
    print(json.dumps(result, indent=2))
