# Fixed-sign saturation and collision counting for cubic-root subgroups

Preparation note for a possible mathematical paper. This is not a submission-ready manuscript. Novelty and priority remain unconfirmed; human specialist review and general formalization have not been performed. Authorship eligibility and author order are intentionally undecided.

## Problem and quantifiers

Let R={0,1,z,z²} in Z/MZ, where z²+z+1=0 and z has order3. Put S(p,q)=pR−qR, allowing repeated terms and zero padding. A fixed-sign threshold asks for one pair(p,q) that represents **every** residue. The easy Waring number instead allows the pair to depend on the target. These are different quantifier orders.

For a prime P≡1 mod3 with gcd(m,P−1)=(P−1)/3, the full m-th-power image is R. Cipra–Cochrane–Pinner, Theorem2(a), supplies P=a²+ab+b², a>b>0, the pure threshold T=a+b−1 and easy threshold floor((2a+b)/3). Those results, the cubic-root identity, and the norm lattice are known inputs, not claimed contributions.

## Main theorem candidates and known parts

**A. Cyclic norm quotient.** Let a>b>0, M=a²+ab+b², gcd(b,M)=1 and3∤a−b. Set z=ab⁻¹ modM. Then T=a+b−1 and

$$S(p,q)=Z/MZ\iff p+2q\ge T\text{ and }2p+q\ge T.$$

Hence f(p)=max(0,T−2p,ceil((T−p)/2)), E=ceil(2T/3), U=T. The prime case was independently AI-evaluated in R3-004, subject to the explicit L01 wording correction. The extension beyond primes here has ordinary proofs under owner review; it has not inherited the earlier independent PASS automatically.

The composite norm-quotient statement concerns the specified order-three subgroup. For an arbitrary composite M, that subgroup need not be the complete image of a single power map on all units. This identification is proved separately for the split prime-power case below.

**B. Exact collision formula.** Let G={(0,0),(1,0),(0,1),(−1,−1)}, D=pG−qG, π(u,v)=u+vz. Write b₁=(a,−b), b₂=(b,a+b), b₃=b₁+b₂. For k=p+q≤a+b−1, every fiber of π on D contains at most three integer points. With

$$C_2=\sum_{i=1}^3|D\cap(D-b_i)|,$$

$$F=|D\cap(D-b_1)\cap(D-b_3)|+|D\cap(D-b_2)\cap(D-b_3)|,$$

one has |π(D)|=|D|−C₂+F and collision excess C₂−F. Pair count and excess agree only if there are no triple fibers. The full multiplicity histogram follows from these quantities.

**C. Finite intersection formula.** Each intersection can be expressed using three common residue classes modulo3 and inclusion-exclusion for three bounded integer parts. It requires24 truncated binomial terms. This gives an exact piecewise-quadratic cardinality formula, rather than an area estimate. Given a,b,k, a finite-breakpoint rule checks all p toward balance using at most a fixed number of arithmetic comparisons. This is not a proof of universal monotonicity over all a,b,k.

**D. Split prime powers.** Let M=ℓ^h, ℓ≡1 mod3 prime. If the unit m-th-power image has order3, then m≥h and all nonunit powers vanish. A primitive norm representation of M is constructed from a power of a prime Eisenstein integer and normalized by units/conjugation. It satisfies A's hypotheses, and the unique order-three unit subgroup is the actual power image. Thus A–C apply. The ramified prime3 and other unit-image orders are excluded.

For example49/14 gives7/5/7,343/98 gives18/12/18,169/52 gives14/10/14,361/114 gives20/14/20 and961/310 gives34/23/34. A concrete infinite family is M=7^h, m=2·7^(h−1). The gap is unbounded along this family since T>sqrt(M)−1 and T−E=floor(T/3). Both degree and modulus vary; this is not a fixed-degree claim.

## Proof roadmap

1. **Exact integer domain.** The earlier constructive coefficient lemma gives D={h₊≤p+2q,h₋≤2p+q}. It proves every integer point is representable, not merely membership in a convex hull.
2. **Nearest integer representative.** Q=u²−uv+v² minimizes on every kernel coset. Six neighbor inequalities put a representative in a closed hexagon. For each linear form the positive extremum is a unique vertex and the negative extremum is the opposite vertex. Both are nonintegral, yielding the discrete bound h₊,h₋≤a+b−1.
3. **Collision isolation.** For a kernel vector with H<3(a+b), its coefficient norm is a positive integer<4. Norm2 is impossible and norm3 has H=3(a+b); only the six norm1 neighbors remain. Every fiber is therefore a clique of size≤3 in the triangular lattice.
4. **Intersection count.** The six inequalities become intervals for three forms with sum0 and a common remainder modulo3. Stars-and-bars plus inclusion-exclusion counts them exactly. This step supplies both collision corrections and a finite arithmetic formula.
5. **Pure lower bound independent of primality.** At k=a+b−2 the formula gives |kR|=M−3, while the hexagon gives full coverage at k=a+b−1. This proves T exactly, avoiding circular reuse of the prime theorem as a composite theorem.
6. **Prime-power identification.** Euclidean division in the Eisenstein ring, nonassociation of the conjugate prime factors, primitive powers, and cyclic unit groups establish the hypotheses. None of these is inferred from five numerical examples.

The full ordinary proofs and dependency IDs are in [mathematics.md](mathematics.md) and [the local registry](result-registry.json). A reader assessing a future manuscript should verify those details before relying on the candidates.

## Relation to network literature

With ρ²−ρ+1=0, identify ρ with−z. The kernel ideal is(a+bρ), and coefficient point(u,v) represents u−vρ. The undirected EJ connection set{±1,±ρ,±ρ²} agrees with±(R\{0}); its diameter is an easy number. A directed three-generator connection set{1,−ρ,ρ²} describes pure sums. Fixed positive/negative budgets require a two-parameter reachable-set profile, beyond a single undirected diameter.

Thomson–Zhou§3/Theorem6 states the undirected distance distribution, citing Flahive–Bose Theorem27. The latter's author-PDF candidates were unavailable in this study; its full original proof has not been inspected. Network, lattice-covering and directed Cayley terminology must be searched further before claiming equivalence or novelty. Local-ring Waring theorems with a coprimality hypothesis cannot automatically handle the wild degrees in the prime-power examples.

## Reproducibility and remaining work

The small standard-library [reproduction](reproduce.py) checks two exact fiber examples. The full fixed-plan experiment has42family rows and9,804split rows, with cyclic interval production, independent inverse-basis fiber counting and modular set DP. Ordinary proofs and finite arithmetic are separate evidence. No cryptographic hardness or global integer-solvability implication is asserted.

Open work: universal balanced-direction monotonicity, possible discrete concavity, equivalence with published fixed-budget/directed-distance results, and a compact independent proof-certificate path. Two exploratory SMT encodings timed out, so they provide no universal proof. A specialist should review the collision isolation, boundary polynomial, prime-power normalization, and faithful scope of each statement. A future manuscript also needs complete bibliographic comparison, a publishing-appropriate proof exposition, and researcher decisions about authorship and dissemination. No external submission or contact has been made.
