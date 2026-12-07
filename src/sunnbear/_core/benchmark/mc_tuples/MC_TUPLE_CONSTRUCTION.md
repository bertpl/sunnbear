# MC tuple construction

The docstrings of the `mc_tuples` package point here for the rules of the Monte Carlo (MC) tuple set that span its modules, and for how `generate_mc_tuples` builds the set.

## 1. What the tuple set is for

The set comes in sizes, the members of `MCTuplesSize`: 4 tuples, then 4 times as many at each next size, up to 1024. Every Monte Carlo benchmark run solves each test problem at the tuples `(u, v)` of 1 size: `MCSolveSettings` maps `u` log-uniformly to the tolerance `xtol` and `v` linearly to the parameter `c`. The set must give every run a sample that is:

- **spread evenly in 2-D**, so that no 2 solves of a test problem fall close together in `(xtol, c)`;
- **spread evenly along each axis**, so that the tolerances and the values of `c` each cover their range;
- **nested**, so that each size is a prefix of the next, and a larger run repeats every solve of a smaller one;
- **centered**, so that the mean of `u` and the mean of `v` are exactly 0.5 at every size;
- **free of trivial values**, so that no value is exactly a number with a few binary or decimal digits, or a fraction with a small denominator.

## 2. The invariants of every size

A size of `n` tuples divides each axis into `n` equal **LHS lanes**, the strata of a Latin hypercube sample (LHS), and the unit square into `sqrt(n)` by `sqrt(n)` equal **tiles**. An **LHS cell** is the square where 1 LHS lane along u crosses 1 along v.

Every size satisfies 4 invariants:

1. **One tuple per LHS lane and per tile:** each LHS lane, along u and along v, and each tile holds exactly 1 tuple. `MCTuplesSize.check_lhs_lanes_and_tiles` checks this.
2. **Base tuples and rotations:** the size consists of `n/4` base tuples in `[0, 0.5]^2`, each followed by its rotations by 90, 180 and 270 degrees around `(0.5, 0.5)`, which map `(u, v)` to `(1 - v, u)`, `(1 - u, 1 - v)` and `(v, 1 - u)`. So the u values and the v values are the same set, symmetric around 0.5, and both means are exactly 0.5.
3. **Nesting:** the size's first `n/4` tuples are the size below, and its first `n/16` base tuples are the size below's base tuples.
4. **Entropy:** every value, and its mirror `1 - value`, has an entropy of at least `MIN_ENTROPY_BITS` bits (`compute_entropy_bits`).

The **lower-half LHS lanes** are the LHS lanes of `[0, 0.5]`, and the **lower-half tiles** are the tiles of `[0, 0.5]^2`. The rotations map LHS lanes onto LHS lanes and tiles onto tiles, so invariant 1 holds when:

- the base tuples' u and v values together fill the lower-half LHS lanes, 1 value per lane;
- the base tuples fill the lower-half tiles, 1 per tile.

The size below fills 1 of every 4 lower-half LHS lanes and 1 of every 4 lower-half tiles. The others are the size's **free lanes** and **free tiles**.

A **free cell** is an LHS cell inside a free tile where a free lane along u crosses a different free lane along v; the 2 lanes must differ, because the base tuples' u values and v values share 1 set of lower-half lanes, 1 value per lane. A new base tuple can lie only in a free cell.

## 3. The score

`MCTuplesStats` measures each tuple's distance to its nearest other tuple, cyclically: each axis is a circle on which 0 and 1 meet, so the square is a torus. `MCTuplesStats` turns each of 3 kinds of distance, along u, along v and in L2, into a fraction:

- **gpq(0.1)**, the geometric pseudo-quantile at level 0.1, summarizes the distances of that kind; it is a soft minimum, which the smallest distances dominate, but not the single smallest alone;
- **the fraction** divides that summary by the spacing of evenly spaced tuples: `1/n` along an axis, `1/sqrt(n)` in L2.

The size's score is the geomean of the 3 fractions with weights 1, 1 and 2:

```
score = (gpq_u_fraction * gpq_v_fraction * gpq_l2_fraction^2)^(1/4)
```

A set's overall score is the geomean of its sizes' scores, so every size counts the same, however many tuples it holds.

## 4. The solves

Each size is built on the size below, in 3 solves of max-div, which selects from a population of candidates the subset that maximizes an objective under constraints; each solve works on base tuples. Each solve maximizes the same objective, the geomean of gpq(0.1) along the axes and in squared L2, which `MCTuplesSolve` defines, and starts from the base tuples of the solve before it. Below, `m` is the argument `n_refinement_candidates_per_base_tuple` of `generate_mc_tuples`.

1. **The cell selection** picks each new base tuple's LHS cell, and may place the tuple in any free cell, anywhere in that cell:
   - its population holds the same number of candidates in every free cell, each at a uniform random position in its cell;
   - its constraints allow at most 1 new value per free lane and require exactly 1 new base tuple per free tile.
2. **Refinement 1** may move each new base tuple anywhere within its LHS cell at this size. Refinement 1's population holds each new base tuple and `m` candidates spread evenly over that cell.
3. **Refinement 2** may move each new base tuple within a square that is `2 / sqrt(m)` LHS lanes wide, but at most 1 lane. The square is centered on the position that refinement 1 picked, and moved inward where it would leave the LHS cell. Refinement 2's population holds each new base tuple and `m` candidates spread evenly over that square.

**No solve breaks an invariant:**

- a refinement keeps each new base tuple in its LHS cell at this size, so the tuple keeps its LHS lanes and its tile, and invariant 1 holds;
- a refinement moves a base tuple only to a position that the cell selection's population could also have held. So the next size starts from base tuples that the cell selection alone could have produced, and its free lanes and free tiles follow from them as section 2 describes;
- every solve keeps the size below's base tuples, so invariant 3 holds;
- every drawn value, and its mirror, keeps `MIN_ENTROPY_BITS`, so invariant 4 holds.

**No solve lowers the size's score:** each refinement's population holds the base tuples of the solve before it, and max-div starts from them.

After each solve, `MCTuplesSolve.run` checks invariants 1 and 3 and raises `MCTuplesConstructionError` when a check fails, which happens when the solve's iterations ran out before max-div met its constraints; a larger `iteration_budget_factor` gives max-div more iterations to meet them.

## 5. The iteration budgets

Each max-div worker of a solve runs a fixed number of iterations: a base budget times the `iteration_budget_factor`, rounded and at least 1 (`MCTuplesIterationBudgets`):

- **the cell selection: `1000 + n^2 / 20`.** The number of free cells grows with the square of `n`. The sizes up to 256 reach their best score well within this budget, and size 1024, which still gains from more iterations, takes most of the construction's time.
- **each refinement: `5000` at every size.** The time of an iteration grows about in proportion to the population, which grows with `n`, so a constant budget already gives a larger size a longer refinement.

A factor of 1 takes about 1 h on a machine with 16 cores at the default arguments, and the time grows in proportion to the factor.

## 6. Reproducibility

Every random draw and every max-div solve takes its seed from `seed`, and every budget counts iterations, not time. A rerun with the same arguments therefore gives the same set on the same machine, with the same versions of sunnbear and its dependencies.

A rerun on another machine may differ: the distance functions compile with fastmath flags, whose rounding can differ between CPU architectures. A change to the construction, or an update of max-div or numba that changes a result, also gives another set.

So a rebuild of a set runs on the same machine, with the arguments and the versions of sunnbear and max-div that its manifest records, and with the numba version that built it, which the manifest does not record.

## 7. How the shipped set is built

The maintainer builds the shipped set with `scripts/generate_mc_tuples.py`, which:

- runs the construction of `generate_mc_tuples`;
- reports each size's score after each solve;
- saves the set as the `mc_tuples` artifact.

The artifact's manifest records the arguments of the construction, the sunnbear version that built it, and max-div's version.

The tests check that each size of the shipped set:

- holds 1 tuple per LHS lane and per tile;
- has means of exactly 0.5;
- has the same set of u values as of v values;
- meets invariant 4 for every value;
- is a prefix of the next size.
