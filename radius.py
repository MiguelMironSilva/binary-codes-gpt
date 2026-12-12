"""Verify that retaining any 366 of the 374 common words rules out size 445."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import sys

from count import components, image, symmetries
from packing import BITS, DATA, WORDS, REFERENCE, blockers, family, read_code, require

RADIUS = 8
LETTERS = 'abcdefghijklmnopq'


def read_proof(path, ref):
    """A letter per reference word toggles one bit to specify a 4- or 6-set."""
    groups = defaultdict(list)
    for line in path.read_text(encoding='ascii').splitlines():
        path_text, text = line.split()
        key = tuple(map(int, path_text.split(',')))
        require(len(text) == len(ref) and set(text) <= set(LETTERS), 'invalid cover')
        groups[key].append(text)
    return groups


def toggle_masks(ref, covers):
    """Bit j records that cover j uses this center. Every cover has 444 slots."""
    masks = defaultdict(int)
    for j, cover in enumerate(covers):
        for word, letter in zip(ref, cover):
            masks[word ^ BITS[ord(letter) - ord('a')]] |= 1 << j
    return masks


def small_unions(sets, cap):
    """Enumerate all unions of nonempty families from sets that fit in cap.

    All inputs have size >= 3 and cap <= 5. A new member must intersect the
    current union, otherwise the union has at least six elements.
    """
    require(cap <= 5, 'invalid union budget')
    incident = defaultdict(list)
    seen = set(sets)
    for group in seen:
        require(3 <= len(group) <= cap, 'invalid group size')
        for x in group:
            incident[x].append(group)
    pending = list(seen)
    while pending:
        group = pending.pop()
        yield group
        if len(group) < cap:
            for x in group:
                for other in incident[x]:
                    enlarged = group | other
                    if len(enlarged) <= cap and enlarged not in seen:
                        seen.add(enlarged)
                        pending.append(enlarged)


def check_leaf(candidates, missing, hits, centers, masks, all_covers):
    """For any possible extras, some *one* cover must contain all eligible words."""
    cap = RADIUS - len(missing)
    joint = all_covers
    optional = {}
    for x in candidates:
        extra = hits[x] - missing
        if len(extra) > cap:
            continue
        matches = 0
        for center in centers[x]:
            matches |= masks.get(center, 0)
        if len(extra) <= 2:
            joint &= matches
        else:
            optional[extra] = optional.get(extra, all_covers) & matches
    require(joint, 'no common cover for required choices')
    for union in small_unions(optional, cap):
        possible = joint
        for size in range(3, len(union) + 1):
            for sub in combinations(union, size):
                possible &= optional.get(frozenset(sub), joint)
        require(possible, 'uncovered group of optional choices')


def verify(path, only=None):
    ref = sorted(read_code(REFERENCE))
    require(len(ref) == 444, 'wrong reference size')
    fixed, slots = family()
    require(len(fixed) == 374, 'wrong family size')
    hits = {s: frozenset(v) for s, v in blockers(fixed).items()}
    others = sorted(set(WORDS) - set(ref))
    groups = read_proof(path, ref)
    centers = {s: tuple(s ^ b for b in BITS) for s in others}
    perms = symmetries(fixed, components(slots))

    # Base case. Every outside word conflicts with at most two common words.
    masks = toggle_masks(ref, groups[(0,)])
    require(len(groups[(0,)]) == 1, 'missing base cover')
    require(all(any(c in masks for c in centers[x]) for x in others if len(hits[x]) <= 2),
            'base case failed')

    # Descendants are recorded before their parent's default case. Every
    # child proves the case where its new word is present. Subsequent cases
    # are allowed to assume that word absent.
    children = defaultdict(list)
    for key in groups:
        if len(key) > 1:
            require(key[:-1] in groups, 'orphan case')
            children[key[:-1]].append(key[-1])

    def visit(key, admissible, missing):
        for y in children[key]:
            require(y in admissible and y not in key, 'invalid subcase')
            if len(missing | hits[y]) <= RADIUS:
                narrowed = {z for z in admissible if (z ^ y).bit_count() != 2}
                visit(key + (y,), narrowed, missing | hits[y])
            admissible.remove(y)
        covers = groups[key]
        require(covers, f'no certificate for case {key}')
        masks = toggle_masks(ref, covers)
        try:
            check_leaf(admissible, missing, hits, centers, masks, (1 << len(covers)) - 1)
        except ValueError as exc:
            raise ValueError(f'case {key} failed: {exc}') from exc

    # Relabel the entire code so a word with most conflicts is canonical.
    # This requires the common set to be preserved, even if ref itself moves.
    remaining = {x for x in others if len(hits[x]) >= 3}
    require(all(len(hits[x]) <= 5 for x in remaining), 'too many blockers')
    n = 0
    while remaining:
        w = min(remaining)
        orbit = {image(w, p) for p in perms}
        remaining.difference_update(orbit)
        if only and len(hits[w]) not in only:
            continue
        admissible = {x for x in others if len(hits[x]) <= len(hits[w])
                      and (x ^ w).bit_count() != 2}
        visit((w,), admissible, hits[w])
        n += 1
    return n


if __name__ == '__main__':
    cases = verify(Path(sys.argv[1]) if len(sys.argv) > 1 else DATA / 'radius-8.txt')
    print(f'Checked the base case and {cases} symmetry representatives.')
    print('Any code of size at least 445 must omit at least nine of the 374 common words.')
