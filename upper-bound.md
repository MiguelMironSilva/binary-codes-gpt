# Why a 473-word code cannot exist

Write each codeword as a five-point block. A packing is a set of blocks in
which no four points occur together twice. Its **leave** L consists of the
four-sets in no block. Write d(S) for the number of leave members containing S.

Suppose there is a packing with at least 473 blocks. Enlarge it until no
further block can be added. There are at most 476 blocks by counting four-sets.
Equality would give a Steiner system S(4,5,17), which
[Östergård and Pottonen ruled out](https://pottonen.kapsi.fi/nonexistence.pdf).
Thus L has 5, 10 or 15 members, and no five points have all their four-sets
in L.

For a point, pair or triple, the degree is divisible by 4, 3 or 2, respectively.
The total numbers of four-sets containing them are 560, 105 and 14, and each
block through them removes 4, 3 and 2, respectively.

## Two points of small positive degree cannot occur together

Call points of degree 4 or 8 low, and points of degree at least 12 high.
Ignore unused points. Suppose low points x and y occur together. Their pair
degree must be 3 or 6. On the other points, draw an edge ab for each
four-set xyab in L. Each vertex has even graph degree by triple parity.

* **Three edges.** They form a triangle abc. Suppose xabc is absent from L.
  The pair xa already occurs twice with y. It cannot occur just once more,
  because parity of the triples xab and xac would force that one additional
  four-set to be xabc. Pair divisibility therefore forces at least four more
  occurrences of xa. The same holds for xb and xc. The at most five remaining
  four-sets through x can supply at most ten of these twelve required
  incidences, since each contains at most two of a,b,c. Thus xabc belongs
  to L, and by symmetry so does yabc.
* **Six edges.** Exactly two other four-sets through x omit y. Each of the
  six edges ab requires another occurrence of xab by parity. The two
  four-sets, after deleting x, provide exactly six pairs. They must therefore
  partition the graph into two edge-disjoint triangles. These triangles share
  at most one vertex, so no other triangle occurs in their union. The same
  decomposition is forced for y. For either triangle abc, both xabc and yabc
  belong to L.

In both cases all five four-sets on x,y,a,b,c are in L. This contradicts
maximality.

## Counting high points

Each leave member now contains at least three high points. Let m be the
number of leave members and h the number of high points. Since 12h ≤ 4m ≤ 60,
there are at most five high points.

* If h = 5, all 60 incidences are used by high points. This requires 15
  distinct four-sets on five points, where only five exist.
* If h = 4, at least 48 incidences are used by high points. At most one
  four-set consists entirely of high points, so high incidences are at most
  3m + 1 ≤ 46.
* If h ≤ 3, positive m requires exactly three high points and every four-set
  must consist of those three and a low point. Such a low point can occur
  only once, contrary to point divisibility.

This proves **A(17,4,5) ≤ 472**. The argument above uses no search beyond
the published nonexistence theorem.

## What equality would require

For 472 blocks there are 20 leave members and 80 incidences. The same
low-point lemma applies. Now h ≤ 6.

If h = 6, at most eight incidences are low. There are at most 15 all-high
four-sets, so at least five incidences are low. Their total is divisible by
four, forcing exactly eight. Every high point then has degree 12. Among the
12 all-high four-sets, each high point occurs between 7 and 10 times, since
only three of the 15 four-sets are missing. This count is divisible by three
by subtracting the pair degrees with low points from 12. It would have to be
nine for each high point, giving 54 incidences where there are only 48.

For h ≤ 5 every low point has degree four. Degree eight would require
eight triples on at most five high points after deleting the low point.
Some high point would occur at least six times by pair divisibility and
averaging. As in the six-edge case above, this requires two edge-disjoint
triangles on at most four other high points, which is impossible.
The four triples through each low point form the faces of a tetrahedron.
Indeed each pair occurs evenly, so starting with abc the other three triples
must cover ab, ac and bc with the same fourth point.

There must be at least four high points. For h = 4 all five low points
would use the same tetrahedron, giving high pair degree ten. Hence h = 5.
There are either four or five low points because at most five four-sets are
all-high. With four low points, four all-high four-sets are present. Each low
point's tetrahedron must be the one absent four-set, or a block could be
added. A triple of that absent four-set then has degree five, impossible.

With five low points no all-high four-set is present. Index the five possible
tetrahedra by their omitted high point. For any two indices, the sum of
their multiplicities is even by parity at the three common high points.
The multiplicities sum to five, so all are odd and hence all are one.

Thus the only possible leave up to relabelling consists of five high points
and five low points. Each low point is paired with a different high point
and occurs with each triple of the four other high points. The other seven
points are unused in L. Realizability by a packing remains unresolved.
