"""Operations on supports and exact clique covers for A(17,4,5)."""
from collections import Counter
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
BITS = tuple(1 << i for i in range(17))
WORDS = tuple(sorted(map(sum, combinations(BITS, 5))))
REFERENCE = DATA / 'milshtein-444.txt'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_masks(path):
    rows = Path(path).read_text(encoding='ascii').splitlines()
    require(rows and all(len(row) == 17 and set(row) <= {'0', '1'} for row in rows),
            f'{path} must contain 17 binary digits per line')
    masks = {int(row, 2) for row in rows}
    require(len(masks) == len(rows), f'duplicate row in {path}')
    return masks


def check_code(words):
    """Direct distance test, independent of all certificate machinery."""
    require(len(words) > 0 and all(0 <= w < 2**17 and w.bit_count() == 5 for w in words),
            'expected length 17, weight 5')
    require(len(set(words)) == len(words), 'duplicate codeword')
    return min(((u ^ v).bit_count() for u, v in combinations(words, 2)), default=17)


def read_code(path):
    words = read_masks(path)
    require(check_code(words) >= 4, 'two codewords have distance below four')
    return words


def degrees(words):
    """A coordinate permutation preserves the multiset of column weights."""
    return sorted(sum(bool(s & bit) for s in words) for bit in BITS)


def neighbors(s):
    for one in BITS:
        if one & s:
            for zero in BITS:
                if not zero & s:
                    yield s ^ one ^ zero


def blockers(fixed):
    hits = {s: set() for s in WORDS}
    for w in fixed:
        for v in neighbors(w):
            hits[v].add(w)
    return hits


def cover(path, reference):
    """Check all potential words and return the domains for equality."""
    rows = read_masks(path)
    require(all(m.bit_count() in {4, 5, 6} for m in rows), 'unrecognized row')
    pins = {s for s in rows if s.bit_count() == 5}
    centers = rows - pins
    require(pins <= reference, 'fixed word absent from reference')
    require(len(rows) == len(reference), 'cover must match the reference size')
    excluded = pins | {s for w in pins for s in neighbors(w)}
    domains = {c: set() for c in centers}
    for s in WORDS:
        if s in excluded:
            continue
        memberships = [s ^ bit for bit in BITS if s ^ bit in centers]
        require(memberships, f'uncovered candidate {s:017b}')
        # A word in two cliques wastes a slot, so it cannot occur at equality.
        if len(memberships) == 1:
            domains[memberships[0]].add(s)
    require(all(len(v & reference) == 1 for v in domains.values()), 'witness mismatch')
    return pins, domains


def prune(domains):
    """Remove choices that cannot coexist with any option in another slot."""
    choices = {k: v.copy() for k, v in domains.items()}
    while True:
        changed = False
        for k, options in choices.items():
            for s in tuple(options):
                if any(all((s ^ w).bit_count() < 4 for w in other)
                       for j, other in choices.items() if j != k):
                    options.remove(s)
                    changed = True
            require(options, 'an equality slot became empty')
        if not changed:
            return choices


def family():
    """Equality family for the 165 fixed words, including the input code."""
    ref = read_code(REFERENCE)
    pins, domains = cover(DATA / 'cover-165.txt', ref)
    domains = prune(domains)
    fixed = pins | {next(iter(g)) for g in domains.values() if len(g) == 1}
    return fixed, [g for g in domains.values() if len(g) > 1]


def main():
    import sys
    for name in sys.argv[1:] or [REFERENCE, ROOT / 'results/search-444.txt']:
        code = read_code(name)
        print(f'{Path(name).name}  size {len(code)}, minimum distance {check_code(code)}')
    ref = read_code(REFERENCE)
    for k in [142, 165]:
        pins, slots = cover(DATA / f'cover-{k}.txt', ref)
        require(len(pins) == k, 'wrong fixed set size')
        hist = Counter(s.bit_count() for s in slots)
        print(f'{k} fixed + {hist[4]} four-set cliques + {hist[6]} six-set cliques'
              f' = {k + len(slots)}. Checked all {len(WORDS)} words.')


if __name__ == '__main__':
    main()
