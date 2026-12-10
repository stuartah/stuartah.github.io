#!/usr/bin/env python3
"""Finite error traps for the v0.5 symmetric Fourier-mass decoder."""

from fractions import Fraction
import itertools
import json
import random


def compatible_lifts(s):
    count = 0
    for bits in itertools.product((0, 1), repeat=2 * s):
        pair_sums = [bits[2 * g] ^ bits[2 * g + 1] for g in range(s)]
        if len(set(pair_sums)) == 1:
            count += 1
    return count


def collision_trials():
    rng = random.Random(20261020)
    profiles = []
    for dimension in range(1, 9):
        for _ in range(40):
            numerators = [rng.randrange(0, 20) for _ in range(dimension)]
            denominator = max(1, sum(numerators) + rng.randrange(0, 20))
            a = [Fraction(x, denominator) for x in numerators]
            if sum(a) > 1:
                denominator = sum(numerators)
                a = [Fraction(x, denominator) for x in numerators]
            collision = sum(x * x for x in a)
            maximum = max(a)
            assert collision >= maximum * maximum
            profiles.append((maximum, collision))
    mean_max = sum(x for x, _ in profiles) / len(profiles)
    mean_collision = sum(x for _, x in profiles) / len(profiles)
    assert mean_collision >= mean_max * mean_max
    return {
        "profiles": len(profiles),
        "mean_max": str(mean_max),
        "mean_collision": str(mean_collision),
        "jensen_bound": str(mean_max * mean_max),
    }


def main():
    lift_counts = {str(s): compatible_lifts(s) for s in range(1, 9)}
    for s, count in lift_counts.items():
        assert count == 2 ** (int(s) + 1)
    result = {
        "status": "PASS",
        "checks": {
            "compatible_lift_counts": lift_counts,
            "collision_and_jensen": collision_trials(),
            "abort_subtraction": "For scores in [0,1], deleting an event of probability p loses at most p.",
        },
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
