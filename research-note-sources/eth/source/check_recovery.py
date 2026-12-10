#!/usr/bin/env python3
"""Exact, dependency-free supplemental checks for ETH recovery identities.

These finite checks do not validate a complete ETH refutation. They check the
single-subset algebraic identity, modular Hermite reconstruction, and a small
SAT/count-residue interface independently of the spectral construction.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import platform
import random
from pathlib import Path


SEED = 21458


def submasks(mask: int):
    current = mask
    while True:
        yield current
        if current == 0:
            break
        current = (current - 1) & mask


def weight(q: int, x_size: int, u_size: int) -> int:
    """[y^(q-|U|)] (1-y)^(|x|-|U|)/(1-y), over the integers."""
    if u_size > q:
        return 0
    d = x_size - u_size
    return sum((-1) ** j * math.comb(d, j)
               for j in range(min(q - u_size, d) + 1))


def exponent_vectors(n: int, total_at_most: int):
    if n == 0:
        yield ()
        return
    for first in range(total_at_most + 1):
        for tail in exponent_vectors(n - 1, total_at_most - first):
            yield (first,) + tail


def monomial_value(exponents: tuple[int, ...], point: int) -> int:
    value = 1
    for i, exponent in enumerate(exponents):
        value *= ((point >> i) & 1) ** exponent
    return value


def check_single_subset(rng: random.Random) -> dict:
    basis_checks = 0
    random_family_checks = 0
    nonmultilinear_checks = 0
    weight_cache: dict[tuple[int, int, int], int] = {}

    def w(q: int, x: int, u: int) -> int:
        key = (q, x.bit_count(), u.bit_count())
        if key not in weight_cache:
            weight_cache[key] = weight(*key)
        return weight_cache[key]

    for n in range(7):
        points = range(1 << n)
        for q in range(n + 1):
            supports = [e for e in points if e.bit_count() <= q]
            # Basis family: only p_x is nonzero, and it is the monomial X_E.
            # Exhausting this basis also checks every x-dependent multilinear
            # family by linearity, at these finite n and q.
            for x in points:
                allowed_u = [u for u in submasks(x) if u.bit_count() <= q]
                for e in supports:
                    lhs = int(e & x == e)
                    rhs = sum(w(q, x, u) for u in allowed_u if e & u == e)
                    assert lhs == rhs, ("multilinear_basis", n, q, x, e, lhs, rhs)
                    basis_checks += 1

            # Repeated powers are evaluated directly, rather than silently
            # assuming the polynomial is already multilinear.
            for exponents in exponent_vectors(n, q):
                if not any(a >= 2 for a in exponents):
                    continue
                for x in points:
                    lhs = monomial_value(exponents, x)
                    rhs = sum(monomial_value(exponents, u) * w(q, x, u)
                              for u in submasks(x) if u.bit_count() <= q)
                    assert lhs == rhs, ("nonmultilinear", n, q, x, exponents, lhs, rhs)
                    nonmultilinear_checks += 1

            # Independently chosen integer coefficient families p_x, allowing
            # p_x to depend arbitrarily on the summation assignment x.
            for _ in range(3):
                values = []
                for x in points:
                    coefficients = [0] * (1 << n)
                    for e in supports:
                        coefficients[e] = rng.randint(-3, 3)
                    evaluations = coefficients[:]
                    for bit in range(n):
                        for u in points:
                            if u & (1 << bit):
                                evaluations[u] += evaluations[u ^ (1 << bit)]
                    values.append(evaluations)
                lhs = sum(values[x][x] for x in points)
                rhs = sum(values[x][u] * w(q, x, u)
                          for u in supports for x in points if u & x == u)
                assert lhs == rhs, ("random_family", n, q, lhs, rhs)
                random_family_checks += 1

    return {
        "n_values": list(range(7)),
        "q_values": "every integer 0 <= q <= n",
        "exhaustive_multilinear_basis_checks": basis_checks,
        "exhaustive_nonmultilinear_monomial_checks": nonmultilinear_checks,
        "independent_random_x_dependent_families": random_family_checks,
        "includes_n_zero_and_q_zero": True,
        "status": "passed",
    }


def poly_mul(a: list[int], b: list[int], modulus: int, length: int | None = None) -> list[int]:
    size = len(a) + len(b) - 1
    if length is not None:
        size = min(size, length)
    out = [0] * size
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            if i + j >= size:
                break
            out[i + j] = (out[i + j] + ai * bj) % modulus
    return out


def shift_coefficients(a: list[int], point: int, order: int, modulus: int) -> list[int]:
    """Hasse coefficients of a(point+z), without factorial divisions."""
    return [sum(a[i] * math.comb(i, j) * pow(point, i - j, modulus)
                for i in range(j, len(a))) % modulus
            for j in range(order)]


def series_inverse(a: list[int], order: int, modulus: int) -> list[int]:
    assert math.gcd(a[0], modulus) == 1
    inverse_constant = pow(a[0], -1, modulus)
    out = [inverse_constant]
    for degree in range(1, order):
        out.append((-inverse_constant * sum(a[i] * out[degree - i]
                                           for i in range(1, degree + 1)
                                           if i < len(a))) % modulus)
    return out


def reconstruct_hermite(jets: dict[int, list[int]], multiplicity: int, modulus: int) -> list[int]:
    """Polynomial CRT for equal node multiplicities over Z/modulus Z."""
    nodes = sorted(jets)
    dimension = len(nodes) * multiplicity
    out = [0] * dimension
    for t in nodes:
        other_factors = [1]
        for u in nodes:
            if u == t:
                continue
            assert math.gcd(t - u, modulus) == 1
            for _ in range(multiplicity):
                other_factors = poly_mul(other_factors, [-u, 1], modulus)
        local_other = shift_coefficients(other_factors, t, multiplicity, modulus)
        inverse_other = series_inverse(local_other, multiplicity, modulus)
        local_piece = poly_mul(jets[t], inverse_other, modulus, multiplicity)
        global_piece = shift_coefficients(local_piece, -t, multiplicity, modulus)
        component = poly_mul(other_factors, global_piece, modulus)
        for i, value in enumerate(component):
            out[i] = (out[i] + value) % modulus
    return out


def check_modular_hermite(rng: random.Random) -> dict:
    basis_checks = 0
    random_checks = 0
    configurations = []
    for n in range(7):
        for p, node_count in [(3, 2), (5, 3), (7, 4)]:
            modulus = p ** (n + 1)
            nodes = list(range(1, node_count + 1))
            for multiplicity in [p + 1, p + 2]:
                assert multiplicity > p > node_count
                dimension = node_count * multiplicity
                polynomials = []
                for degree in range(dimension):
                    a = [0] * dimension
                    a[degree] = 1
                    polynomials.append(("basis", a))
                for _ in range(8):
                    polynomials.append(("random", [rng.randrange(modulus) for _ in range(dimension)]))
                for kind, a in polynomials:
                    jets = {t: shift_coefficients(a, t, multiplicity, modulus) for t in nodes}
                    recovered = reconstruct_hermite(jets, multiplicity, modulus)
                    assert recovered == a, ("Hermite", n, p, node_count, multiplicity, kind)
                    if kind == "basis":
                        basis_checks += 1
                    else:
                        random_checks += 1
                configurations.append({
                    "n": n,
                    "p": p,
                    "node_count_Q": node_count,
                    "multiplicity_J": multiplicity,
                    "modulus": modulus,
                    "dimension_QJ": dimension,
                })
    return {
        "configurations": configurations,
        "configuration_count": len(configurations),
        "all_multiplicities_exceed_characteristic": True,
        "basis_reconstructions": basis_checks,
        "random_polynomial_reconstructions": random_checks,
        "total_reconstructions": basis_checks + random_checks,
        "status": "passed",
    }


def satisfying_count(n: int, formula: tuple[tuple[int, ...], ...]) -> int:
    count = 0
    for assignment in range(1 << n):
        satisfies = all(any(bool((assignment >> (abs(literal) - 1)) & 1) == (literal > 0)
                            for literal in clause)
                        for clause in formula)
        count += int(satisfies)
    return count


def all_clauses(n: int, max_width: int) -> list[tuple[int, ...]]:
    literals = tuple(range(1, n + 1)) + tuple(range(-1, -n - 1, -1))
    return [clause for width in range(min(max_width, len(literals)) + 1)
            for clause in itertools.combinations(literals, width)]


def check_sat_residues(rng: random.Random) -> dict:
    exhaustive_cnfs = 0
    selected_cnfs = 0
    residue_checks = 0
    observed_counts = set()

    def check_formula(n: int, formula: tuple[tuple[int, ...], ...]):
        nonlocal residue_checks
        count = satisfying_count(n, formula)
        observed_counts.add((n, count))
        for p in [3, 5, 7]:
            modulus = p ** (n + 1)
            assert modulus > (1 << n)
            residue = count % modulus
            assert (residue != 0) == (count > 0)
            assert residue == count
            residue_checks += 1

    # All subsets of all width-at-most-two canonical clauses for n<=2.
    # Empty clauses, empty formulas, and tautological clauses are included.
    for n in range(3):
        clauses = all_clauses(n, 2)
        for formula_mask in range(1 << len(clauses)):
            formula = tuple(clause for i, clause in enumerate(clauses) if formula_mask & (1 << i))
            check_formula(n, formula)
            exhaustive_cnfs += 1

    for n in range(3, 7):
        clauses = all_clauses(n, 3)
        explicit = [
            (),
            ((1,), (-1,)),
            tuple((i,) for i in range(1, n + 1)),
            ((1,),),
        ]
        for formula in explicit:
            check_formula(n, formula)
            selected_cnfs += 1
        for _ in range(100):
            formula = tuple(rng.choice(clauses) for _ in range(rng.randrange(13)))
            check_formula(n, formula)
            selected_cnfs += 1

    fixed_characteristic_controls = []
    for p in [3, 5, 7]:
        n = p.bit_length()
        # Forbid every assignment represented by an integer at least p.
        formula = tuple(tuple(-(i + 1) if (bad >> i) & 1 else (i + 1)
                              for i in range(n))
                        for bad in range(p, 1 << n))
        count = satisfying_count(n, formula)
        assert count == p and count % p == 0 and count % (p ** (n + 1)) != 0
        fixed_characteristic_controls.append({
            "p": p,
            "n": n,
            "count": count,
            "count_mod_p": count % p,
            "count_mod_p_power_n_plus_one": count % (p ** (n + 1)),
        })

    return {
        "exhaustive_cnfs_n_at_most_two": exhaustive_cnfs,
        "selected_cnfs_n_three_to_six": selected_cnfs,
        "total_cnfs": exhaustive_cnfs + selected_cnfs,
        "residue_checks": residue_checks,
        "observed_n_count_pairs": [list(pair) for pair in sorted(observed_counts)],
        "fixed_characteristic_negative_controls": fixed_characteristic_controls,
        "status": "passed",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).with_name("check_recovery_results.json"))
    args = parser.parse_args()
    rng = random.Random(SEED)
    result = {
        "status": "passed",
        "seed": SEED,
        "python_version": platform.python_version(),
        "arithmetic": "exact Python integers and explicitly specified residue rings",
        "single_subset_identity": check_single_subset(rng),
        "modular_hermite": check_modular_hermite(rng),
        "sat_count_residue": check_sat_residues(rng),
        "limitations": [
            "Finite supplemental checks are not a proof of the general algebraic identities.",
            "No spectral construction, incidence schedule, sparsification theorem, or complete SAT algorithm is tested.",
            "The SAT counts in the interface tests are computed by exhaustive search.",
            "The script does not verify an ETH refutation, the full proof, or novelty of the recovery identity.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    concise = {
        "status": result["status"],
        "output": str(args.output.resolve()),
        "single_subset_basis": result["single_subset_identity"]["exhaustive_multilinear_basis_checks"],
        "nonmultilinear_monomials": result["single_subset_identity"]["exhaustive_nonmultilinear_monomial_checks"],
        "random_x_dependent_families": result["single_subset_identity"]["independent_random_x_dependent_families"],
        "Hermite_reconstructions": result["modular_hermite"]["total_reconstructions"],
        "CNFs": result["sat_count_residue"]["total_cnfs"],
        "SAT_residue_checks": result["sat_count_residue"]["residue_checks"],
        "fixed_characteristic_negative_controls": len(result["sat_count_residue"]["fixed_characteristic_negative_controls"]),
    }
    print(json.dumps(concise, indent=2))


if __name__ == "__main__":
    main()
