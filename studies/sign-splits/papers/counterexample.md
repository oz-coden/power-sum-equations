# A counterexample to the one-term saving bound

**Refuted statement:** R3-002-H08, τ₊(m,M)−τ∃(m,M)≤1 for every positive m and M≥2.

Take M=37 and m=12. Direct modular exponentiation gives R={0,1,10,26}. The complete frontier f(p), for p=0,…,6, is

|p|0|1|2|3|4|5|6|
|---|---|---|---|---|---|---|---|
|least q with pR−qR full|6|4|2|2|1|1|0|

Thus (τ₊,τ∃,τ∀)=(6,4,6), a saving of **two**, not at most one. The stored record is `R33F-37-12`; its equivalent representative degrees are12 and24 in the first period. Exact sets and their complete integer bit encodings are in the family JSONL and CSV. This is a finite mathematical counterexample, not a conjecture inferred from timings.

|total k|cardinalities g_k(0),…,g_k(k)|
|---|---|
|0|1|
|1|4,4|
|2|10,13,10|
|3|19,25,25,19|
|4|28,34,37,34,28|
|5|34,37,37,37,37,34|
|6|37,37,37,37,37,37,37|

The table proves the optimal-sign lower bound (all splits with k≤3 fail), the four-term upper bound (split2,2 is full), and the pure lower bound (pure5 is not full). Pure6 is full. Saturation persistence handles all larger k. The counterexample leaves H02a, H02b, H07 and balanced-direction monotonicity intact at this family; it has no contrary logical effect on their general forms.

## Minimality convention

Order pairs (M,m) lexicographically, modulus first. The core covers **all** positive degrees for each M=2,…,160 through the proved transient-plus-period reduction. Every M<37 passes H08, and at M=37 every positive m<12 passes. Consequently (37,12) is the least pair in this order, conditional on the ordinary period proof and the fully checked finite arithmetic. This is stronger than “first saved row”, and its covered prefix is explicitly checked. No minimality in other orders is claimed.

The predeclared confirmation block contains11 further exact-image representative counterexamples; discovery contains18. Some are CRT-related, some are periodic aliases, and none is an independent statistical replicate. At M=127,m=42, R={0,1,19,107} gives thresholds(12,8,12), saving4. This is also a discovery record, not confirmation. No unbounded gap is proved.

## Standalone independent reproduction

From this directory run `python reproduce_counterexample.py`. It uses only the Python standard library, no project modules or generated files. It checks exact image, all splits through6, the frontier, and the table. This short verification proves the specific finite counterexample; global minimality additionally uses the complete core dataset and its independent checker.

## Interpretation

The nonzero image consists of the three cube roots of1: 1+10+26=0 mod37. Therefore a negative nonzero image element can be replaced by two positive image elements. The [post-observation conversion bound P06](mathematics.md#r3-003-p06--a-post-observation-sign-conversion-bound) explains why a saving can grow beyond1. The accepted single-unit-coset theorem does not apply: the three nonzero residues are distinct modulo37.

Mathematical novelty and discovery priority are unconfirmed. Neither this computational counterexample nor the ordinary explanation has received human specialist review or a general formal proof. This does not assert any new solution of a global integer equation.
