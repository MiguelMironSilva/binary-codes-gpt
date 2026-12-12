# Binary codes of length 17, distance 4, weight 5

The bounds established here are **444 ≤ A(17,4,5) ≤ 472**.
The exact value remains open in the sources checked. This search matched 444.

[Milshtein's paper](https://doi.org/10.1007/s12095-022-00611-5) gives the lower bound.
The [reference code](https://aeb.win.tue.nl/codes/cwc/d4/a17.4.5.444) comes from
[Brouwer's table](https://aeb.win.tue.nl/codes/Andw.html#d4), with comment lines removed.
[Challenge and bounds](https://solveopenproblems.com/p/binary-constant-weight-17-4-5).

Each word is a five-element set of coordinates. Two such sets may share at most
three positions. Each uses five distinct four-subsets, so there can be at most
C(17,4)/5 = 476 words.

## Global upper bound of 472

[The proof](upper-bound.md) rules out a maximal packing with 5, 10 or 15
uncovered four-sets. Its key observation is that two points occurring in
four or eight uncovered sets each cannot occur together in any of them.
The proof uses the published nonexistence of S(4,5,17). It also identifies
the only possible pattern of 20 uncovered four-sets if 472 is attainable.
This argument has not been peer reviewed.

### Earlier argument excluding 474 and 475

The counting bound above is not attained: 476 words would form a Steiner
system S(4,5,17), which [Östergård and Pottonen ruled out](https://pottonen.kapsi.fi/nonexistence.pdf).
The following argument excludes 474 and 475 without a new solver run.

Suppose there are 474 or 475 blocks (codewords), and let L be the family of
uncovered 4-sets. Then |L| is 10 or 5, respectively. For a fixed triple,
pair, or point, its degree in L (the number of members containing it) is
divisible by 2, 3, or 4, respectively. Indeed, the total number of 4-sets
containing it is 14, 105, or 560, respectively, and each block containing it
covers 2, 3, or 4 of those 4-sets, without overlap.

1. Some point x has degree four in L. Otherwise every used point has
   degree at least eight. With at most 40 point incidences, at most five
   points would be used, on which no point can belong to eight distinct 4-sets.
2. Remove x from its four 4-sets. The resulting four triples have even pair
   degrees, so they are all the triples on a four-point set T. To see this,
   start with abc. The remaining triples must separately cover ab, ac, and
   bc, and none of their third points can be in abc. Parity at each pair
   involving one of a, b, c and a new point forces all three new points to
   coincide.
3. Some point u in T also has degree four in L. Otherwise x and T would
   account for at least 36 point incidences. This is impossible for |L| = 5,
   and for |L| = 10 it leaves at most four incidences outside {x} ∪ T, hence
   at most one additional point. On six points (padding if needed), the
   complements of the ten 4-sets would form a graph with ten edges and an
   even number of edges in every triangle, by triple parity in L. Fixing
   one vertex, this parity condition forces the graph to be the complete
   bipartite graph between its neighbors and the remaining vertices. Such
   a graph has at most nine edges on six vertices, a contradiction.
4. The point u belongs to three 4-sets through x and exactly one not through x.
   For each other point v in T, the pair {u,v} already occurs in two 4-sets
   through x. Divisibility by three forces the remaining 4-set through u to
   contain all of T, so it is T itself. All five 4-sets in {x} ∪ T are
   therefore uncovered, and that 5-set can be added as a block.

Thus a packing of size 474 extends to 475 and then to 476, and a packing
of size 475 extends directly to 476. Since 476 is impossible, this earlier
argument gives an upper bound of 473. This does not establish the exact value.

## Verify the results

Run from the repository root with Python 3.10 or newer. No packages are required.

```sh
python3 packing.py
python3 count.py
python3 radius.py
python3 orbit_check.py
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

* The resumed search uses the saved 444-word code and the 19 orbits of the
  374 common words under the 24 coordinate symmetries. It allows arbitrary
  replacements inside any four orbits and of all 70 other words. Replacement
  words need not respect any symmetry. All 3,876 choices have maximum 444.

### Checking the orbit result

In `data/orbit-covers.json` each row pairs a bit mask of released orbits
with a proof. Orbits are sorted lexicographically as tuples of increasing
integers. The unreleased common words must be present. A proof also covers
any subset of its released orbits.

For 118 rows a string selects one clique per sorted word in
`results/search-444.txt`, using the letter convention above. For the three
remaining rows, a list branches on absence or presence of one word. A
dictionary gives clique centers and weights in millionths. Each candidate
must receive total weight at least one. A clique contributes at most one
selected word, so the sum of the weights bounds the packing size. The
checker uses integer arithmetic throughout and checks all branches and
all choices of four orbits.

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

Any improvement must omit at least nine of the 374 common words, spanning at least five orbits.
