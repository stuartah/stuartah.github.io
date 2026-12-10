#!/usr/bin/env python3
"""Reproduce the finite folding check used in the affine-input audit.

This enumerates every related pair in the specified small legitimate
tuple examples and tests the support identity and common representative.
It is a finite consistency check, not a substitute for the general proof.
Requires only Python's standard library. Run from any working directory.
"""

from itertools import combinations


def span(basis):
    result = {0}
    for vector in basis:
        result |= {element ^ vector for element in tuple(result)}
    return frozenset(result)


def add(first, second):
    return frozenset(x ^ y for x in first for y in second)


def mask(equation):
    return sum(1 << coordinate for coordinate in equation)


def subspaces(ambient, dimension):
    nonzero = sorted(ambient - {0})
    if dimension == 1:
        return [frozenset((0, vector)) for vector in nonzero]
    assert dimension == 2
    return sorted(
        {span((x, y)) for x, y in combinations(nonzero, 2)},
        key=lambda space: tuple(sorted(space)),
    )


def singled_out(space, equations):
    indices = 0
    for vector in space:
        for equation in equations:
            equation_mask = mask(equation)
            pattern = vector & equation_mask
            if pattern.bit_count() == 1:
                indices |= pattern
            elif pattern.bit_count() == 2:
                indices |= equation_mask ^ pattern
    return indices


def representative(space, equations, indices):
    generators = []
    for vector in sorted(space):
        if vector in span(generators):
            continue
        reduced = vector
        for equation in equations:
            equation_mask = mask(equation)
            if (
                indices & equation_mask != equation_mask
                and (reduced & equation_mask).bit_count() > 1
            ):
                reduced ^= equation_mask
        generators.append(reduced)
    return span(generators)


def main():
    total = 0
    examples = [
        ([(0, 1, 2)], [(0, 3, 4)]),
        ([(0, 1, 2), (5, 6, 7)], [(0, 1, 2), (5, 8, 9)]),
    ]
    for first_tuple, second_tuple in examples:
        first_side = span(mask(e) for e in first_tuple)
        second_side = span(mask(e) for e in second_tuple)
        first_ambient = span(1 << i for e in first_tuple for i in e)
        second_ambient = span(1 << i for e in second_tuple for i in e)
        for dimension in (1, 2):
            groups = []
            for equations, side, ambient in [
                (first_tuple, first_side, first_ambient),
                (second_tuple, second_side, second_ambient),
            ]:
                group = {}
                for space in subspaces(ambient, dimension):
                    if space & side != {0}:
                        continue
                    relation_key = add(add(space, first_side), second_side)
                    indices = singled_out(space, equations)
                    reduced = representative(space, equations, indices)
                    assert reduced & side == {0}
                    assert len(reduced) == len(space)
                    assert add(reduced, side) == add(space, side)
                    assert all(vector & ~indices == 0 for vector in reduced)
                    group.setdefault(relation_key, []).append(
                        (space, indices, reduced)
                    )
                groups.append(group)
            count = 0
            for key in groups[0].keys() & groups[1].keys():
                for space, indices, reduced in groups[0][key]:
                    for other_space, other_indices, other_reduced in groups[1][key]:
                        assert indices == other_indices
                        common_side = span(
                            mask(e)
                            for e in first_tuple
                            if mask(e) & ~indices == 0
                        )
                        supported_sum = frozenset(
                            vector
                            for vector in add(first_side, second_side)
                            if vector & ~indices == 0
                        )
                        assert supported_sum == common_side
                        assert add(reduced, common_side) == add(
                            other_reduced, common_side
                        )
                        assert add(reduced, second_side) == add(
                            other_space, second_side
                        )
                        count += 1
            total += count
            print(
                f"tuple length {len(first_tuple)}, ell {dimension}: "
                f"{count} related pairs"
            )
    assert total == 1908
    print(f"PASS: {total:,} related pairs checked")


if __name__ == "__main__":
    main()
