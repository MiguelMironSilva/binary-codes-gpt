"""Count optimal completions of cover-165 and quotient by coordinate permutations."""
from collections import Counter
from functools import cache
from itertools import combinations
from math import prod

from packing import BITS, family, require


def indices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def components(slots):
    """Separate groups of slots with no conflicts crossing between them."""
    edges = [set() for _ in slots]
    for i, j in combinations(range(len(slots)), 2):
        if any((a ^ b).bit_count() < 4 for a in slots[i] for b in slots[j]):
            edges[i].add(j)
            edges[j].add(i)
    todo = set(range(len(slots)))
    result = []
    while todo:
        group = {todo.pop()}
        stack = list(group)
        while stack:
            new = edges[stack.pop()] & todo
            todo.difference_update(new)
            group.update(new)
            stack.extend(new)
        result.append([slots[i] for i in sorted(group)])
    return sorted(result, key=len)


def image(word, permutation):
    return sum(1 << permutation[i] for i in indices(word))


def embeddings(fixed, possible):
    """Exhaustively enumerate injections taking every fixed word to a possible one.

    Map the coordinates in an order that completes dense sets of words early.
    For each new coordinate, intersect the extension lists of all the four-sets
    which must form an allowed word with its image.
    """
    extensions = [0] * (1 << 17)
    for word in possible:
        for i in indices(word):
            extensions[word ^ (1 << i)] |= 1 << i
    order, constraints = [], []
    assigned = 0
    while len(order) < 17:
        def score(i):
            counts = Counter((w & assigned).bit_count() for w in fixed if w & BITS[i])
            return tuple(counts[k] for k in reversed(range(5)))

        i = max((i for i in range(17) if not assigned & BITS[i]), key=score)
        order.append(i)
        constraints.append([tuple(indices(w ^ BITS[i])) for w in fixed
                            if w & BITS[i] and (w & assigned).bit_count() == 4])
        assigned |= BITS[i]

    mapped = [0] * 17

    def extend(depth, free):
        if depth == 17:
            yield tuple(x.bit_length() - 1 for x in mapped)
            return
        allowed = free
        for i, j, k, l in constraints[depth]:
            allowed &= extensions[mapped[i] | mapped[j] | mapped[k] | mapped[l]]
            if not allowed:
                return
        for v in indices(allowed):
            mapped[order[depth]] = BITS[v]
            yield from extend(depth + 1, free ^ BITS[v])

    yield from extend(0, (1 << 17) - 1)


def symmetries(fixed, parts):
    possible = fixed.union(*(slot for part in parts for slot in part))
    perms = list(embeddings(fixed, possible))
    # To justify Burnside, each surviving injection must preserve the family.
    # Coordinate permutations preserve Hamming distances automatically.
    for p in perms:
        require({image(x, p) for x in fixed} == fixed, 'fixed words not preserved')
        for part in parts:
            words = set().union(*part)
            require({image(x, p) for x in words} == words, 'component not preserved')
    return perms


def order_of(p):
    identity = tuple(range(17))
    q, order = p, 1
    while q != identity:
        q = tuple(p[i] for i in q)
        order += 1
    return order


def fixed_count(slots, p):
    """Count selections invariant under p as exact covers by whole word orbits."""
    slot_of = {w: i for i, group in enumerate(slots) for w in group}
    remaining = set(slot_of)
    orbits = []
    fills = []
    options = [0] * len(slots)
    while remaining:
        start = min(remaining)
        orbit = set()
        w = start
        while w not in orbit:
            orbit.add(w)
            w = image(w, p)
        remaining -= orbit
        if any((a ^ b).bit_count() < 4 for a, b in combinations(orbit, 2)):
            continue
        touched = {slot_of[x] for x in orbit}
        require(len(touched) == len(orbit), 'compatible words share a clique')
        for i in touched:
            options[i] |= 1 << len(orbits)
        orbits.append(orbit)
        fills.append(sum(1 << i for i in touched))

    # An orbit conflicts with itself. Every orbit touching an already filled
    # slot is therefore removed, including other choices in that same slot.
    conflicts = [sum(1 << j for j, b in enumerate(orbits)
                     if any((u ^ v).bit_count() < 4 for u in a for v in b))
                 for a in orbits]

    @cache
    def visit(empty, available):
        if not empty:
            return 1
        best = None
        for i in indices(empty):
            choices = options[i] & available
            if not choices:
                return 0
            if choices.bit_count() == 1:
                selected = choices
                break
            score = (choices.bit_count(),
                     -sum((conflicts[j] & available).bit_count() for j in indices(choices)))
            if best is None or score < best:
                best, selected = score, choices
        return sum(visit(empty ^ fills[j], available & ~conflicts[j])
                   for j in indices(selected))

    result = visit((1 << len(slots)) - 1, (1 << len(orbits)) - 1)
    visit.cache_clear()
    return result


def classify():
    fixed, slots = family()
    parts = components(slots)
    perms = symmetries(fixed, parts)
    counts = Counter((order_of(p), tuple(fixed_count(part, p) for part in parts))
                     for p in perms)
    labelled = sum(freq * prod(t) for (order, t), freq in counts.items() if order == 1)
    inequivalent, remainder = divmod(sum(freq * prod(t) for (_, t), freq in counts.items()),
                                    len(perms))
    require(remainder == 0, 'nonintegral Burnside count')
    return labelled, inequivalent, counts


if __name__ == '__main__':
    labelled, inequivalent, counts = classify()
    print('Order   Permutations   Fixed selections per component')
    for (order, sizes), freq in sorted(counts.items()):
        print(f'{order:5}   {freq:12}   {sizes}')
    print(f'{labelled:,} labelled completions and {inequivalent:,} permutation classes')
