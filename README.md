# Binary codes of length 17, distance 4, weight 5

The available bounds on 12 December 2026 were **444 ≤ A(17,4,5) ≤ 476**.
The exact value remains open in the sources checked. This search matched 444.

[Milshtein's paper](https://doi.org/10.1007/s12095-022-00611-5) gives the lower bound.
The [reference code](https://aeb.win.tue.nl/codes/cwc/d4/a17.4.5.444) comes from
[Brouwer's table](https://aeb.win.tue.nl/codes/Andw.html#d4), with comment lines removed.
[Challenge and bounds](https://solveopenproblems.com/p/binary-constant-weight-17-4-5).

Each word is a five-element set of coordinates. Two such sets may share at most
three positions. Each uses five distinct four-subsets, so there can be at most
C(17,4)/5 = 476 words.

## Verify the results

Run from the repository root with Python 3.10 or newer. No packages are required.

```sh
python3 packing.py
python3 count.py
python3 radius.py
```

* The two covers certify **conditional** maxima of 444. In each file weight-five rows
  are required words. Each remaining row specifies a clique of words one bit away
  from it. Each clique can supply at most one word. The checker verifies coverage
  of every compatible candidate among all 6,188 words. One certificate fixes
  142 words, the other 165.
* For the 165-word certificate, equality requires using every clique exactly once.
  After removing incompatible choices, 374 words are forced. The remaining slots
  form two independent components with 231,577 and 43,466,881 choices. This yields
  **10,065,929,901,337 labelled completions**. The counting program enumerates
  every coordinate permutation mapping the forced set into the possible words,
  checks that the 24 surviving permutations preserve the family, and uses Burnside's
  lemma to count **419,413,799,724 classes** under coordinate permutations.
* A separate certificate rules out size 445 or larger if any 366 of those 374 words
  are retained. For any possible improvement, pick a word that conflicts with the
  most forced words. The checker uses symmetry to reduce to 224 representatives
  plus a base case. A comma-separated prefix gives required words as integers.
  Each subsequent letter a through q toggles a bit (least significant first)
  of the corresponding numerically sorted reference word to define a clique.
  Subcases test presence before absence. For each allowed union of omitted words
  the checker requires a single cover of all eligible choices.

These computational results are restricted to the stated families and have
not been peer reviewed. They do not establish global optimality.

## Search checkpoint

The C++ search makes exchanges anywhere in the code. It ejects conflicting
words, discourages immediate reversals, and periodically restarts from the seed.
The 100-million-move run replaced 35 reference words and matched the record.
The result is in `results/search-444.txt`. To reproduce it, choose a fresh output path.

```sh
g++ -std=c++17 -O3 search.cpp -o search
./search data/milshtein-444.txt candidate.txt 100000000 170405
python3 packing.py candidate.txt
```

For future work, target changes that remove at least nine of the 374 forced words.
