#!/usr/bin/env python3
"""Exact differential checks for the grouped one-subset recovery procedure.

The supplied toy systems are not the spectral construction or a SAT solver.
Their deformed factors couple groups through signed integer measurements.
An independent Fraction calculation supplies the entire counting polynomial;
the grouped modular calculation must recover its jets and constant term.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import platform
import random
from fractions import Fraction
from pathlib import Path

from check_recovery import reconstruct_hermite, shift_coefficients

SEED = 20261210


def mul(a, b, modulus=None, length=None):
    size = len(a) + len(b) - 1
    if length is not None:
        size = min(size, length)
    out = [0] * size
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            if i + j >= size:
                break
            out[i + j] += ai * bj
    return [v % modulus for v in out] if modulus else out


def factor(forms, signs, modulus=None, length=None):
    """1 - product(1 - literal); forms are univariate coefficient lists."""
    out = [1]
    for form, sign in zip(forms, signs):
        neg_literal = form[:] if sign < 0 else [-v for v in form]
        if sign > 0:
            neg_literal[0] += 1
        out = mul(out, neg_literal, modulus, length)
    out = [-v for v in out]
    out[0] += 1
    return [v % modulus for v in out] if modulus else out


def bmul(a, b, modulus, J, q):
    out = {}
    for (za, ya), va in a.items():
        for (zb, yb), vb in b.items():
            if za + zb < J and ya + yb <= q:
                key = (za + zb, ya + yb)
                out[key] = (out.get(key, 0) + va * vb) % modulus
    return {k: v for k, v in out.items() if v}


def build_system(n, case, rng):
    groups = [tuple(range(g, g + 2)) for g in range(0, n, 2)]
    # One row per group; every measurement has coefficient l1 norm two.
    rows = [(1, -1 if (g + case) % 2 else 1) for g in range(len(groups))]
    clauses = []
    for g, variables in enumerate(groups):
        for j in range(3):
            if (case + j + g) % 3 == 0:
                use = (variables[j % 2],)
            else:
                use = variables
            signs = tuple(rng.choice([-1, 1]) for _ in use)
            # delta = (local input + signed measurements from other groups)/2.
            coeffs = []
            for v in use:
                c = [0] * n
                c[v] += rng.choice([-1, 0, 1])
                for h, block in enumerate(groups):
                    if h != g:
                        scale = rng.choice([-1, 1])
                        for k, variable in enumerate(block):
                            c[variable] += scale * rows[h][k]
                coeffs.append(tuple(c))
            clauses.append((g, use, signs, tuple(coeffs)))
    return groups, rows, clauses


def direct_polynomial(n, clauses):
    out = [Fraction(0)]
    for x in itertools.product([0, 1], repeat=n):
        product = [Fraction(1)]
        for _, use, signs, coeffs in clauses:
            forms = [[Fraction(x[v]), Fraction(sum(c[i] * x[i] for i in range(n)), 2)]
                     for v, c in zip(use, coeffs)]
            product = mul(product, factor(forms, signs))
        if len(out) < len(product):
            out += [Fraction(0)] * (len(product) - len(out))
        for i, value in enumerate(product):
            out[i] += value
    return out


def to_residue(a, modulus):
    a = Fraction(a)
    return (a.numerator * pow(a.denominator, -1, modulus)) % modulus


def grouped_jet(n, groups, rows, clauses, node, q, modulus):
    J = q + 1
    inv2 = pow(2, -1, modulus)
    all_s = {}
    group_options = []
    for g, block in enumerate(groups):
        options = []
        for values in itertools.product([0, 1], repeat=len(block)):
            xg = dict(zip(block, values))
            measurement = sum(rows[g][i] * values[i] for i in range(len(block)))
            options.append((xg, sum(values), measurement))
        group_options.append(options)

    assignments_scanned = 0
    infeasible_tuples = 0
    for u in range(1 << n):
        usize = u.bit_count()
        if usize > q:
            continue
        # Enumerate the entire [-D,D] range, including impossible tuples.
        for mu in itertools.product(range(-2, 3), repeat=len(groups)):
            product = {(0, 0): 1}
            for g, block in enumerate(groups):
                group_poly = {}
                for xg, xweight, measured in group_options[g]:
                    assignments_scanned += 1
                    if measured != mu[g] or any((u >> v) & 1 and not xg[v] for v in block):
                        continue
                    az = [1]
                    for assigned, use, signs, coeffs in clauses:
                        if assigned != g:
                            continue
                        forms = []
                        for v, c in zip(use, coeffs):
                            # The supplied row representation is used here;
                            # outside-group assignment bits are never accessed.
                            numerator = sum(c[i] * xg[i] for i in block)
                            for h, other in enumerate(groups):
                                if h != g:
                                    scale = c[other[0]] // rows[h][0]
                                    assert all(c[i] == scale * rows[h][k]
                                               for k, i in enumerate(other))
                                    numerator += scale * mu[h]
                            delta_base = numerator * inv2 % modulus
                            delta_u = sum(c[i] * ((u >> i) & 1) for i in range(n)) * inv2 % modulus
                            forms.append([(xg[v] + node * delta_base) % modulus, delta_u])
                        az = mul(az, factor(forms, signs, modulus, J), modulus, J)
                    exponent = xweight - sum((u >> v) & 1 for v in block)
                    assert exponent >= 0
                    for zdegree, value in enumerate(az):
                        for ydegree in range(min(exponent, q) + 1):
                            key = (zdegree, ydegree)
                            group_poly[key] = (group_poly.get(key, 0) + value *
                                               (-1) ** ydegree * math.comb(exponent, ydegree)) % modulus
                if not any(group_poly.values()):
                    product = {}
                    break
                product = bmul(product, group_poly, modulus, J, q)
            if not product:
                infeasible_tuples += 1
            for (zdegree, ydegree), value in product.items():
                if ydegree + usize <= q:
                    key = (zdegree, ydegree + usize)
                    all_s[key] = (all_s.get(key, 0) + value) % modulus
    # Select the representative before evaluating y=1.
    jet = [sum(value for (z, _), value in all_s.items() if z == j) % modulus
           for j in range(J)]
    return jet, assignments_scanned, infeasible_tuples


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('data/grouped_recovery_results.json'))
    args = parser.parse_args()
    rng = random.Random(SEED)
    records = []
    node_checks = 0
    scan_count = 0
    zero_group_products = 0
    above_characteristic = 0
    fractional_coefficients = 0
    for n in [2, 4, 6]:
        for case in range(4):
            groups, rows, clauses = build_system(n, case, rng)
            h = direct_polynomial(n, clauses)
            fractional_coefficients += sum(v.denominator > 1 for v in h)
            assert h[0].denominator == 1 and 0 <= h[0] <= 2 ** n
            for Q, p in [(2, 3), (5, 7), (8, 11)]:
                modulus = p ** (n + 1)
                q = 3 * n // Q  # R=1, exactly as in the note.
                J = q + 1
                h_mod = [to_residue(v, modulus) for v in h]
                assert len(h_mod) <= Q * J
                h_mod += [0] * (Q * J - len(h_mod))
                jets = {}
                for t in range(1, Q + 1):
                    got, scanned, zero_products = grouped_jet(n, groups, rows, clauses, t, q, modulus)
                    want = shift_coefficients(h_mod, t, J, modulus)
                    assert got == want, ('jet', n, case, Q, t, got, want)
                    jets[t] = got
                    node_checks += 1
                    scan_count += scanned
                    zero_group_products += zero_products
                reconstructed = reconstruct_hermite(jets, J, modulus)
                assert reconstructed == h_mod, ('full_polynomial', n, case, Q)
                assert reconstructed[0] == int(h[0])
                above_characteristic += int(J > p)
                records.append({'n': n, 'case': case, 'groups': len(groups), 'Q': Q,
                                'p': p, 'J': J, 'q': q, 'count': int(h[0]),
                                'counting_polynomial_degree_bound': len(h) - 1})
    weight_checks = 0
    for b in range(13):
        for k in range(16):
            direct = sum((-1) ** j * math.comb(b, j) for j in range(min(k, b) + 1))
            closed = 1 if b == 0 else (0 if k >= b else (-1) ** k * math.comb(b - 1, k))
            assert direct == closed
            weight_checks += 1
    assert fractional_coefficients > 0 and above_characteristic > 0
    result = {'status': 'passed', 'seed': SEED, 'python_version': platform.python_version(),
              'grouped_system_configurations': len(records), 'node_jet_checks': node_checks,
              'full_hermite_reconstructions': len(records),
              'configurations_with_J_larger_than_characteristic': above_characteristic,
              'exact_fractional_coefficients_in_direct_polynomials': fractional_coefficients,
              'group_assignments_scanned': scan_count,
              'zero_group_products_including_infeasible_measurements': zero_group_products,
              'closed_weight_checks': weight_checks, 'records': records,
              'limitations': ['Toy supplied deformation systems, not the spectral construction.',
                              'No asymptotic runtime benchmark or SAT algorithm is implemented.',
                              'Finite checks supplement the displayed proofs; they are not formal verification.']}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ['records', 'limitations']}, indent=2))


if __name__ == '__main__':
    main()
