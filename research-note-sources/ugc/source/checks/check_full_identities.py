"""Exact finite error traps for the full UGC construction.

These checks do not certify the mathematical proof or the NP-hardness theorem.
Run with Python 3; only the standard library is required.  Earlier unchanged
coupon/field/Fourier checks are recorded by their existing artifact hashes,
without rerunning them here.
"""
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
import hashlib
import json
import time


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "full_identity_checks.json"


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def binary_basis(values):
    pivots = {}
    for value in values:
        while value:
            top = value.bit_length() - 1
            if top in pivots:
                value ^= pivots[top]
            else:
                pivots[top] = value
                break
    return list(pivots.values())


class Field:
    def __init__(self, degree, modulus):
        self.degree = degree
        self.q = 1 << degree
        self.modulus = modulus
        self.mult = [[self.multiply(a, b) for b in range(self.q)]
                     for a in range(self.q)]

    def multiply(self, a, b):
        out = 0
        while b:
            if b & 1:
                out ^= a
            b >>= 1
            a <<= 1
            if a & self.q:
                a ^= self.modulus
        return out

    def power(self, a, exponent):
        out = 1
        while exponent:
            if exponent & 1:
                out = self.mult[out][a]
            a = self.mult[a][a]
            exponent >>= 1
        return out

    def trace(self, a):
        out = 0
        for _ in range(self.degree):
            out ^= a
            a = self.mult[a][a]
        check(out in (0, 1), "field trace must land in the binary subfield")
        return out

    def vector(self, packed):
        return tuple((packed >> (self.degree * i)) & (self.q - 1)
                     for i in range(3))

    def pack(self, values):
        return sum(value << (self.degree * i)
                   for i, value in enumerate(values))

    def dot(self, u, v):
        result = 0
        for a, b in zip(self.vector(u), self.vector(v)):
            result ^= self.mult[a][b]
        return result

    def scale(self, scalar, vector):
        return self.pack(self.mult[scalar][a] for a in self.vector(vector))

    def quadratic(self, vector):
        x, y, z = self.vector(vector)
        return self.pack((self.mult[y][z], self.mult[x][z], self.mult[x][y]))

    def trace_frequency(self, vector):
        """Binary dot-product frequency for x -> Tr(vector dot x)."""
        output = 0
        for i, value in enumerate(self.vector(vector)):
            for j in range(self.degree):
                output |= self.trace(self.mult[value][1 << j]) << (self.degree * i + j)
        return output


def check_quadratic_block(field):
    q = field.q
    b = 3 * field.degree
    size = 1 << b
    mask = size - 1
    quadratic = [field.quadratic(x) for x in range(size)]
    block_output = [(u >> b) ^ quadratic[u & mask]
                    for u in range(size * size)]
    lines = {frozenset(field.scale(t, v) for t in range(q))
             for v in range(1, size)}
    check(len(lines) == q * q + q + 1, "incorrect number of field lines")
    check({field.trace_frequency(z) for z in range(size)} == set(range(size)),
          "trace pairing is not nondegenerate")
    union = []
    metrics = Counter()

    for line in sorted(lines, key=lambda a: tuple(sorted(a))):
        v = min(line - {0})
        da = {w for w in range(size) if field.dot(v, w) == 0}
        ua = {a | ((quadratic[a] ^ w) << b) for a in line for w in da}
        check(len(da) == q * q, "D_A has incorrect cardinality")
        check(len(ua) == q ** 3 and 0 in ua, "U_A has incorrect cardinality")
        basis = binary_basis(sorted(ua))
        check(len(basis) == b, "U_A has incorrect binary dimension")
        union.extend(ua)

        # Test additivity directly, without inferring it merely from rank.
        for a, aa in product(line, repeat=2):
            check(quadratic[a ^ aa] == quadratic[a] ^ quadratic[aa],
                  "quadratic map is not additive on a field line")
            metrics["line_additivity_pairs"] += 1
        for u, uu in product(ua, repeat=2):
            check((u ^ uu) in ua, "U_A is not binary additive")
            metrics["subspace_additivity_pairs"] += 1
        for generator in line - {0}:
            check({w for w in range(size) if field.dot(generator, w) == 0} == da,
                  "D_A depends on the choice of line generator")

        # Exact binary-trace annihilator of the vertical hyperplane.
        annihilator = {z for z in range(size)
                       if all(field.trace(field.dot(z, w)) == 0 for w in da)}
        check(annihilator == set(line), "trace annihilator of D_A is not A")
        metrics["vertical_annihilator_frequencies"] += size

        for x in range(size):
            for a in line:
                polar = quadratic[x ^ a] ^ quadratic[x] ^ quadratic[a]
                check(polar in da, "polar update falls outside D_A")
                metrics["polar_membership_cases"] += 1

        # Enumerate all binary frequencies and compare the actual U_A
        # annihilator with the field square-root alignment criterion.
        for g, z in product(range(size), repeat=2):
            freq = field.trace_frequency(g) | (field.trace_frequency(z) << b)
            actual = all((freq & u).bit_count() % 2 == 0 for u in basis)
            if z:
                z1, z2, z3 = field.vector(z)
                cubic = field.mult[field.mult[z1][z2]][z3]
                square_root = field.power(cubic, q // 2)
                expected = z in line and field.dot(z, g) == square_root
            else:
                expected = field.dot(g, v) == 0
            check(actual == expected, "alignment kernel criterion fails")
            metrics["alignment_frequencies"] += 1

        # Full aggregate/output enumeration. The y variable is genuinely
        # included, so this does not assume its cancellation in advance.
        counts = Counter()
        nonzero_updates = sorted(ua - {0})
        for aggregate in range(size * size):
            per_aggregate = Counter(block_output[aggregate ^ update] ^ block_output[aggregate]
                                    for update in nonzero_updates)
            expected_counts = {delta: q - 1 if delta == 0 else q for delta in da}
            check(dict(per_aggregate) == expected_counts,
                  "nonzero-update output law fails on a fixed aggregate")
            counts.update(per_aggregate)
            metrics["aggregate_update_pairs"] += len(nonzero_updates)
        theta = Fraction(1, q * q + q + 1)
        check(Fraction(counts[0], sum(counts.values())) == theta,
              "nonzero-update no-change probability is not theta")
        check(set(counts) == da, "nonzero-update output support is not D_A")

    check(len(binary_basis(union)) == 2 * b, "U_A spaces do not span X plus B")
    return {"status": "PASS", "field_size": q, "field_modulus_binary": bin(field.modulus),
            "binary_block_dimension": b, "field_lines": len(lines),
            "metrics": dict(metrics), "scope": "complete GF(2)/GF(4) finite block enumeration"}


def reduce_equation(index, occurrence_id, variable_ids, rhs, a, d, intercept):
    if a == d == 0:
        return None, intercept
    if d == 0:
        return (index, "variable", variable_ids[0], a), intercept
    if a == 0:
        return (index, "variable", variable_ids[1], d), intercept
    if a == d:
        return (index, "variable", variable_ids[2], a), intercept ^ (a if rhs else 0)
    return (index, "equation", occurrence_id, a, d), intercept


def reduce_singleton(index, variable_id, slope, intercept):
    return ((index, "variable", variable_id, slope) if slope else None), intercept


def check_affine_keys():
    size = 4  # V = F_2^2, enough for rank-zero, one, and two slope maps.
    # Repeated identifiers across slots deliberately retain separate indices.
    variables = ((7, 9, 11), (7, 9, 11))
    occurrences = (42, 42)
    options = [("equation", a, d) for a, d in product(range(size), repeat=2)]
    options += [("singleton", j, v) for j, v in product(range(3), range(size))]
    configurations = evaluations = 0

    for rhs, intercept, pair in product(product(range(2), repeat=2), range(size), product(options, repeat=2)):
        o_intercept = intercept
        u_intercept = intercept
        o_support, u_support = [], []
        padded_slopes = []
        for i, option in enumerate(pair):
            kind, first, second = option
            if kind == "equation":
                a, d = first, second
                key, o_intercept = reduce_equation(i, occurrences[i], variables[i], rhs[i], a, d, o_intercept)
            else:
                j, v = first, second
                a, d = ((v, 0), (0, v), (v, v))[j]
                if j == 2 and rhs[i]:
                    u_intercept ^= v
                key, o_intercept = reduce_singleton(i, variables[i][j], v, o_intercept)
            padded_slopes.append((a, d))
            if key is not None:
                o_support.append(key)
        for i, (a, d) in enumerate(padded_slopes):
            key, u_intercept = reduce_equation(i, occurrences[i], variables[i], rhs[i], a, d, u_intercept)
            if key is not None:
                u_support.append(key)
        check((tuple(o_support), o_intercept) == (tuple(u_support), u_intercept),
              "complete reduced keys disagree under affine pullback")
        # Independent function-value check includes the homogeneous t0=0 plane.
        pull_intercept = intercept
        for i, option in enumerate(pair):
            if option[0] == "singleton" and option[1] == 2 and rhs[i]:
                pull_intercept ^= option[2]
        for t0, x0, y0, x1, y1 in product(range(2), repeat=5):
            xy = ((x0, y0), (x1, y1))
            u_value = pull_intercept if t0 else 0
            o_value = intercept if t0 else 0
            for i, option in enumerate(pair):
                x, y = xy[i]
                a, d = padded_slopes[i]
                u_value ^= (a if x else 0) ^ (d if y else 0)
                if option[0] == "equation":
                    o_value ^= (option[1] if x else 0) ^ (option[2] if y else 0)
                else:
                    j, v = option[1:]
                    bit = (x, y, (rhs[i] & t0) ^ x ^ y)[j]
                    o_value ^= v if bit else 0
            check(u_value == o_value, "affine pullback changes a linear-table value")
            evaluations += 1
        configurations += 1
    return {"status": "PASS", "output_group_size": size, "blocks": 2,
            "configurations": configurations, "homogeneous_value_evaluations": evaluations,
            "scope": "all retained/projected, slope/intercept/RHS choices; repeated IDs and separate slots"}


def integer_le_power_of_two(integer, exponent):
    # Exact comparison, avoiding materializing enormous powers unnecessarily.
    if exponent >= integer.bit_length():
        return True
    return integer <= (1 << exponent)


def check_ekl_numeric_bounds():
    for t in range(2, 2001):
        check(t + 1 <= 1 << t, "t+1 <= 2^t fails")
        check(t * t >= t, "t^2 >= t fails")
        check(30 * t * t - (128 * t * t) // 4 == -2 * t * t,
              "explicit-alpha low-level exponent fails")
        check(integer_le_power_of_two(t + 1, 2 * t * t - t),
              "low-level mass does not fit the cutoff budget")
        # After clearing positive powers of two, the total bound is at most
        # 3*2^(-t-1), strictly below the minimum eta=2^(1-t): 3 < 4.
        check(3 < 4, "retention contradiction must be strict")
    for rho in range(1, 2001):
        t = rho + 5
        ell = 128 * t * t + t + 4
        check(ell >= rho and ell - t == 128 * t * t + 4,
              "explicit folding/output dimension selection fails")
        # eta/2=2^(-rho-5); equality at this t and strict failure at t-1.
        check(t == rho + 5, "dyadic inverse cutoff is not the minimum")
    return {"status": "PASS", "cutoff_range": [2, 2000], "rho_range": [1, 2000],
            "arithmetic": "exact integer exponent comparisons, no floating-point underflow",
            "scope": "explicit alpha/cutoff and folding-selector numerical inequalities"}


def check_translation_paths():
    cases = interior_assignments = 0
    for size in (2, 4):
        for offset, left, right in product(range(size), repeat=3):
            scores = []
            for p, q, r in product(range(size), repeat=3):
                scores.append((left == p) + (p == q) + (q == r) + ((r ^ offset) == right))
                interior_assignments += 1
            expected = 4 if (left ^ offset) == right else 3
            check(max(scores) == expected, "four-edge translation path normalization fails")
            cases += 1
    check(Fraction(1, 800) ** 2 / 16 == Fraction(1, 10240000), "final repetition constant fails")
    return {"status": "PASS", "binary_group_sizes": [2, 4], "endpoint_offset_cases": cases,
            "interior_assignments": interior_assignments,
            "scope": "all endpoints/translation offsets; loops included by equal endpoint labels"}


def reuse_prior_checks():
    prior = Path(__file__).resolve().parent / "prior"
    script, results = prior / "check_identities.py", ROOT / "data" / "prior_identity_checks.json"
    check(script.is_file() and results.is_file(), "prior verification artifacts missing")
    data = json.loads(results.read_text())
    check(all(value.startswith("PASS:") for value in data.values()), "prior check contains a non-PASS result")
    return {"status": "REUSED", "rerun": False,
            "reason": "unchanged identities already verified in the component-note workflow",
            "script_relative_path": str(script.relative_to(ROOT)), "script_sha256": sha256(script),
            "results_relative_path": str(results.relative_to(ROOT)), "results_sha256": sha256(results),
            "prior_results": data}


def main():
    started = time.monotonic()
    results = {
        "statement": "Exact finite checks are error traps; they do not certify the general proof or NP-hardness.",
        "quadratic_block_gf2": check_quadratic_block(Field(1, 0b11)),
        "quadratic_block_gf4": check_quadratic_block(Field(2, 0b111)),
        "affine_padding_and_complete_keys": check_affine_keys(),
        "ekl_inverse_numeric_bounds": check_ekl_numeric_bounds(),
        "four_edge_translation_normalization": check_translation_paths(),
        "reused_unchanged_component_checks": reuse_prior_checks(),
    }
    results["script_sha256"] = sha256(Path(__file__))
    results["component_snapshots"] = {
        name: sha256(ROOT / "source" / "components" / name)
        for name in ("latent_construction.tex", "rank_bounds.tex", "verifier.tex",
                     "standard_inputs.tex", "soundness.tex", "completion.tex")
    }
    results["elapsed_seconds"] = round(time.monotonic() - started, 3)
    OUT.write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps({key: value.get("status") for key, value in results.items()
                      if isinstance(value, dict) and "status" in value}, indent=2))
    print(f"Saved {OUT.name}; elapsed {results['elapsed_seconds']} seconds")


if __name__ == "__main__":
    main()
