"""Check conditional packing bounds for all choices of four coordinate-group orbits."""
import json
from itertools import combinations

from count import components, image, symmetries
from packing import BITS, DATA, ROOT, blockers, family, read_code, require

SCALE = 1_000_000


def check_tree(node, words, limit):
    """Prove that any packing in words has size strictly below limit."""
    if isinstance(node, list):
        w, absent, present = node
        require(w in words, 'invalid branch word')
        check_tree(absent, words - {w}, limit)
        compatible = {s for s in words if (s ^ w).bit_count() >= 4}
        check_tree(present, compatible, limit - 1)
        return
    weights = {int(c): v for c, v in node.items()}
    require(all(type(v) is int and v > 0 for v in weights.values()), 'invalid weight')
    require(sum(weights.values()) < SCALE * limit, 'weight exceeds budget')
    for w in words:
        require(sum(weights.get(w ^ b, 0) for b in BITS) >= SCALE,
                f'undercovered word {w:017b}')


def verify():
    fixed, slots = family()
    permutations = symmetries(fixed, components(slots))
    orbits = sorted({tuple(sorted({image(w, p) for p in permutations})) for w in fixed})
    require(len(orbits) == 19 and len(fixed) == 374, 'unexpected orbit decomposition')
    owner = {w: 1 << i for i, group in enumerate(orbits) for w in group}
    require(sum(map(len, orbits)) == len(fixed) and owner.keys() == fixed,
            'orbits must partition the common words')
    # For each word, these orbits must be released before it can appear.
    needs = {w: sum({owner[b] for b in hits}) for w, hits in blockers(fixed).items()}
    seed = sorted(read_code(ROOT / 'results/search-444.txt'))
    require(len(seed) == 444 and fixed.issubset(seed), 'unexpected search seed')
    cases = {sum(1 << i for i in c) for c in combinations(range(19), 4)}
    total = len(cases)
    proofs = json.loads((DATA / 'orbit-covers.json').read_text())
    for mask, proof in proofs:
        require(0 <= mask < 1 << len(orbits), 'invalid orbit mask')
        allowed = {w for w, required in needs.items() if not required & ~mask}
        if isinstance(proof, str):
            require(len(proof) == len(seed) and set(proof) <= set('abcdefghijklmnopq'),
                    'bad clique encoding')
            centers = {w ^ BITS[ord(ch) - 97] for w, ch in zip(seed, proof)}
            require(all(any(w ^ b in centers for b in BITS) for w in allowed),
                    'missing clique coverage')
        else:
            check_tree(proof, allowed, 445)
        cases = {case for case in cases if case & ~mask}
    require(not cases, f'{len(cases)} missing cases')
    return total, len(proofs)


if __name__ == '__main__':
    n, proofs = verify()
    print(f'Checked {n} four-orbit choices using {proofs} certificates.')
    print('Reaching 445 requires omitting common words from at least five orbits.')
