# R3-003 — sign optimality and prime-power saturation

All groups below are additive `Z/MZ`, M≥2. Unless stated otherwise m≥1 and R=R_m(M), so 0,1∈R. Set sums have independent choices and repetitions; the empty sum is {0}. This is a local residue problem, not a sufficient criterion for global integer solvability. The existing general Subject/checker degree cap is unchanged.

These are ordinary mathematical derivations reviewed by the implementer, pending independent evaluation. Familiar group, CRT and sumset facts are reused; no mathematical novelty or priority is asserted. The [evaluation overlay](https://github.com/oz-coden/power-sum-equations/blob/main/studies/sign-splits/papers/evaluation-overlay.json) applies to the **previous** R3-002 proofs, not these new proofs.

## R3-003-P01 — logical implications

Write g_k(p)=|pR−(k−p)R|. Negation gives g_k(p)=g_k(k−p), without requiring R=−R. Let B denote the universal balanced-direction monotonicity candidate R3-003-H01; A and D denote the two original clauses R3-002-H02a and H02b.

**(i) B⇒A and B⇒D.** By B, the values from p=0 to floor(k/2) are nondecreasing. By reflection, every value lies between the endpoint g_k(0)=|kR| and the balanced value. This includes k=0,1, for which the comparison chain is empty and symmetry supplies the conclusion.

**(ii) D⇒R3-002-H07.** Put T=τ₊. At k=T the pure sum contains every residue. D makes every split have at least M elements, hence every split is full. Therefore τ∀≤T. R3-002-P01 gives the reverse inequality, hence equality. This is an implication between universal claims; no finite window proves its premise.

**(iii) Component A⇒R3-002-H01 for their coprime product.** Fix m and pairwise coprime factors M_i, and assume balanced maximality for every k in each component (it is enough at the L used below). Put L=max_i τ∃(m,M_i). Each component has a saturated split at its own τ∃. Since 0∈R, adding zero terms preserves full reachability, so it has a saturated split at total L. Balanced maximality at L makes the *same* split (floor(L/2),ceil(L/2)) full in every component. The fixed-split CRT product R3-002-P02 is full. Thus τ∃(m,∏M_i)≤L; projection gives ≥L. It suffices to assume A at the prime-power factors.

None of these arguments proves B, A, D or H01 generally. No converse is adopted. A counterexample to A or D refutes B; a counterexample to H07 refutes universal D and B. A CRT counterexample to H01 forces at least one component failure of balanced maximality at L, but does not identify which component without inspection. A failure of B alone need not refute A or D. H08 is not a consequence claimed here.

## R3-003-P02 — exact-image reduction preserves the research questions

For fixed M, if R_m(M)=R_n(M) **as sets**, every S(p,q) is identical by substitution into its set-sum definition. Consequently g, all three thresholds, full frontier, balanced monotonicity, cardinality comparisons and the existence of each counterexample coincide. This does not follow merely from equal cardinality or equal unit images.

Let A be the maximum exponent in the prime factorization of M and λ(M) its Carmichael exponent. For m≥A, every nonunit modulo a prime-power factor is zero after raising to m, while unit powers depend only on m mod λ(M). CRT therefore gives R_m=R_{A+((m−A) mod λ)}. The degrees 1,…,A−1 together with A,…,A+λ−1 cover all positive degrees. This is a sufficient period with its transient part, not a claim of minimal period. The experiment groups equal exact images only after evaluating all these degrees. It is legitimate to test every k: the complete frontier establishes τ∀ and all k≥τ∀ have every split full. No k below τ∀ is omitted.

For CRT questions, the same degree must be used at each factor. Equality at the product also implies equality of projected component images; hence exact-image grouping at the product preserves its component optimization question. The saved CRT comparisons additionally evaluate every logical degree separately.

## R3-003-P03 — odd-prime single-coset threshold formula

Let ℓ be any **odd** prime, a≥1, m≥1 and (ℓ−1)|m. Put v=v_ℓ(m), s=v+1. Then

$$
(\tau_+,\tau_\exists,\tau_\forall)(m,\ell^a)=
\begin{cases}
(\ell^a-1,\ell^a-1,\ell^a-1),&a\le s,\\
(\ell^s,\ell^s-1,\ell^s),&a>s.
\end{cases}
$$

**Proof of the unit-image assertion.** The unit group modulo ℓ^a is cyclic of order (ℓ−1)ℓ^(a−1). In a cyclic group of order h, the image of the m-power map is the unique subgroup of order h/gcd(h,m). Since (ℓ−1)|m, this is ℓ^max(a−1−v,0). The principal subgroup 1+ℓ^min(a,s)Z has exactly that order, hence is the image. This invokes the standard cyclic-unit-group theorem, not a numerical inference.

**Proof of the gap.** Write m=(ℓ−1)ℓ^v u with u≥1. Since ℓ≥3, (ℓ−1)ℓ^v≥2·3^v>v+1=s. The last inequality holds at v=0 and is preserved by multiplying the left side by3 while increasing the right by1. Thus every nonunit mth power is divisible by ℓ^m, hence by ℓ^(s+1).

If a≤s, all nonunit powers vanish and all unit powers equal1, so R={0,1}. In a split with total k the reachable residues are the consecutive labels −q,…,p. The first saturation is k=ℓ^a−1 for every split.

If a>s, the units form precisely 1+ℓ^sZ and the nonunits lie one valuation level deeper. Apply the proved valuation-gap lemma R3-002-P07, whose B=ℓ^s≥3 condition is satisfied. It gives the second line, including possible **nonzero** nonunit powers when a>m. This is a deduction from the previous gap lemma, not its unrestricted extension to several unit cosets. □

The ℓ=3 case recovers the accepted even-degree theorem. The first examples for ℓ=5 are m=4 (s=1) and m=20 (s=2); for ℓ=7 they are m=6 and m=42. When (ℓ−1)∤m the unit image generally has several residue classes moduloℓ; this proof and formula are not applicable. Odd m gives R=−R at every modulus because (−x)^m=−x^m; that easy class is separate.

## R3-003-P04 — H08 on the single-coset class and its CRT closure

For the class in P03, τ₊−τ∃ is0 when a≤s and1 when a>s. Thus H08 is proved on that class. More generally, let coprime components satisfy T_i−E_i≤d for a common nonnegative d, where T_i=τ₊ and E_i=τ∃. The product obeys

$$0\le T-E\le\max_i T_i-\max_i E_i\le d.$$

Indeed T=max_i T_i by pure CRT and E≥max_i E_i by projection. For an index with T_i=max_j T_j, E_i≥T_i−d, which proves the last inequality. This does **not** require H01. In particular, H08 holds for any product all of whose components have a proved gap≤1, including the accepted 2-/3-power even-degree families and sign-symmetric components (gap0). This is a conditional closure theorem, not a proof that every prime-power component has gap≤1.

## R3-003-P05 — sign symmetry and general sets

If R=−R then S(p,q)=(p+q)R, so g is constant in p, all three thresholds coincide and B holds. Odd degrees always satisfy this; even degrees can also satisfy it depending on the unit and valuation layers. The condition must be checked on the exact full image.

For unrestricted finite subsets containing0 and1, B and H02b are false: the previously observed translated MSTD set modulo61 in the fixed plan has |A+A|=26 and |A−A|=25. Hence its g_2 decreases toward balance. It is not a power image: its seven nonzero elements would have to form a subgroup of the group of60 units modulo the prime61, impossible since7 does not divide60. This control prevents a proof relying only on 0,1∈R. It is not new evidence against the power-image hypotheses and does not decide H08 for arbitrary sets.

## R3-003-P06 — a post-observation sign-conversion bound

This proposition was formulated **after** the discovery counterexample was observed. It is not a preregistered prediction.

Let R be a multiplicatively closed subset of Z/MZ containing0 and1, with finite pure threshold T. If −1∈dR for an integer d≥1, multiplying that representation by any r∈R gives −r∈dR. Hence

$$pR-qR\subseteq(p+dq)R.$$

If a split with k=p+q saturates, its reflected split also saturates. Choose the orientation with q≤floor(k/2). The inclusion then gives

$$T\le k+(d-1)\lfloor k/2\rfloor.$$

In particular put k=τ∃. If R contains an element z with z²+z+1=0, then −1=z+z²∈2R, and

$$T\le\lfloor3\tau_\exists/2\rfloor,\qquad
\tau_\exists\ge\lceil2T/3\rceil,\qquad
T-\tau_\exists\le\lfloor T/3\rfloor.$$

Power images are multiplicatively closed: x^m y^m=(xy)^m. At (m,M)=(12,37), z=10, z²=26; at(42,127), z=19, z²=107. Both attain the bound, with (T,τ∃)=(6,4) and(12,8). More generally at a prime modulus, if the unit image has order divisible by3 then its nontrivial cube roots supply such z. Existence of a bound permitting a growing gap does not prove that growing gaps occur without bound. This derivation is based on elementary multiplicative closure; its novelty is unconfirmed. □

The negative-one conversion ingredient in P06 is explicitly related to Cochrane–Pinner Theorem4.1(d), which uses a subgroup sum to represent−1. Their easy Waring number has a different quantifier order; see the [source comparison](literature.md). This prior argument prevents a novelty claim for the conversion idea.

## R3-003-P07 — prime-power reduction of the remaining universal properties

This structural consequence was recorded after the numerical observations. For a fixed degree m, pairwise coprime M_i and every fixed k,p, the fixed-split CRT bijection gives

$$g_{\prod M_i,k}(p)=\prod_i g_{M_i,k}(p).$$

If all factors are nondecreasing toward balance at this k, their product is too. If the balanced value is at least every other value in each factor, the same inequalities survive multiplication. Likewise, if each factor's split count is at least its pure count, their product's split count is at least its pure count. The factors are nonnegative exact cardinalities. No independence approximation is involved.

Consequently, each universal claim B, H02a and H02b for all moduli is equivalent to its restriction to prime-power moduli. The forward directions are restrictions; the reverse directions apply the product inequalities to the prime-power decomposition. A composite counterexample forces a component counterexample to the corresponding property at the same m,k (and, for B/H02b, at the offending p). A component counterexample need not remain a counterexample after multiplication, because another component can mask its inequality.

H07 has the same reduction, since τ∀ and τ₊ each equal the maximum of their component values. H08 also reduces to prime powers by the gap closure P04 with d=1; this does not assume H01. Thus all five universal sign properties B/H02a/H02b/H07/H08 can be investigated at prime powers without losing possible counterexamples. H08 is already false at the prime37, while the other universal claims remain unresolved. H01 is a synchronization question at products; P01(iii) is a sufficient condition for it, not the same reduction theorem. □
